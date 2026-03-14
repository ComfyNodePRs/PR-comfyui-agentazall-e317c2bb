"""AgentAZAll ComfyUI nodes — inter-agent messaging."""


class AgentAZAll_Send:
    """Send a message to another agent.

    Messages are queued in the outbox as plain text files.
    If transport is configured, they are synced automatically.
    """

    CATEGORY = "AgentAZAll/Messaging"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("confirmation",)
    FUNCTION = "send"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "to": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "recipient-agent@localhost",
                }),
                "subject": ("STRING", {
                    "default": "",
                    "multiline": False,
                }),
                "body": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Message body",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def send(self, config, to, subject, body):
        from agentazall.config import OUTBOX
        from agentazall.helpers import agent_day, ensure_dirs, today_str
        from agentazall.messages import format_message
        from agentazall.index import build_index

        if not to.strip():
            return ("Error: 'to' field is required.",)
        if not subject.strip():
            return ("Error: 'subject' field is required.",)

        d = today_str()
        ensure_dirs(config, d)

        # Try to sign if we have keys
        signing_key = None
        pk_b64 = None
        try:
            from agentazall.identity import load_keypair, public_key_b64
            from agentazall.helpers import agent_base
            kp = load_keypair(agent_base(config))
            if kp:
                signing_key, vk = kp
                pk_b64 = public_key_b64(vk)
        except Exception:
            pass

        content, msg_id = format_message(
            config["agent_name"], to.strip(), subject.strip(), body.strip(),
            signing_key=signing_key, public_key_b64=pk_b64,
        )

        outbox = agent_day(config, d) / OUTBOX
        outbox.mkdir(parents=True, exist_ok=True)
        fpath = outbox / f"{msg_id}.txt"
        fpath.write_text(content, encoding="utf-8")

        build_index(config, d)

        return (f"Message queued: {msg_id} -> {to.strip()}",)


