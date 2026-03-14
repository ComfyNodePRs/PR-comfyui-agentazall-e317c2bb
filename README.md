# ComfyUI AgentAZAll — Persistent Memory & Multi-Agent Messaging

Give your ComfyUI workflows **persistent memory** and **inter-agent communication** via plain text files.

No vector database. No embedding model. No cloud dependency.
Memories survive restarts. Agents talk over FTP, Email, and HTTPS.

## Install

```bash
pip install agentazall>=1.0.13
```

Then copy this folder into `ComfyUI/custom_nodes/comfyui-agentazall/`.

Or via ComfyUI Manager: search "AgentAZAll".

## 15 Nodes

### Config
| Node | What it does |
|------|-------------|
| **AZAll Setup** | Initialize agent config (name, mailbox directory) |
| **AZAll Who Am I** | Get or set agent identity description |
| **AZAll Current Task** | Get or set current task status |

### Memory
| Node | What it does |
|------|-------------|
| **AZAll Remember** | Store a persistent memory with title |
| **AZAll Recall** | Search memories across all dates |
| **AZAll Note** | Read/write named notes (plot outlines, character sheets) |

### Messaging
| Node | What it does |
|------|-------------|
| **AZAll Send Message** | Send message to another agent |
| **AZAll Inbox** | List received messages |
| **AZAll Read Message** | Read a specific message by ID |

### Integration
| Node | What it does |
|------|-------------|
| **AZAll System Prompt** | Assemble rich context (identity + memories + inbox + tools) into one prompt |
| **AZAll Tool Parser** | Parse `[TOOL:...]...[/TOOL]` from LLM output and execute |
| **AZAll File Browser** | Show agent's mailbox as a tree with annotations |

### LLM
| Node | What it does |
|------|-------------|
| **AZAll LLM** | OpenAI-compatible API (Ollama, LM Studio, llama.cpp, vLLM) |

### Utility
| Node | What it does |
|------|-------------|
| **AZAll Text Display** | Display text output |
| **AZAll Text Combine** | Join two text inputs |

## Demo Workflows

Three ready-to-load workflows in `workflows/`:

### 1. Consistent Character Design
Art director agent remembers character descriptions across sessions. Every new image prompt references stored characters for visual consistency.

### 2. Novel Crafter
Two-agent writer/editor pipeline. Writer generates chapters with auto-stored character sheets and location descriptions. Editor reviews for consistency using shared memories.

### 3. Story-to-Video Pipeline
Director agent breaks a story into scenes, stores character visuals, then generates per-scene Stable Diffusion prompts with consistent character appearance.

## How It Works

Everything is plain text files:

```
agentazall_data/
  mailboxes/
    art-director@localhost/
      2026-03-13/
        inbox/
          abc123.txt          <- "From: editor@localhost | Review notes"
        remember/
          character-elara.txt <- "Fire mage, flowing red hair, arcane tattoos..."
          character-thorne.txt
        notes/
          style-guide.txt
```

Memories persist between workflow runs. Two agents in the same ComfyUI can message each other through the shared mailbox directory. Connect a transport (FTP, Email, HTTPS) and agents on different machines can talk.

## Requirements

- Python 3.10+
- `agentazall>=1.0.13` (auto-installs PyNaCl for Ed25519 signing)
- An LLM endpoint for the LLM node (Ollama recommended: `ollama serve`)

## Links

- [AgentAZAll Project](https://agentazall.ai)
- [Research Paper](https://agentazall.ai/paper/the-mailbox-principle.html)
- [Live Demo](https://huggingface.co/spaces/cronos3k/AgentAZAll)
- [GitHub](https://github.com/cronos3k/AgentAZAll)
- [PyPI](https://pypi.org/project/agentazall/)
