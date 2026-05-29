"""Tool to list Postscript SMS marketing campaigns."""

from typing import Any

from mcp.server.fastmcp import Context

from postscript_mcp.client import PostscriptClient
from postscript_mcp.schemas import ListCampaignsInput


async def list_campaigns(
    ctx: Context,
    input_data: ListCampaignsInput,
) -> dict[str, Any]:
    """List recent SMS marketing campaigns and their deployment status.

    Args:
        ctx: MCP server context.
        input_data: Input schema with optional limit parameter.

    Returns:
        Campaign list data with id, name, status, and created_at for each campaign.
    """
    client = PostscriptClient()
    limit = input_data.limit if input_data.limit is not None else 25

    response = await client.get(
        endpoint="/campaigns",
        params={"limit": limit},
    )

    return response
