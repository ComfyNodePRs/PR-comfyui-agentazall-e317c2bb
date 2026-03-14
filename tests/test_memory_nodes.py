"""Tests for AgentAZAll ComfyUI memory nodes (Remember, Recall, Note)."""

import pytest

from nodes.memory_nodes import AgentAZAll_Remember, AgentAZAll_Recall, AgentAZAll_Note


class TestRemember:

    def test_remember_stores(self, agent_config):
        """Remember stores a new memory file."""
        node = AgentAZAll_Remember()
        (result,) = node.remember(agent_config, "The sky is blue.", "sky-color")
        assert "sky-color" in result

    def test_remember_appends(self, agent_config):
        """Remember appends to existing memory with same title."""
        node = AgentAZAll_Remember()
        node.remember(agent_config, "First observation.", "observations")
        node.remember(agent_config, "Second observation.", "observations")

        # Verify via recall
        recall_node = AgentAZAll_Recall()
        (results,) = recall_node.recall(agent_config, "observation")
        assert "observation" in results.lower()

    def test_remember_auto_title(self, agent_config):
        """Remember generates timestamp title when none provided."""
        node = AgentAZAll_Remember()
        (result,) = node.remember(agent_config, "Untitled memory.", "")
        assert "Memory stored:" in result


class TestRecall:

    def test_recall_empty(self, agent_config):
        """Recall returns 'no memories' when nothing stored."""
        node = AgentAZAll_Recall()
        (result,) = node.recall(agent_config, "anything")
        assert "No memories" in result

    def test_recall_with_query(self, agent_config):
        """Recall finds matching memories by query."""
        remember = AgentAZAll_Remember()
        remember.remember(agent_config, "Dragons have scales.", "dragon-facts")
        remember.remember(agent_config, "Cats have whiskers.", "cat-facts")

        node = AgentAZAll_Recall()
        (result,) = node.recall(agent_config, "dragon")
        assert "dragon" in result.lower()
        assert "cat" not in result.lower()

    def test_recall_all(self, agent_config):
        """Recall without query returns full memory index."""
        remember = AgentAZAll_Remember()
        remember.remember(agent_config, "Memory one.", "mem-1")
        remember.remember(agent_config, "Memory two.", "mem-2")

        node = AgentAZAll_Recall()
        (result,) = node.recall(agent_config, "")
        assert "mem-1" in result
        assert "mem-2" in result

    def test_recall_case_insensitive(self, agent_config):
        """Recall search is case-insensitive."""
        remember = AgentAZAll_Remember()
        remember.remember(agent_config, "UPPERCASE CONTENT", "upper")

        node = AgentAZAll_Recall()
        (result,) = node.recall(agent_config, "uppercase")
        assert "upper" in result.lower()


class TestNote:

    def test_note_write(self, agent_config):
        """Note writes content and returns it."""
        node = AgentAZAll_Note()
        (result,) = node.note(agent_config, "plot-outline", "Chapter 1: The beginning.")
        assert "Chapter 1" in result

    def test_note_read(self, agent_config):
        """Note reads previously written content."""
        node = AgentAZAll_Note()
        node.note(agent_config, "character-sheet", "Name: Elara\nClass: Mage")
        (result,) = node.note(agent_config, "character-sheet", "")
        assert "Elara" in result

    def test_note_not_found(self, agent_config):
        """Note returns 'not found' for non-existent note."""
        node = AgentAZAll_Note()
        (result,) = node.note(agent_config, "nonexistent", "")
        assert "not found" in result.lower()
