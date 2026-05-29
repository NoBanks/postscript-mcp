"""Tool to check audience segment sizes in Postscript."""

from typing import Any

from mcp.server.fastmcp import FastMCP

from postscript_mcp.client import PostscriptClient
from postscript_mcp.schemas import CheckSegmentSizeInput


def register_check_segment_size(mcp: FastMCP) -> None:
    """Register the check_segment_size tool with the MCP server."""

    @mcp.tool(
        name="check_segment_size",
        description="Look up audience segments to see how many subscribers each contains. "
        "Use BEFORE drafting an SMS blast so the agent can scope the campaign correctly.",
        input_schema=CheckSegmentSizeInput.model_json_schema(),
    )
    async def check_segment_size(
        input_data: CheckSegmentSizeInput,
    ) -> str:
        """Check audience segment sizes in Postscript.

        Args:
            input_data: Input schema for check_segment_size (empty).

        Returns:
            JSON string with segment data including subscriber counts.
        """
        client = PostscriptClient()

        try:
            response = await client.get("/segments")
            return client.format_response(response)
        except Exception as e:
            return client.format_error(str(e))
