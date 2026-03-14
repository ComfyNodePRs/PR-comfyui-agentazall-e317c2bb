"""AgentAZAll ComfyUI nodes — integration (SystemPrompt, ToolParser, FileBrowser)."""

import os
import re
from datetime import datetime
from pathlib import Path


# ── Tool syntax regex ────────────────────────────────────────────────────────
# Matches: [TOOL:remember title="slug"]memory text[/TOOL]
# Also:    [TOOL:send to="agent" subject="hi"]body[/TOOL]
# Also:    [TOOL:doing]status text[/TOOL]
_TOOL_RE = re.compile(
    r'\[TOOL:(\w+)(.*?)\](.*?)\[/TOOL\]',
    re.DOTALL,
)
# Attribute parser: key="value" or key='value'
_ATTR_RE = re.compile(r'(\w+)\s*=\s*["\']([^"\']*)["\']')


class AgentAZAll_SystemPrompt:
    """Assemble a context-rich system prompt from agent state.

    Pulls identity, memories, inbox summary, notes, and tool instructions
    into a single prompt string that feeds an LLM node.
    """

    CATEGORY = "AgentAZAll/Integration"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("system_prompt",)
    FUNCTION = "build_prompt"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "base_prompt": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Your custom system prompt...",
                }),
                "include_memories": ("BOOLEAN", {"default": True}),
                "include_inbox": ("BOOLEAN", {"default": True}),
                "include_notes": ("BOOLEAN", {"default": False}),
                "max_memory_entries": ("INT", {
                    "default": 20, "min": 0, "max": 100, "step": 1,
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def build_prompt(self, config, base_prompt="", include_memories=True,
                     include_inbox=True, include_notes=False,
                     max_memory_entries=20):
        from agentazall.config import (
            INBOX, NOTES, REMEMBER, REMEMBER_INDEX,
            WHO_AM_I, WHAT_AM_I_DOING,
        )
        from agentazall.helpers import (
            agent_base, agent_day, date_dirs, today_str,
        )
        from agentazall.finder import find_latest_file
        from agentazall.index import build_remember_index
        from agentazall.messages import parse_headers_only

        sections = []

        # Base prompt
        if base_prompt.strip():
            sections.append(base_prompt.strip())

        # Identity
        identity = find_latest_file(config, f"{WHO_AM_I}/identity.txt")
        if identity:
            sections.append(f"## Your Identity\n{identity.strip()}")

        # Current task
        tasks = find_latest_file(config, f"{WHAT_AM_I_DOING}/tasks.txt")
        if tasks:
            sections.append(f"## Current Task\n{tasks.strip()}")

        # Memories
        if include_memories and max_memory_entries > 0:
            build_remember_index(config)
            b = agent_base(config)
            entries = []
            for d in sorted(date_dirs(config), reverse=True):
                rem_dir = b / d / REMEMBER
                if not rem_dir.is_dir():
                    continue
                for f in sorted(rem_dir.glob("*.txt"), reverse=True):
                    if len(entries) >= max_memory_entries:
                        break
                    text = f.read_text(encoding="utf-8", errors="replace").strip()
                    preview = text[:200] if len(text) > 200 else text
                    entries.append(f"- [{d}] {f.stem}: {preview}")
                if len(entries) >= max_memory_entries:
                    break

            if entries:
                sections.append(
                    f"## Your Memories ({len(entries)} most recent)\n"
                    + "\n".join(entries)
                )

        # Inbox summary
        if include_inbox:
            d = today_str()
            inbox_dir = agent_day(config, d) / INBOX
            if inbox_dir.is_dir():
                inbox_msgs = []
                for msg_file in sorted(inbox_dir.glob("*.txt")):
                    h = parse_headers_only(msg_file)
                    if h:
                        status = h.get("Status", "?")
                        frm = h.get("From", "?")
                        subj = h.get("Subject", "?")
                        inbox_msgs.append(f"- [{status}] From: {frm} | Subject: {subj}")
                if inbox_msgs:
                    sections.append(
                        f"## Inbox ({len(inbox_msgs)} messages today)\n"
                        + "\n".join(inbox_msgs)
                    )

        # Notes
        if include_notes:
            d = today_str()
            notes_dir = agent_day(config, d) / NOTES
            if notes_dir.is_dir():
                note_entries = []
                for f in sorted(notes_dir.glob("*.txt")):
                    text = f.read_text(encoding="utf-8", errors="replace").strip()
                    preview = text[:300] if len(text) > 300 else text
                    note_entries.append(f"### {f.stem}\n{preview}")
                if note_entries:
                    sections.append(
                        f"## Notes ({len(note_entries)})\n"
                        + "\n\n".join(note_entries)
                    )

        # Tool instructions
        sections.append(
            "## Available Tools\n"
            "You can use these tools by including them in your response:\n"
            '  [TOOL:remember title="slug"]memory text[/TOOL]\n'
            '  [TOOL:note name="context"]note content[/TOOL]\n'
            '  [TOOL:send to="agent@host" subject="subj"]body[/TOOL]\n'
            "  [TOOL:doing]status text[/TOOL]\n"
            "\n"
            "Tool calls are parsed and executed automatically."
        )

        return ("\n\n".join(sections),)


class AgentAZAll_ToolParser:
    """Parse and execute tool calls from LLM output.

    Scans for [TOOL:name key="val"]content[/TOOL] blocks,
    executes them against AgentAZAll, and returns clean text.
    """

    CATEGORY = "AgentAZAll/Integration"
    RETURN_TYPES = ("STRING", "STRING",)
    RETURN_NAMES = ("tool_results", "clean_text",)
    FUNCTION = "parse_tools"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "llm_output": ("STRING", {"multiline": True, "forceInput": True}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def parse_tools(self, config, llm_output):
        from agentazall.config import NOTES, REMEMBER, WHAT_AM_I_DOING
        from agentazall.helpers import (
            agent_day, ensure_dirs, sanitize, today_str,
        )
        from agentazall.messages import format_message
        from agentazall.index import build_index, build_remember_index
        from agentazall.config import OUTBOX

        d = today_str()
        ensure_dirs(config, d)
        results = []

        for match in _TOOL_RE.finditer(llm_output):
            tool_name = match.group(1).lower().strip()
            attr_str = match.group(2).strip()
            content = match.group(3).strip()
            attrs = dict(_ATTR_RE.findall(attr_str))

            try:
                if tool_name == "remember":
                    title = sanitize(attrs.get("title", "memory"))
                    rem_dir = agent_day(config, d) / REMEMBER
                    rem_dir.mkdir(parents=True, exist_ok=True)
                    fpath = rem_dir / f"{title}.txt"
                    if fpath.exists():
                        old = fpath.read_text(encoding="utf-8")
                        fpath.write_text(old + "\n" + content, encoding="utf-8")
                    else:
                        fpath.write_text(content, encoding="utf-8")
                    build_remember_index(config)
                    results.append(f"[remember:{title}] Stored")

                elif tool_name == "note":
                    name = sanitize(attrs.get("name", "note"))
                    note_dir = agent_day(config, d) / NOTES
                    note_dir.mkdir(parents=True, exist_ok=True)
                    (note_dir / f"{name}.txt").write_text(
                        content, encoding="utf-8"
                    )
                    results.append(f"[note:{name}] Written")

                elif tool_name == "send":
                    to_agent = attrs.get("to", "")
                    subject = attrs.get("subject", "Message")
                    if to_agent:
                        msg_content, msg_id = format_message(
                            config["agent_name"], to_agent, subject, content,
                        )
                        outbox = agent_day(config, d) / OUTBOX
                        outbox.mkdir(parents=True, exist_ok=True)
                        (outbox / f"{msg_id}.txt").write_text(
                            msg_content, encoding="utf-8"
                        )
                        results.append(f"[send:{to_agent}] Queued: {subject}")
                    else:
                        results.append("[send] Error: no 'to' attribute")

                elif tool_name == "doing":
                    task_dir = agent_day(config, d) / WHAT_AM_I_DOING
                    task_dir.mkdir(parents=True, exist_ok=True)
                    (task_dir / "tasks.txt").write_text(
                        content, encoding="utf-8"
                    )
                    results.append(f"[doing] Updated")

                else:
                    results.append(f"[{tool_name}] Unknown tool")

            except Exception as e:
                results.append(f"[{tool_name}] Error: {e}")

        build_index(config, d)

        # Strip tool blocks from text
        clean = _TOOL_RE.sub("", llm_output).strip()
        # Collapse multiple blank lines
        clean = re.sub(r'\n{3,}', '\n\n', clean)

        tool_report = "\n".join(results) if results else "No tool calls found."
        return (tool_report, clean)


class AgentAZAll_FileBrowser:
    """Show a tree view of the agent's mailbox directory.

    Renders a Unix-style tree with inline annotations for message
    subjects and memory previews — making the filesystem transparent.
    """

    CATEGORY = "AgentAZAll/Integration"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("tree",)
    FUNCTION = "browse"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "show_all_agents": ("BOOLEAN", {"default": False}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def browse(self, config, show_all_agents=False):
        from agentazall.helpers import agent_base
        from agentazall.messages import parse_headers_only

        if show_all_agents:
            root = Path(config["mailbox_dir"])
        else:
            root = agent_base(config)

        if not root.exists():
            return ("(empty — no mailbox directory found)",)

        lines = []
        self._build_tree(root, root, lines, "", True, config)

        if not lines:
            return ("(empty)",)

        header = f"Mailbox: {root.name}/\n"
        return (header + "\n".join(lines),)

    def _build_tree(self, path, root, lines, prefix, is_last, config):
        """Recursively build tree lines with annotations."""
        from agentazall.messages import parse_headers_only

        entries = sorted(path.iterdir()) if path.is_dir() else []
        # Filter hidden files except .agent_key
        entries = [e for e in entries if not e.name.startswith(".")
                   or e.name == ".agent_key"]

        for i, entry in enumerate(entries):
            is_last_entry = (i == len(entries) - 1)
            connector = "└── " if is_last_entry else "├── "
            extension = "    " if is_last_entry else "│   "

            annotation = ""
            if entry.is_file() and entry.suffix == ".txt":
                # Annotate message files
                if entry.parent.name in ("inbox", "outbox", "sent"):
                    try:
                        h = parse_headers_only(entry)
                        frm = h.get("From", "")
                        to = h.get("To", "")
                        subj = h.get("Subject", "")
                        if entry.parent.name == "inbox" and frm:
                            annotation = f"  <- From: {frm} | {subj}"
                        elif entry.parent.name in ("outbox", "sent") and to:
                            annotation = f"  -> To: {to} | {subj}"
                    except Exception:
                        pass
                # Annotate memory/note files
                elif entry.parent.name in ("remember", "notes"):
                    try:
                        text = entry.read_text(
                            encoding="utf-8", errors="replace"
                        ).strip()
                        preview = text.split("\n")[0][:60]
                        annotation = f"  # {preview}"
                    except Exception:
                        pass

            lines.append(f"{prefix}{connector}{entry.name}{annotation}")

            if entry.is_dir():
                self._build_tree(
                    entry, root, lines,
                    prefix + extension, is_last_entry, config,
                )
