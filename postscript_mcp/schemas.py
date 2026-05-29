"""Pydantic v2 schemas for Postscript MCP server."""

from typing import Any, Optional

from pydantic import BaseModel, Field


class ListSubscribersInput(BaseModel):
    """Input schema for list_subscribers tool."""

    limit: int = Field(
        default=50,
        ge=1,
        le=200,
        description="Maximum number of subscribers to return",
    )


class GetKeywordIdInput(BaseModel):
    """Input schema for get_keyword_id tool."""

    pass


class AddSubscriberInput(BaseModel):
    """Input schema for add_subscriber tool."""

    phone_number: str = Field(
        description="Phone number in E.164 format, e.g. +14155551234",
    )
    keyword_id: str = Field(
        description="ID from get_keyword_id, ties subscription to consent flow",
    )
    properties: Optional[dict[str, Any]] = Field(
        default=None,
        description="Optional custom subscriber properties (key-value pairs)",
    )


class ListCampaignsInput(BaseModel):
    """Input schema for list_campaigns tool."""

    limit: int = Field(
        default=25,
        ge=1,
        le=100,
        description="Maximum number of campaigns to return",
    )


class CheckSegmentSizeInput(BaseModel):
    """Input schema for check_segment_size tool."""

    pass
