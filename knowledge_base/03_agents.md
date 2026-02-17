# Manager and Specialist Agents

The Manager Agent is the orchestrator. It receives the user's question and makes a single LLM call to decide whether the knowledge base needs to be searched. The LLM responds with a JSON object containing needs_retrieval, a list of queries, and a short reasoning string. If retrieval is needed, the Manager calls the MCP server once per query via HTTP POST to /mcp/v1/invoke. Results from multiple queries are merged and deduplicated by (source_file, chunk_index), keeping the highest-scored copy of any duplicate chunk. The Manager never generates the final answer — its only job is routing and retrieval.

The Specialist Agent is the synthesizer. It receives the user question and the retrieved chunks assembled by the Manager. It makes a single LLM call with a system prompt instructing it to answer only from the provided context and to cite its sources. The Specialist has a distinct role from the Manager — it is the only agent allowed to produce the final answer.

Both agents use the same LLMClient class, which supports Groq, OpenAI, and Anthropic through a unified interface. The provider is chosen from the LLM_PROVIDER environment variable. For Groq, the openai SDK is pointed at https://api.groq.com/openai/v1. The default model is llama-3.3-70b-versatile.

The agents communicate through a Python dictionary called the context packet. It contains the original question, the retrieved chunks with metadata, the queries used, and the manager's reasoning. This is passed directly as a function argument since both agents run in the same process. In a production system this would be serialized over a message queue.

The full pipeline typically completes in 1.5 to 3 seconds, with most of that time spent on the two LLM calls.
