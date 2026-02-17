# Setup, Configuration, and Running the System

The project requires Python 3.11 or higher. To set up, clone the repository, create a virtual environment with python -m venv .venv, activate it, and run pip install -r requirements.txt. The first install will download the all-MiniLM-L6-v2 embedding model (~80MB), which is cached locally after that.

Configuration is done through a .env file. Copy .env.example to .env and fill in your values. The only required value is GROQ_API_KEY. Get a free key from https://console.groq.com — no credit card needed. All other settings have sensible defaults.

Key configuration options in .env:
- LLM_PROVIDER: groq, openai, or anthropic. Default is groq.
- GROQ_API_KEY: your Groq API key starting with gsk_
- LLM_MODEL: the model to use. Default is llama-3.3-70b-versatile for best quality, or llama-3.1-8b-instant for faster responses.
- MCP_SERVER_URL: URL of the MCP server. Default is http://127.0.0.1:8000
- RETRIEVAL_TOP_K: number of chunks to retrieve per query. Default is 5.
- LOG_LEVEL: INFO or DEBUG. Default is INFO.

Running the system requires two terminals. In terminal 1, start the MCP server with: uvicorn mcp_server.main:app --host 127.0.0.1 --port 8000 --reload. Wait for the message saying the index is built. In terminal 2, run the agent with: python main.py "your question here". For interactive mode, run python main.py without any arguments.

Common errors: if you see "GROQ_API_KEY is not set", your .env file is missing the key. If you see "Cannot connect to MCP Server", the server in terminal 1 is not running yet. If ChromaDB raises an error on startup, delete the chroma_db directory and restart the server to rebuild the index from scratch.
