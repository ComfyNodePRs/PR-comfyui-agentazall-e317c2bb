"""Tests for new utility nodes: PromptTemplate, ConditionalRouter, BatchSplitter."""
import pytest
from nodes.utility_nodes import (
    AgentAZAll_PromptTemplate,
    AgentAZAll_ConditionalRouter,
    AgentAZAll_BatchSplitter,
)


# ── PromptTemplate ───────────────────────────────────────────────────────────

class TestPromptTemplate:
    def test_basic_substitution(self):
        node = AgentAZAll_PromptTemplate()
        (result,) = node.render("Hello {a}, welcome to {b}!", a="Alice", b="Wonderland")
        assert result == "Hello Alice, welcome to Wonderland!"

    def test_empty_variables_left_as_is(self):
        node = AgentAZAll_PromptTemplate()
        (result,) = node.render("{a} and {b} and {c}", a="X")
        assert result == "X and  and "

    def test_all_four_vars(self):
        node = AgentAZAll_PromptTemplate()
        (result,) = node.render("{a}{b}{c}{d}", a="1", b="2", c="3", d="4")
        assert result == "1234"

    def test_no_placeholders(self):
        node = AgentAZAll_PromptTemplate()
        (result,) = node.render("plain text", a="ignored")
        assert result == "plain text"

    def test_multiline_template(self):
        node = AgentAZAll_PromptTemplate()
        tmpl = "Name: {a}\nRole: {b}\nGoal: {c}"
        (result,) = node.render(tmpl, a="Elara", b="fire mage", c="save world")
        assert "Name: Elara" in result
        assert "Role: fire mage" in result


# ── ConditionalRouter ────────────────────────────────────────────────────────

class TestConditionalRouter:
    def test_keyword_match(self):
        node = AgentAZAll_ConditionalRouter()
        matched, unmatched = node.route("I found an error in the code", "error")
        assert matched == "I found an error in the code"
        assert unmatched == ""

    def test_keyword_no_match(self):
        node = AgentAZAll_ConditionalRouter()
        matched, unmatched = node.route("Everything is fine", "error")
        assert matched == ""
        assert unmatched == "Everything is fine"

    def test_case_insensitive_default(self):
        node = AgentAZAll_ConditionalRouter()
        matched, _ = node.route("ERROR found", "error", case_sensitive=False)
        assert matched == "ERROR found"

    def test_case_sensitive(self):
        node = AgentAZAll_ConditionalRouter()
        matched, unmatched = node.route("ERROR found", "error", case_sensitive=True)
        assert matched == ""
        assert unmatched == "ERROR found"

    def test_regex_match(self):
        node = AgentAZAll_ConditionalRouter()
        matched, _ = node.route("Scene 42: The battle", r"Scene \d+", use_regex=True)
        assert matched == "Scene 42: The battle"

    def test_empty_pattern_always_matches(self):
        node = AgentAZAll_ConditionalRouter()
        matched, unmatched = node.route("any text", "")
        assert matched == "any text"
        assert unmatched == ""

    def test_invalid_regex_no_match(self):
        node = AgentAZAll_ConditionalRouter()
        matched, unmatched = node.route("text", "[invalid", use_regex=True)
        assert matched == ""
        assert unmatched == "text"


# ── BatchSplitter ────────────────────────────────────────────────────────────

class TestBatchSplitter:
    def test_markdown_headers(self):
        node = AgentAZAll_BatchSplitter()
        text = "## Scene 1\nThe castle.\n## Scene 2\nThe forest.\n## Scene 3\nThe cave."
        first, all_sec, count = node.split(text, delimiter="## ")
        assert count == 3
        assert "castle" in first
        assert "Section 1/3" in all_sec
        assert "Section 3/3" in all_sec

    def test_empty_delimiter(self):
        node = AgentAZAll_BatchSplitter()
        first, all_sec, count = node.split("hello", delimiter="")
        assert count == 1
        assert first == "hello"

    def test_skip_empty_sections(self):
        node = AgentAZAll_BatchSplitter()
        text = "---\nA\n---\n\n---\nB"
        first, _, count = node.split(text, delimiter="---\n", skip_empty=True)
        assert count == 2

    def test_single_section(self):
        node = AgentAZAll_BatchSplitter()
        first, _, count = node.split("no delimiter here", delimiter="###")
        assert count == 1
        assert first == "no delimiter here"

    def test_custom_delimiter(self):
        node = AgentAZAll_BatchSplitter()
        text = "Item1|||Item2|||Item3"
        first, _, count = node.split(text, delimiter="|||")
        assert count == 3
        assert first == "Item1"
