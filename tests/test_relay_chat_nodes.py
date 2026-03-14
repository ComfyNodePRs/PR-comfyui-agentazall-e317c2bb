"""Tests for Relay and ChatHistory nodes."""
import json
import pytest
from nodes.messaging_nodes import (
    AgentAZAll_Send,
    AgentAZAll_Inbox,
    AgentAZAll_Relay,
    AgentAZAll_ChatHistory,
)


# ── Relay ────────────────────────────────────────────────────────────────────

class TestRelay:
    def test_relay_delivers_message(self, dual_agent_config):
        cfg_a, cfg_b = dual_agent_config

        # Alpha sends to Beta
        send = AgentAZAll_Send()
        (conf,) = send.send(cfg_a, to="beta@localhost",
                            subject="Test", body="Hello Beta")
        assert "Message queued" in conf

        # Relay from Alpha
        relay = AgentAZAll_Relay()
        (report,) = relay.relay(cfg_a)
        assert "Delivered 1 message(s)" in report
        assert "beta@localhost" in report

    def test_relay_no_messages(self, agent_config):
        relay = AgentAZAll_Relay()
        (report,) = relay.relay(agent_config)
        assert "No messages to deliver" in report

    def test_relay_moves_to_sent(self, dual_agent_config):
        from pathlib import Path
        from agentazall.helpers import agent_day, today_str
        cfg_a, cfg_b = dual_agent_config

        send = AgentAZAll_Send()
        send.send(cfg_a, to="beta@localhost", subject="Test", body="Hi")

        # Outbox should have 1 message before relay
        d = today_str()
        outbox = agent_day(cfg_a, d) / "outbox"
        assert len(list(outbox.glob("*.txt"))) == 1

        relay = AgentAZAll_Relay()
        relay.relay(cfg_a)

        # Outbox empty, sent has 1
        assert len(list(outbox.glob("*.txt"))) == 0
        sent = agent_day(cfg_a, d) / "sent"
        assert len(list(sent.glob("*.txt"))) == 1

    def test_relay_recipient_can_read(self, dual_agent_config):
        cfg_a, cfg_b = dual_agent_config

        # Alpha sends, then relay
        send = AgentAZAll_Send()
        send.send(cfg_a, to="beta@localhost", subject="Greetings",
                  body="Hello from Alpha")
        relay = AgentAZAll_Relay()
        relay.relay(cfg_a)

        # Beta checks inbox
        inbox = AgentAZAll_Inbox()
        (result,) = inbox.inbox(cfg_b)
        assert "Greetings" in result
        assert "alpha@localhost" in result

    def test_relay_multiple_messages(self, dual_agent_config):
        cfg_a, cfg_b = dual_agent_config

        send = AgentAZAll_Send()
        send.send(cfg_a, to="beta@localhost", subject="Msg 1", body="First")
        send.send(cfg_a, to="beta@localhost", subject="Msg 2", body="Second")

        relay = AgentAZAll_Relay()
        (report,) = relay.relay(cfg_a)
        assert "Delivered 2 message(s)" in report


# ── ChatHistory ──────────────────────────────────────────────────────────────

class TestChatHistory:
    def test_add_user_message(self, agent_config):
        node = AgentAZAll_ChatHistory()
        raw, fmt = node.update(agent_config, session_name="test",
                               user_message="Hello!")
        history = json.loads(raw)
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert "[User]: Hello!" in fmt

    def test_add_both_messages(self, agent_config):
        node = AgentAZAll_ChatHistory()
        raw, fmt = node.update(agent_config, session_name="test",
                               user_message="Hi",
                               assistant_message="Hello! How can I help?")
        history = json.loads(raw)
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"

    def test_history_persists(self, agent_config):
        node = AgentAZAll_ChatHistory()
        # First turn
        node.update(agent_config, session_name="persist",
                    user_message="Turn 1")
        # Second turn
        raw, fmt = node.update(agent_config, session_name="persist",
                               user_message="Turn 2")
        history = json.loads(raw)
        assert len(history) == 2
        assert "Turn 1" in history[0]["content"]
        assert "Turn 2" in history[1]["content"]

    def test_clear_history(self, agent_config):
        node = AgentAZAll_ChatHistory()
        node.update(agent_config, session_name="clear",
                    user_message="Old message")
        raw, _ = node.update(agent_config, session_name="clear",
                             user_message="Fresh start",
                             clear_history=True)
        history = json.loads(raw)
        assert len(history) == 1
        assert history[0]["content"] == "Fresh start"

    def test_max_turns_trimming(self, agent_config):
        node = AgentAZAll_ChatHistory()
        # Add 5 turns (10 messages)
        for i in range(5):
            node.update(agent_config, session_name="trim",
                        user_message=f"User {i}",
                        assistant_message=f"Bot {i}")
        # Set max_turns=2 (keeps last 4 messages = 2 turns)
        raw, _ = node.update(agent_config, session_name="trim",
                             max_turns=2)
        history = json.loads(raw)
        assert len(history) == 4
        assert "User 3" in history[0]["content"]

    def test_empty_messages_not_added(self, agent_config):
        node = AgentAZAll_ChatHistory()
        raw, fmt = node.update(agent_config, session_name="empty",
                               user_message="", assistant_message="")
        history = json.loads(raw)
        assert len(history) == 0
        assert "No conversation history" in fmt

    def test_separate_sessions(self, agent_config):
        node = AgentAZAll_ChatHistory()
        node.update(agent_config, session_name="session-a",
                    user_message="Session A")
        node.update(agent_config, session_name="session-b",
                    user_message="Session B")

        raw_a, _ = node.update(agent_config, session_name="session-a")
        raw_b, _ = node.update(agent_config, session_name="session-b")

        hist_a = json.loads(raw_a)
        hist_b = json.loads(raw_b)
        assert any("Session A" in m["content"] for m in hist_a)
        assert any("Session B" in m["content"] for m in hist_b)
        assert not any("Session B" in m["content"] for m in hist_a)
