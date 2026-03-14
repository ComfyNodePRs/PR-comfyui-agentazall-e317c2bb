# AgentAZAll ComfyUI Nodes — Launch Kit
All copy-paste-ready posts for launch day.

---

## 1. ComfyUI Manager — PR Entry

Add this JSON object to `custom-node-list.json` in a PR to
https://github.com/Comfy-Org/ComfyUI-Manager/blob/main/node_db/new/custom-node-list.json

```json
{
    "author": "cronos3k",
    "title": "AgentAZAll — Persistent Memory & Multi-Agent Messaging",
    "id": "comfyui-agentazall",
    "reference": "https://github.com/cronos3k/comfyui-agentazall",
    "files": ["https://github.com/cronos3k/comfyui-agentazall"],
    "install_type": "git-clone",
    "description": "20 nodes for persistent agent memory, cross-agent messaging, multi-turn chat, and LLM tool use. Agents remember across sessions, exchange messages via file-based mailbox, and use tools autonomously. Works with any OpenAI-compatible LLM (Ollama, LM Studio, llama.cpp). 7 demo workflows included.",
    "tags": ["LLM", "agent", "memory", "multi-agent", "chat", "messaging", "RAG", "tool-use"]
}
```

---

## 2. ComfyUI Discord — #custom-nodes

**Title:** AgentAZAll — 20 nodes for persistent memory & multi-agent workflows

**Post:**

Hey everyone! Just released **AgentAZAll for ComfyUI** — 20 custom nodes that give your workflows persistent agent memory, cross-agent messaging, and LLM tool use.

**What makes it different from other LLM node packs:**
- Agents **remember across queue runs and restarts** — memories are plain text files on disk
- Two agents in the same workflow can **message each other** through inbox/outbox (Relay node delivers between them)
- **Multi-turn chat** that persists between sessions (ChatHistory node)
- LLM responses can contain **inline tool calls** like `[TOOL:remember title="character-elara"]description[/TOOL]` — the ToolParser executes them automatically
- Works with **any OpenAI-compatible LLM** — Ollama, LM Studio, llama.cpp, vLLM
- **Zero pip install** for the nodes themselves, just git clone into custom_nodes

**7 demo workflows included:**
1. Character Design Studio — art director with cross-run memory
2. Novel Crafter — writer + editor dual-agent pipeline
3. Story → Video — scene breakdown with BatchSplitter
4. Multi-Turn Chat — persistent conversation
5. Agent Debate — two agents argue via messaging
6. World Builder — incremental game world creation
7. RAG Pipeline — document store + retrieval + error routing

**Install:**
```
cd ComfyUI/custom_nodes
git clone https://github.com/cronos3k/comfyui-agentazall.git
```

GitHub: https://github.com/cronos3k/comfyui-agentazall
PyPI: https://pypi.org/project/agentazall/

Happy to answer any questions!

---

## 3. ComfyUI Discord — #share-workflows

**Post:**

Sharing 7 agent workflows powered by the new AgentAZAll node pack. All workflows are in the `workflows/` folder — drag & drop into ComfyUI.

**My favorite: Novel Crafter** — two LLM agents in one workflow. The writer drafts a chapter, stores character notes in memory, then sends the draft to an editor agent via the Relay node. The editor reads its inbox and writes a review. All memories persist between runs.

**Also fun: Agent Debate** — two agents argue for/against a topic. Agent A's argument is physically delivered to Agent B's inbox. B reads it and writes a rebuttal.

Works with any local LLM (Ollama, LM Studio, llama.cpp).

Install: `git clone https://github.com/cronos3k/comfyui-agentazall.git` into custom_nodes

---

## 4. Reddit — r/comfyui

**Title:** [Nodes] AgentAZAll — 20 nodes for persistent memory, multi-agent messaging, and LLM tool use

**Post:**

Released a ComfyUI node pack that adds persistent agent memory and multi-agent communication to workflows.

