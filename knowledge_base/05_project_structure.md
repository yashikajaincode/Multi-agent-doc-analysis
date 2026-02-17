# Project Structure and Design Decisions

The repository is organized into four main directories. The mcp_server directory contains the FastAPI application: main.py is the entry point with the lifespan handler and route definitions, models.py holds Pydantic schemas for request and response validation, retriever.py manages ChromaDB indexing and search, and tools.py defines the tool registry. The agents directory has manager.py and specialist.py. The core directory has shared utilities: config.py for settings, logger.py for logging setup, and llm_client.py for the unified LLM interface. The knowledge_base directory holds the .md files that get indexed.

The main design decisions were: using FastAPI for the MCP server because it handles validation automatically and generates API docs at /docs; using ChromaDB because it runs in-process with no separate server; using sentence-transformers for embeddings because they run locally for free; using the openai SDK for Groq because Groq's API is fully compatible and no extra dependency is needed.

The MCP server and agents are kept separate intentionally. The Manager Agent communicates with the MCP server over HTTP rather than calling the retriever directly. This means they can be deployed independently and the interface between them is a stable HTTP contract.

requirements.txt includes: fastapi, uvicorn, httpx, chromadb, sentence-transformers, pydantic-settings, python-dotenv, openai, and pydantic. The openai package covers both OpenAI and Groq. Anthropic is optional and commented out.

The .gitignore excludes .env (contains secrets), chroma_db (auto-generated index), and standard Python cache files. The .env.example is committed and serves as documentation for what needs to be configured.
