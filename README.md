# Multi-Agent Document Analysis System

An AI system that answers questions about itself using a two-agent architecture. A Manager Agent decides what to search, retrieves relevant documents via an MCP Tool Server, and hands everything to a Specialist Agent that writes the final answer.

Built with FastAPI, ChromaDB, sentence-transformers, and Groq (free LLM API).

---

## How it works

1. You ask a question via the CLI
2. The Manager Agent calls a Groq LLM to decide what to search for
3. It sends HTTP requests to the MCP Tool Server to retrieve relevant document chunks
4. The Specialist Agent calls a Groq LLM with the question + retrieved context
5. You get a grounded answer with source citations

---

## Setup

**Requirements:** Python 3.11.2, a free Groq API key from https://console.groq.com

```bash
git clone https://github.com/yashikajaincode/Multi-agent-doc-analysis.git
cd multi-agent-doc-analysis

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt  # first run downloads ~80MB embedding model
```

Create `.env` and add your Groq key:

```
GROQ_API_KEY=gsk_your_key_here
```

---

## Running

You need two terminals open at the same time.

**Terminal 1 — start the MCP server:**
```bash
uvicorn mcp_server.main:app --host 127.0.0.1 --port 8000 --reload
```

Wait until you see "MCP server ready." before proceeding.

**Terminal 2 — run the agent:**
```bash
python main.py "How does the MCP server retrieve documents?"
python main.py "What agents are in this system and what does each one do?"
python main.py "How do I set up and run this project?"
python main.py   # interactive mode
```

---

## Example output

```
Q: How does the MCP server retrieve documents?

The MCP server indexes all .md files from the knowledge_base directory at startup.
It splits each file into 400-character overlapping chunks and stores them in ChromaDB
using all-MiniLM-L6-v2 embeddings. When a query arrives at POST /mcp/v1/invoke, it
embeds the query and runs a cosine similarity search, returning the top_k most relevant
chunks with their source filenames and scores.

Sources:
- 02_mcp_server.md: ChromaDB indexing and retrieval details
- 05_project_structure.md: design decisions around the tool server

Sources: 02_mcp_server.md, 05_project_structure.md
Time: 1823ms | tokens in: 890 out: 187
```

---

## Project structure

```
multi-agent-doc-analysis/
├── main.py                    # CLI entrypoint
├── requirements.txt
├── .env
├── knowledge_base/            # documents indexed by the MCP server
│   ├── 01_system_overview.md
│   ├── 02_mcp_server.md
│   ├── 03_agents.md
│   ├── 04_setup_and_config.md
│   └── 05_project_structure.md
├── mcp_server/
│   ├── main.py                # FastAPI app, /mcp/v1/tools and /mcp/v1/invoke
│   ├── models.py              # Pydantic schemas
│   ├── retriever.py           # ChromaDB indexing and search
│   └── tools.py               # tool registry
├── agents/
│   ├── manager.py             # decides retrieval strategy, calls MCP server
│   └── specialist.py          # synthesizes final answer from context
└── core/
    ├── config.py              # settings loaded from .env
    ├── logger.py              # logging setup
    └── llm_client.py          # Groq/OpenAI/Anthropic unified client
```

---

## MCP implementation

`GET /mcp/v1/tools` — returns the tool catalog (name, description, parameter schema).

`POST /mcp/v1/invoke` — runs a tool. Request: `{"tool": "document_retriever", "input": {"query": "...", "top_k": 5}}`. Response includes the retrieved chunks with source filenames and similarity scores.

---

## Configuration

All config is in `.env`. Key options:

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `groq` | `groq`
| `GROQ_API_KEY` | — | Required. Free at console.groq.com |
| `LLM_MODEL` | `llama-3.3-70b-versatile` | Groq model to use |
| `RETRIEVAL_TOP_K` | `5` | Chunks to retrieve per query |
| `LOG_LEVEL` | `INFO` | `INFO` or `DEBUG` |

---

## Common errors

- `GROQ_API_KEY not set` — add your key to `.env`
- `Cannot connect to MCP server` — start the server in terminal 1 first
- ChromaDB error on startup — delete the `chroma_db` directory and restart the server
