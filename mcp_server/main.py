import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from core.config import get_settings
from core.logger import get_logger, setup_logging
from mcp_server.models import InvokeRequest, InvokeResponse, ToolsListResponse
from mcp_server.retriever import DocumentRetriever
from mcp_server.tools import TOOL_REGISTRY

setup_logging()
logger = get_logger(__name__)
settings = get_settings()

retriever = DocumentRetriever()

# FastAPI app for the MCP Tool Server.
# Exposes GET /mcp/v1/tools (tool catalog) and POST /mcp/v1/invoke (tool execution).
# Run with: uvicorn mcp_server.main:app --host 127.0.0.1 --port 8000 --reload
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting MCP server...")
    retriever.build_index()
    logger.info("MCP server ready.")
    yield
    logger.info("MCP server shutting down.")


app = FastAPI(title="MCP Tool Server", version="1.0.0", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({(time.monotonic()-start)*1000:.0f}ms)")
    return response


@app.get("/health")
async def health():
    count = retriever._collection.count() if retriever._collection else 0
    return {"status": "ok", "indexed_chunks": count, "tools": list(TOOL_REGISTRY.keys())}


@app.get("/mcp/v1/tools", response_model=ToolsListResponse)
async def list_tools():
    return ToolsListResponse(tools=list(TOOL_REGISTRY.values()))


@app.post("/mcp/v1/invoke", response_model=InvokeResponse)
async def invoke_tool(request: InvokeRequest):
    if request.tool not in TOOL_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Tool '{request.tool}' not found.")

    query = request.input.get("query", "").strip()
    if not query:
        raise HTTPException(status_code=422, detail="Missing 'query' in input.")

    top_k = request.input.get("top_k", settings.retrieval_top_k)
    if not isinstance(top_k, int) or not 1 <= top_k <= 20:
        top_k = settings.retrieval_top_k

    start = time.monotonic()
    chunks = retriever.retrieve(query=query, top_k=top_k)
    logger.info(f"document_retriever | query='{query}' | chunks={len(chunks)} | latency={( time.monotonic()-start)*1000:.0f}ms")

    return InvokeResponse(tool=request.tool, result=chunks, total_chunks_returned=len(chunks), query_used=query)


@app.exception_handler(Exception)
async def catch_all(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})
