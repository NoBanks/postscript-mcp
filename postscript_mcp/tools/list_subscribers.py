"""Tool: list_subscribers - Query the active SMS subscriber list."""

from typing import Any

from mcp.server.fastmcp import FastMCP

from postscript_mcp.schemas import ListSubscribersInput


def register_list_subscribers_tool(mcp: FastMCP) -> None:
    """Register the list_subscribers tool with the MCP server."""

    @mcp.tool(
        name="list_subscribers",
        description="Query the active SMS subscriber list to retrieve subscriber IDs and phone numbers. Useful for downstream targeting decisions.",
        input_schema=ListSubscribersInput.model_json_schema(),
    )
    def list_subscribers(
        limit: int = 50,
    ) -> str:
        """List SMS subscribers from Postscript.

        Args:
            limit: Maximum number of subscribers to return (1-200, default 50).

        Returns:
            JSON string containing subscriber data.
        """
        from postscript_mcp.client import PostscriptClient

        client = PostscriptClient()

        params: dict[str, Any] = {"limit": limit}

        response = client.get("/subscribers", params=params)

        return client.format_response(response)
