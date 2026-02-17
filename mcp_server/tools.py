from mcp_server.models import ToolSpec, ToolParameters, ToolParameterProperty

# Registry of all tools this MCP server exposes.
# Add new tools here and implement their handler in main.py.

TOOL_REGISTRY: dict[str, ToolSpec] = {
    "document_retriever": ToolSpec(
        name="document_retriever",
        description=(
            "Searches the knowledge base using semantic similarity. "
            "Returns relevant text chunks from documents about the system architecture, "
            "agents, MCP server, setup instructions, and project structure."
        ),
        parameters=ToolParameters(
            type="object",
            properties={
                "query": ToolParameterProperty(type="string", description="Natural language search query"),
                "top_k": ToolParameterProperty(type="integer", description="Number of chunks to return (default 5)"),
            },
            required=["query"],
        ),
    )
}
