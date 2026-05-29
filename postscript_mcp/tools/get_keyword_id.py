"""Tool: get_keyword_id - Look up SMS opt-in keyword IDs from Postscript."""

from typing import Any
from mcp.types import Tool, TextContent

from postscript_mcp.schemas import GetKeywordIdInput
from postscript_mcp.client import PostscriptClient, PostscriptAPIError


def get_keyword_id_spec() -> Tool:
    """Return the MCP tool specification for get_keyword_id."""
    return Tool(
        name="get_keyword_id",
        description="Look up all SMS opt-in keywords configured in the Postscript account. "
                    "Returns each keyword's ID and reply message. Use the returned ID when "
                    "calling add_subscriber so the new subscriber is tied to a documented "
                    "consent flow.",
        inputSchema=GetKeywordIdInput.model_json_schema(),
    )


async def get_keyword_id_handler(
    client: PostscriptClient,
    arguments: dict[str, Any] | None,
) -> TextContent:
    """Handle the get_keyword_id tool call."""
    input_data = GetKeywordIdInput(**(arguments or {}))

    try:
        response = await client.get("/keywords")
        return TextContent(
            type="text",
            text=response,
        )
    except PostscriptAPIError as e:
        error_msg = "Error fetching keywords: " + str(e)
        return TextContent(type="text", text=error_msg)
    except Exception as e:
        error_msg = "Unexpected error fetching keywords: " + str(e)
        return TextContent(type="text", text=error_msg)
