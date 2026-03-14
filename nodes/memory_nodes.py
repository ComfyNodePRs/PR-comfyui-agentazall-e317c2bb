"""AgentAZAll ComfyUI nodes — persistent memory system."""

from datetime import datetime


class AgentAZAll_Remember:
    """Store a memory the agent should not forget.

    Memories persist across workflow runs and are searchable via Recall.
    If a memory with the same title exists today, new text is appended.
    """

    CATEGORY = "AgentAZAll/Memory"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("confirmation",)
    FUNCTION = "remember"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "text": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Text to remember",
                }),
            },
            "optional": {
                "title": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "Memory title (slug)",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def remember(self, config, text, title=""):
        from agentazall.config import REMEMBER
        from agentazall.helpers import (
            agent_day, ensure_dirs, sanitize, today_str,
        )
        from agentazall.index import build_index, build_remember_index

        d = today_str()
        ensure_dirs(config, d)

        # Determine filename
        ts = datetime.now().strftime("%H%M%S")
        title_clean = sanitize(title.strip()) if title.strip() else ts
        rem_dir = agent_day(config, d) / REMEMBER
        rem_dir.mkdir(parents=True, exist_ok=True)
        fpath = rem_dir / f"{title_clean}.txt"

        # Append if exists, otherwise create
        if fpath.exists():
            old = fpath.read_text(encoding="utf-8")
            fpath.write_text(old + "\n" + text.strip(), encoding="utf-8")
        else:
            fpath.write_text(text.strip(), encoding="utf-8")

        build_index(config, d)
        build_remember_index(config)

        return (f"Memory stored: {title_clean}",)


class AgentAZAll_Recall:
    """Search memories across all dates.

    With a query: returns matching memories (case-insensitive search).
    Without a query: returns the full cross-day memory index.
    """

    CATEGORY = "AgentAZAll/Memory"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("results",)
    FUNCTION = "recall"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "query": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "Search term (empty = show all)",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def recall(self, config, query=""):
        from agentazall.config import REMEMBER, REMEMBER_INDEX
        from agentazall.helpers import agent_base, date_dirs
        from agentazall.index import build_remember_index

        b = agent_base(config)
        build_remember_index(config)

        if not query.strip():
            # Return full index
            idx_path = b / REMEMBER_INDEX
            if idx_path.exists():
                return (idx_path.read_text(encoding="utf-8"),)
            return ("No memories stored yet.",)

        # Search for matching memories
        q = query.strip().lower()
        results = []
        for d in sorted(date_dirs(config), reverse=True):
            rem_dir = b / d / REMEMBER
            if not rem_dir.is_dir():
                continue
            for f in sorted(rem_dir.glob("*.txt")):
                text = f.read_text(encoding="utf-8", errors="replace")
                if q in text.lower() or q in f.stem.lower():
                    first_line = ""
                    for ln in text.strip().split("\n"):
                        ln = ln.strip()
                        if ln:
                            first_line = ln[:150]
                            break
                    results.append(f"[{d}] {f.stem}: {first_line}")

        if not results:
            return (f"No memories matching '{query}'.",)

        header = f"=== Recall: '{query}' ({len(results)} found) ===\n"
        return (header + "\n".join(results),)


class AgentAZAll_Note:
    """Read or write a named note.

    Notes are persistent named text files (e.g., 'plot-outline', 'character-sheet').
    Provide set_content to write; leave empty to read.
    """

    CATEGORY = "AgentAZAll/Memory"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("content",)
    FUNCTION = "note"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "name": ("STRING", {
                    "default": "context",
                    "multiline": False,
                }),
            },
            "optional": {
                "set_content": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Leave empty to read existing note",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def note(self, config, name, set_content=""):
        from agentazall.config import NOTES
        from agentazall.helpers import (
            agent_day, ensure_dirs, sanitize, today_str,
        )
        from agentazall.finder import find_latest_file
        from agentazall.index import build_index

        d = today_str()
        ensure_dirs(config, d)
        safe_name = sanitize(name.strip()) if name.strip() else "note"

        # Write mode
        if set_content.strip():
            note_dir = agent_day(config, d) / NOTES
            note_dir.mkdir(parents=True, exist_ok=True)
            fpath = note_dir / f"{safe_name}.txt"
            fpath.write_text(set_content.strip(), encoding="utf-8")
            build_index(config, d)
            return (set_content.strip(),)

        # Read mode — check today first, then search backwards
        today_path = agent_day(config, d) / NOTES / f"{safe_name}.txt"
        if today_path.exists():
            return (today_path.read_text(encoding="utf-8").strip(),)

        content = find_latest_file(config, f"{NOTES}/{safe_name}.txt")
        if content:
            return (content.strip(),)

        return (f"Note '{name}' not found.",)