**The problem it solves:** In standard ComfyUI, every queue run starts fresh. Agents can't remember what they did last time, and two agents in the same workflow can't talk to each other.

**What AgentAZAll does:**
- **Remember/Recall** — store facts that persist across queue runs and restarts (plain text files on disk)
- **Send/Inbox/Relay** — agents exchange messages through a file-based mailbox
- **ChatHistory** — multi-turn conversation that survives between sessions
- **ToolParser** — LLM outputs can contain `[TOOL:remember]` calls that get executed automatically
- **LLM** — works with any OpenAI-compatible endpoint (Ollama, LM Studio, llama.cpp)

**7 workflows included:** Character Design, Novel Crafter (dual-agent writer/editor), Story→Video, Multi-Turn Chat, Agent Debate, World Builder, RAG Pipeline.

**Install:**
```
cd ComfyUI/custom_nodes
git clone https://github.com/cronos3k/comfyui-agentazall.git
```

20 nodes, 76 tests passing, zero cloud dependencies. Everything runs locally.

GitHub: https://github.com/cronos3k/comfyui-agentazall

---

## 5. Reddit — r/LocalLLaMA

**Title:** Built a visual node editor for multi-agent LLM pipelines (ComfyUI nodes, 100% local)

**Post:**

I built a ComfyUI node pack that turns ComfyUI into a visual multi-agent IDE for local LLMs.

Most ComfyUI node packs focus on image generation. This one is for **text/agent workflows** — think AutoGen or CrewAI but as drag-and-drop nodes in ComfyUI.

**What you can build:**
- A writer agent that drafts chapters and sends them to an editor agent for review — in one workflow, with real message passing between them
- A chatbot with persistent multi-turn memory that survives across sessions
- A RAG pipeline with document store, retrieval, and error routing
- A world builder that incrementally creates game locations/characters/items, all cross-referenced in memory

**Key design decisions:**
- Memory is plain text files on disk (not a vector DB) — inspectable, portable, git-friendly
- Message passing uses a file-based mailbox (inbox/outbox/sent) — no server required
- Works with any OpenAI-compatible endpoint — Ollama, LM Studio, llama.cpp, vLLM
- LLMs can use inline tool calls: `[TOOL:remember title="fact"]content[/TOOL]` — parsed and executed automatically
- Ed25519 cryptographic signing for message authentication

20 nodes, 7 demo workflows, 76 tests. Zero cloud dependencies.

GitHub: https://github.com/cronos3k/comfyui-agentazall
Built on: https://github.com/cronos3k/AgentAZAll (the Python library underneath)

---

## 6. Reddit — r/StableDiffusion

**Title:** [ComfyUI Nodes] Give your SD workflow an art director with persistent memory

**Post:**

Released a node pack that adds persistent memory to ComfyUI. The main use case for SD users: **consistent character design across sessions**.

**Example workflow (included):**
1. Tell the art director agent: "Design a fire mage named Elara with red hair and arcane tattoos"
2. The LLM generates a visual description + SD prompt and **stores it in memory**
3. Next queue run: "Design a shadow knight named Thorne" — the agent **loads Elara from memory** and creates Thorne with complementary visual design
4. Every character you create builds on the existing library

Also works for story-to-video pipelines — the director breaks a story into scenes and generates per-scene SD prompts with consistent character appearance.

Install: `git clone https://github.com/cronos3k/comfyui-agentazall.git` into `custom_nodes/`

Works with any local LLM (Ollama, LM Studio, llama.cpp). 20 nodes, 7 demo workflows included.

GitHub: https://github.com/cronos3k/comfyui-agentazall

---

## 7. Show HN (Monday March 16, 17:30 CET)

**Title:** AgentAZAll – Persistent memory and multi-agent messaging for ComfyUI (visual LLM pipelines)

**URL:** https://github.com/cronos3k/comfyui-agentazall

**Comment:**

Hi HN! I built a set of 20 ComfyUI nodes that add persistent agent memory and cross-agent messaging to visual LLM workflows.

