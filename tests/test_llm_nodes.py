"""Tests for AgentAZAll ComfyUI LLM node (mocked HTTP)."""

import json
from unittest.mock import patch, MagicMock

import pytest

from nodes.llm_nodes import AgentAZAll_LLM


class TestLLM:

    def _mock_response(self, text, tokens=100):
        """Create a mock urlopen response."""
        body = json.dumps({
            "choices": [{"message": {"content": text}}],
            "usage": {"total_tokens": tokens},
        }).encode("utf-8")

        mock_resp = MagicMock()
        mock_resp.read.return_value = body
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)
        return mock_resp

    @patch("nodes.llm_nodes.urlopen")
    def test_success(self, mock_urlopen):
        """LLM returns generated text on success."""
        mock_urlopen.return_value = self._mock_response("Hello, world!")

        node = AgentAZAll_LLM()
        (result,) = node.query(
            "You are helpful.", "Say hello.",
            api_url="http://localhost:11434/v1/chat/completions",
        )
        assert result == "Hello, world!"

        # Verify correct payload was sent
        call_args = mock_urlopen.call_args
        req = call_args[0][0]
        payload = json.loads(req.data)
        assert payload["messages"][0]["role"] == "system"
        assert payload["messages"][1]["role"] == "user"

    @patch("nodes.llm_nodes.urlopen")
    def test_think_block_stripping(self, mock_urlopen):
        """LLM strips <think>...</think> blocks from response."""
        mock_urlopen.return_value = self._mock_response(
            "<think>Let me reason about this...</think>The answer is 42."
        )

        node = AgentAZAll_LLM()
        (result,) = node.query("System.", "Question.")
        assert result == "The answer is 42."
        assert "<think>" not in result

    @patch("nodes.llm_nodes.urlopen")
    def test_error_handling(self, mock_urlopen):
        """LLM returns error string on HTTP failure."""
        from urllib.error import URLError
        mock_urlopen.side_effect = URLError("Connection refused")

        node = AgentAZAll_LLM()
        (result,) = node.query("System.", "Question.")
        assert "[LLM_ERROR]" in result
        assert "Connection" in result

    @patch("nodes.llm_nodes.urlopen")
    def test_empty_response(self, mock_urlopen):
        """LLM handles empty response gracefully."""
        mock_urlopen.return_value = self._mock_response("")

        node = AgentAZAll_LLM()
        (result,) = node.query("System.", "Question.")
        assert "[LLM_ERROR]" in result
        assert "Empty" in result
