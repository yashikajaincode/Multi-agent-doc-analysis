# MCP Tool Server

The MCP server is built with FastAPI and runs on port 8000 by default. It exposes two endpoints that follow the Model Context Protocol specification. GET /mcp/v1/tools returns a JSON catalog of all available tools with their parameter schemas. POST /mcp/v1/invoke accepts a tool name and input payload and executes the tool.

The only tool currently registered is document_retriever. It accepts a query string and an optional top_k integer, and returns a list of relevant text chunks from the knowledge base along with their source filenames and similarity scores.

Document indexing happens at server startup. The retriever reads all .md files from the knowledge_base directory, splits them into overlapping character chunks (400 characters with 80 character overlap), and loads them into a ChromaDB persistent collection. Embeddings are generated locally using the all-MiniLM-L6-v2 sentence transformer model, which is about 80MB and downloads automatically on first run.

ChromaDB stores its index in the chroma_db directory. If the index already has the correct number of chunks, it skips re-indexing on restart. The similarity search uses cosine distance and returns the top_k most relevant chunks. Each result includes the source filename, chunk index, and a similarity score between 0 and 1.

The server also exposes a GET /health endpoint that returns the number of indexed chunks and available tools. This is useful for confirming the server is ready before running the agent.

To start the MCP server: uvicorn mcp_server.main:app --host 127.0.0.1 --port 8000 --reload