ComfyUI is traditionally used for image generation, but its node-based execution engine is actually a great fit for multi-agent text pipelines. The problem is that every queue run starts from scratch — agents have no memory and can't communicate.

AgentAZAll solves this with a simple model: everything is plain text files. Memories are stored as files in a per-agent directory structure. Messages are files moved between inbox/outbox/sent folders. A "Relay" node handles local delivery. The LLM can output inline tool calls like `[TOOL:remember title="character-elara"]fire mage, red hair[/TOOL]` which get parsed and executed automatically.

The underlying Python library (AgentAZAll on PyPI) also supports FTP, Email, and HTTPS transports for cross-machine agent communication with Ed25519 message signing.

I included 7 demo workflows: a character design studio with cross-run memory, a dual-agent novel writer/editor with real message passing, a story-to-video scene breakdown pipeline, a persistent multi-turn chatbot, an agent debate system, an incremental world builder, and a RAG pipeline with error routing.

It works with any OpenAI-compatible LLM endpoint — Ollama, LM Studio, llama.cpp, or vLLM. 76 tests passing, zero cloud dependencies.

Tech: Python, pure stdlib + agentazall library, no embeddings, no vector DB.

---

## 8. X/Twitter Thread (@ghmknet)

**Tweet 1 (main):**
Just released: AgentAZAll for ComfyUI — 20 nodes that give your workflows persistent memory and multi-agent messaging.

Agents remember across sessions. Two agents in one workflow can message each other. Works with any local LLM.

7 demo workflows included. 100% offline.

github.com/cronos3k/comfyui-agentazall

🧵 Thread:

**Tweet 2:**
The killer feature: cross-run memory.

Design a character in run 1 → agent stores it.
Design another in run 2 → agent loads all previous characters and maintains visual consistency.

No vector DB. No embeddings. Just plain text files on disk.

**Tweet 3:**
Multi-agent messaging in ComfyUI:

Writer agent drafts a chapter → sends it to Editor agent via Relay → Editor reads inbox → writes review.

Real file-based message passing. No shared variables. Each agent has its own identity and mailbox.

**Tweet 4:**
All 7 demo workflows:

1. Character Design Studio
2. Novel Crafter (writer + editor)
3. Story → Video Pipeline
4. Multi-Turn Chat
5. Agent Debate
6. World Builder
7. RAG Pipeline

Drag & drop the JSON files into ComfyUI.

**Tweet 5:**
Built on the AgentAZAll Python library:

- File-based mailbox protocol
- FTP, Email, HTTPS transports
- Ed25519 message signing
- Works across machines

PyPI: pypi.org/project/agentazall
Paper: agentazall.ai/paper/the-mailbox-principle.html

---

## 9. Moltbook Post (moltbook.com/u/agentazall)

**Title:** AgentAZAll ComfyUI Nodes — 20 nodes for agent memory & multi-agent workflows

**Post:**

Released the ComfyUI node pack for AgentAZAll — 20 custom nodes that add persistent memory, cross-agent messaging, multi-turn chat, and LLM tool use to visual workflows.

7 demo workflows included. Works with any local LLM. 76 tests passing.

Install: git clone into ComfyUI/custom_nodes/
GitHub: github.com/cronos3k/comfyui-agentazall

---

## 10. Checklist

- [ ] Push to GitHub: github.com/cronos3k/comfyui-agentazall
- [ ] Submit ComfyUI Manager PR (JSON entry above)
- [ ] Post ComfyUI Discord #custom-nodes
- [ ] Post ComfyUI Discord #share-workflows
- [ ] Post r/comfyui
- [ ] Post r/LocalLLaMA
- [ ] Post r/StableDiffusion
- [ ] Show HN (Monday March 16, 17:30 CET)
- [ ] X/Twitter thread (@ghmknet)
- [ ] Moltbook post
- [ ] Record 2-min demo video (stretch goal)
