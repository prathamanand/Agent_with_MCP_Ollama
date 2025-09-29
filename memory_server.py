from __future__ import annotations

import json
from typing import List, Dict

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("memory-server", port=8000)

_memory: List[Dict[str, str]] = []


@mcp.tool()
def add_memory(query: str, response: str) -> str:
    """Store the latest query/response pair for later recall."""
    entry = {"query": query, "response": response}
    _memory.append(entry)
    return "Memory stored"


@mcp.tool()
def search_memory_nodes(query: str) -> str:
    """Retrieve stored entries whose query or response mention the given text."""
    query_lower = query.lower()
    matches = [
        entry
        for entry in _memory
        if query_lower in entry["query"].lower() or query_lower in entry["response"].lower()
    ]
    if not matches:
        return "No matching memory nodes found"
    return json.dumps(matches)


if __name__ == "__main__":
    mcp.run(transport="sse")
