from pydantic import BaseModel, Field
from typing import Any

# Pydantic models for MCP request/response validation.
# FastAPI uses these to auto-validate incoming JSON and serialize responses.
class ToolParameterProperty(BaseModel):
    type: str
    description: str


class ToolParameters(BaseModel):
    type: str = "object"
    properties: dict[str, ToolParameterProperty]
    required: list[str] = []


class ToolSpec(BaseModel):
    name: str
    description: str
    parameters: ToolParameters


class ToolsListResponse(BaseModel):
    tools: list[ToolSpec]


class InvokeRequest(BaseModel):
    tool: str
    input: dict[str, Any]


class RetrievedChunk(BaseModel):
    content: str
    source_file: str
    score: float
    chunk_index: int


class InvokeResponse(BaseModel):
    tool: str
    result: list[RetrievedChunk]
    total_chunks_returned: int
    query_used: str
