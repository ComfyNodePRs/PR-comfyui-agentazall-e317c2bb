"""Tests for AgentAZAll ComfyUI utility nodes (TextDisplay, TextCombine)."""

import pytest

from nodes.utility_nodes import AgentAZAll_TextDisplay, AgentAZAll_TextCombine


class TestTextDisplay:

    def test_display_returns_ui(self):
        """TextDisplay returns UI dict with text content."""
        node = AgentAZAll_TextDisplay()
        result = node.display("Hello, world!")
        assert result == {"ui": {"text": ["Hello, world!"]}}


class TestTextCombine:

    def test_default_separator(self):
        """TextCombine joins with default double-newline separator."""
        node = AgentAZAll_TextCombine()
        (result,) = node.combine("Part A", "Part B")
        assert result == "Part A\n\nPart B"

    def test_custom_separator(self):
        """TextCombine uses custom separator."""
        node = AgentAZAll_TextCombine()
        (result,) = node.combine("One", "Two", " | ")
        assert result == "One | Two"
