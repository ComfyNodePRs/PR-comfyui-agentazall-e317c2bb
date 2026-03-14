"""AgentAZAll ComfyUI nodes — configuration and identity."""

import hashlib
import json
import os
import time
from datetime import datetime
from pathlib import Path


class AgentAZAll_Setup:
    """Initialize an AgentAZAll agent configuration.

    Creates or loads a config dict that all other AZAll nodes consume.
    On first run, auto-creates the mailbox directory structure.
    """

    CATEGORY = "AgentAZAll"
    RETURN_TYPES = ("AZALL_CONFIG",)
    RETURN_NAMES = ("config",)
    FUNCTION = "setup"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "agent_name": ("STRING", {
                    "default": "comfyui-agent@localhost",
                    "multiline": False,
                }),
            },
            "optional": {
                "mailbox_dir": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "Leave empty for ./agentazall_data/mailboxes",
                }),
                "config_path": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "Leave empty to auto-create",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def setup(self, agent_name, mailbox_dir="", config_path=""):
        # If user provides an existing config, load it directly
        if config_path and Path(config_path).exists():
            from agentazall.config import load_config
            cfg = load_config(Path(config_path))
            # Override agent name if explicitly provided and different
            if agent_name and agent_name != "comfyui-agent@localhost":
                cfg["agent_name"] = agent_name
            from agentazall.helpers import ensure_dirs
            ensure_dirs(cfg)
            return (cfg,)

        # Determine mailbox directory — NEVER use user home/appdata
        if not mailbox_dir:
            mailbox_dir = os.path.join(os.getcwd(), "agentazall_data", "mailboxes")
        mailbox_dir = str(Path(mailbox_dir).resolve())

        # Determine config path
        if not config_path:
            config_path = str(Path(mailbox_dir).parent / "config.json")
        config_path = Path(config_path)

        # Build config dict
        agent_key = hashlib.sha256(
            f"{agent_name}:{os.urandom(32).hex()}:{time.time()}".encode()
        ).hexdigest()[:32]

        from agentazall.config import DEFAULT_CONFIG
        cfg = dict(DEFAULT_CONFIG)
        cfg["agent_name"] = agent_name
        cfg["agent_key"] = agent_key
        cfg["mailbox_dir"] = mailbox_dir
        cfg["transport"] = "agenttalk"
        cfg["log_file"] = str(Path(mailbox_dir).parent / "logs" / "agentazall.log")
        cfg["_config_path"] = str(config_path.resolve())

        # Write config if it doesn't exist
        if not config_path.exists():
            config_path.parent.mkdir(parents=True, exist_ok=True)
            out = {k: v for k, v in cfg.items() if not k.startswith("_")}
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2)

            # Store agent key
            from agentazall.helpers import agent_base
            base = agent_base(cfg)
            base.mkdir(parents=True, exist_ok=True)
            key_file = base / ".agent_key"
            key_file.write_text(json.dumps({
                "agent": agent_name,
                "key": agent_key,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "allow_memory_sharing": False,
            }, indent=2), encoding="utf-8")
        else:
            # Config already exists — load it
            from agentazall.config import load_config
            cfg = load_config(config_path)
            if agent_name and agent_name != "comfyui-agent@localhost":
                cfg["agent_name"] = agent_name

        # Ensure directory structure exists
        from agentazall.helpers import ensure_dirs
        ensure_dirs(cfg)

        return (cfg,)


class AgentAZAll_WhoAmI:
    """Get or set the agent's identity description."""

    CATEGORY = "AgentAZAll"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("identity",)
    FUNCTION = "whoami"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "set_identity": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Leave empty to read current identity",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def whoami(self, config, set_identity=""):
        from agentazall.config import WHO_AM_I
        from agentazall.helpers import agent_day, ensure_dirs, today_str
        from agentazall.finder import find_latest_file
        from agentazall.index import build_index

        d = today_str()
        ensure_dirs(config, d)

        # Set identity if provided
        if set_identity.strip():
            id_dir = agent_day(config, d) / WHO_AM_I
            id_dir.mkdir(parents=True, exist_ok=True)
            (id_dir / "identity.txt").write_text(
                set_identity.strip(), encoding="utf-8"
            )
            build_index(config, d)
            return (set_identity.strip(),)

        # Read current identity
        content = find_latest_file(config, f"{WHO_AM_I}/identity.txt")
        if content:
            return (content.strip(),)
        return (f"I am {config['agent_name']}",)


class AgentAZAll_Doing:
    """Get or set the agent's current task status."""

    CATEGORY = "AgentAZAll"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("status",)
    FUNCTION = "doing"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "config": ("AZALL_CONFIG",),
            },
            "optional": {
                "set_status": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Leave empty to read current status",
                }),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def doing(self, config, set_status=""):
        from agentazall.config import WHAT_AM_I_DOING
        from agentazall.helpers import agent_day, ensure_dirs, today_str
        from agentazall.finder import find_latest_file
        from agentazall.index import build_index

        d = today_str()
        ensure_dirs(config, d)

        # Set status if provided
        if set_status.strip():
            task_dir = agent_day(config, d) / WHAT_AM_I_DOING
            task_dir.mkdir(parents=True, exist_ok=True)
            (task_dir / "tasks.txt").write_text(
                set_status.strip(), encoding="utf-8"
            )
            build_index(config, d)
            return (set_status.strip(),)

        # Read current status
        content = find_latest_file(config, f"{WHAT_AM_I_DOING}/tasks.txt")
        if content:
            return (content.strip(),)
        return ("No active tasks.",)
