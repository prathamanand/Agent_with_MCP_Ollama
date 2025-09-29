from __future__ import annotations

import json
from dotenv import load_dotenv
from linkup import LinkupClient
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP('linkup-server', port=8080)
client = LinkupClient()


def _serialize_sources(sources):
    serialized = []
    for source in sources or []:
        try:
            serialized.append(source.model_dump(mode="json"))
        except AttributeError:
            serialized.append(
                {
                    "name": getattr(source, "name", ""),
                    "url": getattr(source, "url", ""),
                    "snippet": getattr(source, "snippet", ""),
                }
            )
    return serialized


@mcp.tool()
def web_search(query: str = "") -> str:
    """Search the web for the given query and return structured JSON."""
    search_response = client.search(
        query=query,
        depth="standard",  # "standard" or "deep"
        output_type="sourcedAnswer",  # "searchResults" or "sourcedAnswer" or "structured"
        structured_output_schema=None,  # must be filled if output_type is "structured"
    )

    if hasattr(search_response, "model_dump"):
        payload = search_response.model_dump(mode="json")
        payload["sources"] = _serialize_sources(getattr(search_response, "sources", []))
        payload["query"] = query
        return json.dumps(payload, ensure_ascii=False)

    return json.dumps({"query": query, "answer": str(search_response), "sources": []}, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="sse")
