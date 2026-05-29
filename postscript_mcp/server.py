"""Postscript MCP Server - Main entry point."""

import os
import sys
import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import PostscriptClient, PostscriptAPIError
from .schemas import (
    ListSubscribersInput,
    GetKeywordIdInput,
    AddSubscriberInput,
    ListCampaignsInput,
    CheckSegmentSizeInput,
)

APP_NAME = "postscript-mcp"
SERVER_NAME = "postscript-mcp"

server = Server(SERVER_NAME)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Register all available tools."""
    return [
        Tool(
            name="list_subscribers",
            description="Query the active SMS subscriber list to retrieve subscriber IDs and phone numbers. Useful for downstream targeting decisions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 200,
                        "description": "Maximum number of subscribers to return"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="get_keyword_id",
            description="Look up all SMS opt-in keywords configured in the Postscript account. Returns each keyword's ID and reply message. Use the returned ID when calling add_subscriber so the new subscriber is tied to a documented consent flow.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="add_subscriber",
            description="Add a new phone number to the SMS list using a specific keyword ID. The keyword_id ties the subscription to an existing documented consent flow (required for TCPA/CTIA compliance). Returns the created subscriber.",
            inputSchema={
                "type": "object",
                "properties": {
                    "phone_number": {
                        "type": "string",
                        "description": "E.164 format, e.g. +14155551234"
                    },
                    "keyword_id": {
                        "type": "string",
                        "description": "ID from get_keyword_id, ties subscription to consent flow"
                    },
                    "properties": {
                        "type": "object",
                        "description": "Optional custom subscriber properties (key-value pairs)"
                    }
                },
                "required": ["phone_number", "keyword_id"]
            }
        ),
        Tool(
            name="list_campaigns",
            description="Retrieve recent SMS marketing campaigns and their deployment status. Useful for an AI agent to check what has already been sent before drafting a new one.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "default": 25,
                        "minimum": 1,
                        "maximum": 100,
                        "description": "Maximum number of campaigns to return"
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="check_segment_size",
            description="Look up audience segments to see how many subscribers each contains. Use BEFORE drafting an SMS blast so the agent can scope the campaign correctly.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    api_key = os.environ.get("POSTSCRIPT_API_KEY")
    if not api_key:
        error_msg = json.dumps({"error": "POSTSCRIPT_API_KEY environment variable is required"})
        return [TextContent(type="text", text=error_msg)]

    api_base = os.environ.get("POSTSCRIPT_API_BASE", "https://api.postscript.io/api/v2")
    client = PostscriptClient(api_key=api_key, api_base=api_base)

    try:
        if name == "list_subscribers":
            input_data = ListSubscribersInput(**arguments)
            result = await client.list_subscribers(limit=input_data.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_keyword_id":
            input_data = GetKeywordIdInput(**arguments)
            result = await client.get_keyword_id()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "add_subscriber":
            input_data = AddSubscriberInput(**arguments)
            result = await client.add_subscriber(
                phone_number=input_data.phone_number,
                keyword_id=input_data.keyword_id,
                properties=input_data.properties
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_campaigns":
            input_data = ListCampaignsInput(**arguments)
            result = await client.list_campaigns(limit=input_data.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "check_segment_size":
            input_data = CheckSegmentSizeInput(**arguments)
            result = await client.check_segment_size()
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            error_msg = json.dumps({"error": f"Unknown tool: {name}"})
            return [TextContent(type="text", text=error_msg)]

    except PostscriptAPIError as e:
        error_msg = json.dumps({"error": str(e)})
        return [TextContent(type="text", text=error_msg)]
    except Exception as e:
        error_msg = json.dumps({"error": f"Unexpected error: {str(e)}"})
        return [TextContent(type="text", text=error_msg)]


async def main():
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


def main_sync():
    """Synchronous entry point for console script."""
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main_sync()