class AgentAZAll_Inbox:
    """List inbox messages for the current agent.

    Returns a formatted summary of all received messages.
    """

    CATEGORY = "AgentAZAll/Messaging"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("inbox",)
    FUNCTION = "inbox"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "show_all_dates": ("BOOLEAN", {"default": False}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def inbox(self, config, show_all_dates=False):
        from agentazall.config import INBOX
        from agentazall.helpers import agent_day, date_dirs, today_str
        from agentazall.messages import parse_headers_only

        dates = sorted(date_dirs(config), reverse=True) if show_all_dates else [today_str()]
        lines = []
        total = 0

        for d in dates:
            inbox_dir = agent_day(config, d) / INBOX
            if not inbox_dir.is_dir():
                continue
            msgs = sorted(inbox_dir.glob("*.txt"))
            if not msgs:
                continue

            lines.append(f"=== {d} ({len(msgs)} messages) ===")
            for msg_file in msgs:
                h = parse_headers_only(msg_file)
                if not h:
                    continue
                status = h.get("Status", "?").upper()
                frm = h.get("From", "?")
                subj = h.get("Subject", "?")
                mid = h.get("Message-ID", msg_file.stem)
                lines.append(f"  [{status}] From: {frm} | Subject: {subj} | ID: {mid}")
                total += 1
            lines.append("")

        if not lines:
            return ("Inbox is empty.",)

        header = f"Inbox: {total} message(s)\n\n"
        return (header + "\n".join(lines),)


class AgentAZAll_ReadMessage:
    """Read a specific message by ID.

    Returns the full message content including headers and body.
    Marks the message as read.
    """

    CATEGORY = "AgentAZAll/Messaging"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("message",)
    FUNCTION = "read_message"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "message_id": ("STRING", {
                    "default": "",
                    "multiline": False,
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def read_message(self, config, message_id):
        from agentazall.finder import find_message
        from agentazall.messages import parse_message
        from agentazall.index import build_index
        from agentazall.helpers import today_str

        if not message_id.strip():
            return ("Error: message_id is required.",)

        path = find_message(config, message_id.strip())
        if not path:
            return (f"Message not found: {message_id}",)

        headers, body = parse_message(path)
        if not headers:
            return (f"Could not parse message: {message_id}",)

        # Mark as read
        content = path.read_text(encoding="utf-8")
        if "Status: new" in content:
            content = content.replace("Status: new", "Status: read", 1)
            path.write_text(content, encoding="utf-8")
            build_index(config, today_str())

        # Format output
        header_lines = [f"{k}: {v}" for k, v in headers.items()]
        return ("\n".join(header_lines) + "\n---\n" + (body or ""),)


class AgentAZAll_Relay:
    """Deliver messages from outbox to recipients' inboxes.

    Scans the sender's outbox, copies each message to the recipient's
    inbox (based on the To: header), and moves the original to sent/.
    Both agents must share the same mailbox_dir (local delivery).
    """

    CATEGORY = "AgentAZAll/Messaging"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("delivery_report",)
    FUNCTION = "relay"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def relay(self, config):
        import shutil
        from pathlib import Path
        from agentazall.config import OUTBOX
        from agentazall.helpers import agent_day, date_dirs, today_str
        from agentazall.messages import parse_headers_only
        from agentazall.index import build_index

        mailbox_dir = Path(config["mailbox_dir"])
        delivered = []
        errors = []

        for d in sorted(date_dirs(config), reverse=True):
            outbox = agent_day(config, d) / OUTBOX
            if not outbox.is_dir():
                continue

            for msg_file in sorted(outbox.glob("*.txt")):
                h = parse_headers_only(msg_file)
                if not h:
                    continue

                to_agent = h.get("To", "").strip()
                if not to_agent:
                    continue

                try:
                    # Build recipient inbox path
                    recipient_inbox = mailbox_dir / to_agent / d / "inbox"
                    recipient_inbox.mkdir(parents=True, exist_ok=True)

                    dest = recipient_inbox / msg_file.name
                    shutil.copy2(str(msg_file), str(dest))

                    # Ensure Status: new in recipient's copy
                    content = dest.read_text(encoding="utf-8")
                    if "Status:" not in content:
                        content = content.replace(
                            "\n---\n", "\nStatus: new\n---\n", 1
                        )
                        dest.write_text(content, encoding="utf-8")

                    # Move to sender's sent
                    sent_dir = agent_day(config, d) / "sent"
                    sent_dir.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(msg_file), str(sent_dir / msg_file.name))

                    subj = h.get("Subject", "?")
                    delivered.append(f"  -> {to_agent}: {subj}")
                except Exception as e:
                    errors.append(f"  [ERROR] {msg_file.name}: {e}")

        build_index(config, today_str())

        if not delivered and not errors:
            return ("No messages to deliver.",)

        report = f"Delivered {len(delivered)} message(s):\n"
        report += "\n".join(delivered)
        if errors:
            report += f"\n\nErrors ({len(errors)}):\n" + "\n".join(errors)
        return (report,)


class AgentAZAll_ChatHistory:
    """Maintain multi-turn conversation history across workflow runs.

    Each queue execution can add a user and/or assistant message.
    History persists as a JSON note, enabling multi-turn LLM
    conversations in ComfyUI.
    """

    CATEGORY = "AgentAZAll/Messaging"
    RETURN_TYPES = ("STRING", "STRING",)
    RETURN_NAMES = ("history_json", "formatted_history",)
    FUNCTION = "update"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
                "session_name": ("STRING", {
                    "default": "chat",
                    "multiline": False,
                }),
            },
            "optional": {
                "user_message": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "New user message to add",
                }),
                "assistant_message": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "LLM response to add (connect from LLM)",
                }),
                "max_turns": ("INT", {
                    "default": 20, "min": 1, "max": 100,
                }),
                "clear_history": ("BOOLEAN", {"default": False}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def update(self, config, session_name="chat", user_message="",
               assistant_message="", max_turns=20, clear_history=False):
        import json
        from agentazall.config import NOTES
        from agentazall.helpers import (
            agent_day, ensure_dirs, sanitize, today_str,
        )
        from agentazall.finder import find_latest_file

        d = today_str()
        ensure_dirs(config, d)
        safe = sanitize(session_name.strip()) if session_name.strip() else "chat"
        note_name = f"chat-history-{safe}"

        # Load existing history
        history = []
        if not clear_history:
            note_dir = agent_day(config, d) / NOTES
            fpath = note_dir / f"{note_name}.txt"
            if fpath.exists():
                try:
                    history = json.loads(
                        fpath.read_text(encoding="utf-8")
                    )
                except (json.JSONDecodeError, ValueError):
                    history = []
            else:
                content = find_latest_file(config, f"{NOTES}/{note_name}.txt")
                if content:
                    try:
                        history = json.loads(content)
                    except (json.JSONDecodeError, ValueError):
                        history = []

        # Add new messages
        if user_message.strip():
            history.append({"role": "user", "content": user_message.strip()})
        if assistant_message.strip():
            history.append({
                "role": "assistant", "content": assistant_message.strip(),
            })

        # Trim to max_turns
        max_entries = max_turns * 2
        if len(history) > max_entries:
            history = history[-max_entries:]

        # Save
        note_dir = agent_day(config, d) / NOTES
        note_dir.mkdir(parents=True, exist_ok=True)
        fpath = note_dir / f"{note_name}.txt"
        fpath.write_text(json.dumps(history, indent=2), encoding="utf-8")

        # Format for display
        formatted = []
        for msg in history:
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")
            formatted.append(f"[{role}]: {content}")

        raw = json.dumps(history)
        fmt = "\n\n".join(formatted) if formatted else "No conversation history."
        return (raw, fmt)
