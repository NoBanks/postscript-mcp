"""Tool for adding a new SMS subscriber with proper TCPA/CTIA consent."""

from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from postscript_mcp.client import PostscriptAPIError, PostscriptClient
from postscript_mcp.schemas import AddSubscriberInput


def register_add_subscriber_tool(mcp: FastMCP) -> None:
    """Register the add_subscriber tool with the MCP server."""

    @mcp.tool(
        name="add_subscriber",
        description=(
            "Add a new phone number to the SMS list using a specific keyword ID. "
            "The keyword_id ties the subscription to an existing documented consent flow "
            "(required for TCPA/CTIA compliance). Returns the created subscriber."
        ),
        input_schema=AddSubscriberInput.model_json_schema(),
    )
    def add_subscriber(
        phone_number: str,
        keyword_id: str,
        properties: Optional[dict[str, Any]] = None,
    ) -> str:
        """
        Add a new SMS subscriber with proper consent.

        Args:
            phone_number: E.164 format phone number (e.g., +14155551234).
            keyword_id: ID from get_keyword_id, ties subscription to consent flow.
            properties: Optional custom subscriber properties (key-value pairs).

        Returns:
            JSON string with the created subscriber data.
        """
        client = PostscriptClient()

        request_body: dict[str, Any] = {
            "phone_number": phone_number,
            "keyword_id": keyword_id,
        }

        if properties is not None:
            request_body["properties"] = properties

        try:
            result = client.post(
                endpoint="/subscribers",
                data=request_body,
            )
            return client.format_response(result)
        except PostscriptAPIError as e:
            return client.format_error(e)
