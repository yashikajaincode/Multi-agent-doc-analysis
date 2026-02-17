# Multi-Agent Document Analysis System — Overview

This project is a multi-agent AI system built as part of an AI Engineering internship technical assignment. The system answers complex questions by combining a retrieval tool server with two cooperating AI agents.

The system has two main components: an MCP (Model Context Protocol) Tool Server and an A2A (Agent-to-Agent) orchestration layer. The MCP server is a FastAPI application that indexes local documents into a ChromaDB vector store and exposes a semantic search tool. The A2A layer consists of a Manager Agent that decides what to retrieve and a Specialist Agent that synthesizes the final answer.

The entire LLM backbone runs on Groq, which provides free API access to models like llama-3.3-70b-versatile. Groq's API is OpenAI-compatible, so the openai Python SDK is used with Groq's base URL instead of OpenAI's. This means no paid API key is required to run the system.

The project is designed for a Python 3.11 environment. Dependencies are listed in requirements.txt and managed via pip. Configuration is handled through a .env file using pydantic-settings, so no values are hardcoded anywhere in the source code.
