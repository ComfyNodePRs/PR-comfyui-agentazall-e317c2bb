"""Tests for AgentAZAll ComfyUI config nodes (Setup, WhoAmI, Doing)."""

import json
from pathlib import Path

import pytest

from nodes.config_nodes import AgentAZAll_Setup, AgentAZAll_WhoAmI, AgentAZAll_Doing


class TestSetup:

    def test_setup_creates_config(self, tmp_path):
        """Setup node creates config and directory structure."""
        node = AgentAZAll_Setup()
        mailbox_dir = str(tmp_path / "mailboxes")
        config_path = str(tmp_path / "config.json")

        (cfg,) = node.setup("test-node@localhost", mailbox_dir, config_path)

        assert cfg["agent_name"] == "test-node@localhost"
        assert cfg["mailbox_dir"] == str(Path(mailbox_dir).resolve())
        assert Path(config_path).exists()
        assert (Path(mailbox_dir) / "test-node@localhost").is_dir()

    def test_setup_loads_existing_config(self, tmp_path):
        """Setup node loads an existing config.json."""
        config_path = tmp_path / "config.json"
        config_path.write_text(json.dumps({
            "agent_name": "existing@localhost",
            "agent_key": "abc123",
            "mailbox_dir": str(tmp_path / "mailboxes"),
        }), encoding="utf-8")

        node = AgentAZAll_Setup()
        (cfg,) = node.setup("comfyui-agent@localhost", "", str(config_path))

        assert cfg["agent_name"] == "existing@localhost"

    def test_setup_overrides_agent_name(self, tmp_path):
        """Setup node overrides agent name when explicitly provided."""
        config_path = tmp_path / "config.json"
        config_path.write_text(json.dumps({
            "agent_name": "old@localhost",
            "agent_key": "abc123",
            "mailbox_dir": str(tmp_path / "mailboxes"),
        }), encoding="utf-8")

        node = AgentAZAll_Setup()
        (cfg,) = node.setup("new-agent@localhost", "", str(config_path))

        assert cfg["agent_name"] == "new-agent@localhost"


class TestWhoAmI:

    def test_whoami_set_identity(self, agent_config):
        """WhoAmI sets and returns identity."""
        node = AgentAZAll_WhoAmI()
        (result,) = node.whoami(agent_config, "I am a test agent for ComfyUI.")
        assert result == "I am a test agent for ComfyUI."

    def test_whoami_read_identity(self, agent_config):
        """WhoAmI reads previously set identity."""
        node = AgentAZAll_WhoAmI()
        node.whoami(agent_config, "I am the recall agent.")
        (result,) = node.whoami(agent_config, "")
        assert "recall agent" in result

    def test_whoami_default(self, agent_config):
        """WhoAmI returns agent name when no identity is set."""
        node = AgentAZAll_WhoAmI()
        (result,) = node.whoami(agent_config, "")
        assert agent_config["agent_name"] in result


class TestDoing:

    def test_doing_set_status(self, agent_config):
        """Doing sets and returns task status."""
        node = AgentAZAll_Doing()
        (result,) = node.doing(agent_config, "CURRENT: Building nodes. NEXT: Testing.")
        assert "Building nodes" in result

    def test_doing_read_status(self, agent_config):
        """Doing reads previously set status."""
        node = AgentAZAll_Doing()
        node.doing(agent_config, "Working on chapter 3.")
        (result,) = node.doing(agent_config, "")
        assert "chapter 3" in result

    def test_doing_default(self, agent_config):
        """Doing returns default when no status is set."""
        node = AgentAZAll_Doing()
        (result,) = node.doing(agent_config, "")
        assert "No active tasks" in result
