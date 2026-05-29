"""Tests for Postscript MCP tools."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from mcp.types import TextContent

from postscript_mcp.client import PostscriptClient, PostscriptAPIError
from postscript_mcp.tools.list_subscribers import list_subscribers
from postscript_mcp.tools.get_keyword_id import get_keyword_id
from postscript_mcp.tools.add_subscriber import add_subscriber
from postscript_mcp.tools.list_campaigns import list_campaigns
from postscript_mcp.tools.check_segment_size import check_segment_size


@pytest.fixture
def mock_env(monkeypatch):
    """Set up mock environment variables."""
    monkeypatch.setenv("POSTSCRIPT_API_KEY", "test-api-key-12345")
    monkeypatch.setenv("POSTSCRIPT_API_BASE", "https://api.postscript.io/api/v2")


@pytest.fixture
def client(mock_env):
    """Create a PostscriptClient instance."""
    return PostscriptClient()


class TestListSubscribers:
    """Tests for list_subscribers tool."""

    @pytest.mark.asyncio
    async def test_list_subscribers_success(self, client):
        """Test successful subscriber listing."""
        mock_response = {
            "data": [
                {
                    "id": "sub_123",
                    "phone_number": "+14155551234",
                    "status": "subscribed",
                    "created_at": "2026-01-15T10:30:00Z"
                },
                {
                    "id": "sub_456",
                    "phone_number": "+14155555678",
                    "status": "subscribed",
                    "created_at": "2026-01-16T14:20:00Z"
                }
            ]
        }

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await list_subscribers(client, limit=50)

            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert "sub_123" in result[0].text
            assert "+14155551234" in result[0].text
            mock_get.assert_called_once_with("/subscribers", params={"limit": 50})

    @pytest.mark.asyncio
    async def test_list_subscribers_default_limit(self, client):
        """Test that default limit is applied."""
        mock_response = {"data": []}

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            await list_subscribers(client)

            mock_get.assert_called_once_with("/subscribers", params={"limit": 50})

    @pytest.mark.asyncio
    async def test_list_subscribers_rate_limited(self, client):
        """Test rate limit handling."""
        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = PostscriptAPIError(
                status_code=429,
                message="Rate limit exceeded"
            )

            result = await list_subscribers(client, limit=50)

            assert len(result) == 1
            assert "rate limited" in result[0].text.lower()


class TestGetKeywordId:
    """Tests for get_keyword_id tool."""

    @pytest.mark.asyncio
    async def test_get_keyword_id_success(self, client):
        """Test successful keyword lookup."""
        mock_response = {
            "data": [
                {
                    "id": "kw_abc123",
                    "word": "SALE",
                    "reply_message": "Thanks for subscribing!",
                    "is_active": True
                },
                {
                    "id": "kw_def456",
                    "word": "WELCOME",
                    "reply_message": "Welcome to our list!",
                    "is_active": True
                }
            ]
        }

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await get_keyword_id(client)

            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert "kw_abc123" in result[0].text
            assert "SALE" in result[0].text
            assert "WELCOME" in result[0].text
            mock_get.assert_called_once_with("/keywords")

    @pytest.mark.asyncio
    async def test_get_keyword_id_empty(self, client):
        """Test empty keyword list."""
        mock_response = {"data": []}

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await get_keyword_id(client)

            assert len(result) == 1
            assert "no keywords" in result[0].text.lower()


class TestAddSubscriber:
    """Tests for add_subscriber tool."""

    @pytest.mark.asyncio
    async def test_add_subscriber_success(self, client):
        """Test successful subscriber addition."""
        mock_response = {
            "data": {
                "id": "sub_new789",
                "phone_number": "+14155559999",
                "status": "subscribed",
                "created_at": "2026-05-28T12:00:00Z"
            }
        }

        with patch.object(client, "post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            result = await add_subscriber(
                client,
                phone_number="+14155559999",
                keyword_id="kw_abc123"
            )

            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert "sub_new789" in result[0].text
            assert "+14155559999" in result[0].text
            mock_post.assert_called_once_with(
                "/subscribers",
                json_data={
                    "phone_number": "+14155559999",
                    "keyword_id": "kw_abc123",
                    "properties": {}
                }
            )

    @pytest.mark.asyncio
    async def test_add_subscriber_with_properties(self, client):
        """Test subscriber addition with custom properties."""
        mock_response = {
            "data": {
                "id": "sub_prop123",
                "phone_number": "+14155551111",
                "status": "subscribed",
                "created_at": "2026-05-28T12:00:00Z"
            }
        }

        properties = {"email": "test@example.com", "source": "web"}

        with patch.object(client, "post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            result = await add_subscriber(
                client,
                phone_number="+14155551111",
                keyword_id="kw_abc123",
                properties=properties
            )

            assert len(result) == 1
            mock_post.assert_called_once_with(
                "/subscribers",
                json_data={
                    "phone_number": "+14155551111",
                    "keyword_id": "kw_abc123",
                    "properties": properties
                }
            )

    @pytest.mark.asyncio
    async def test_add_subscriber_api_error(self, client):
        """Test subscriber addition with API error."""
        with patch.object(client, "post", new_callable=AsyncMock) as mock_post:
            mock_post.side_effect = PostscriptAPIError(
                status_code=400,
                message="Invalid phone number format"
            )

            result = await add_subscriber(
                client,
                phone_number="invalid",
                keyword_id="kw_abc123"
            )

            assert len(result) == 1
            assert "error" in result[0].text.lower()


class TestListCampaigns:
    """Tests for list_campaigns tool."""

    @pytest.mark.asyncio
    async def test_list_campaigns_success(self, client):
        """Test successful campaign listing."""
        mock_response = {
            "data": {
                "campaigns": [
                    {
                        "id": "camp_001",
                        "name": "Summer Sale Announcement",
                        "status": "sent",
                        "created_at": "2026-05-01T09:00:00Z"
                    },
                    {
                        "id": "camp_002",
                        "name": "Flash Sale Alert",
                        "status": "scheduled",
                        "created_at": "2026-05-15T14:30:00Z"
                    }
                ]
            }
        }

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await list_campaigns(client, limit=25)

            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert "camp_001" in result[0].text
            assert "Summer Sale Announcement" in result[0].text
            assert "camp_002" in result[0].text
            mock_get.assert_called_once_with("/campaigns", params={"limit": 25})

    @pytest.mark.asyncio
    async def test_list_campaigns_default_limit(self, client):
        """Test default limit for campaigns."""
        mock_response = {"data": {"campaigns": []}}

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            await list_campaigns(client)

            mock_get.assert_called_once_with("/campaigns", params={"limit": 25})


class TestCheckSegmentSize:
    """Tests for check_segment_size tool."""

    @pytest.mark.asyncio
    async def test_check_segment_size_success(self, client):
        """Test successful segment size check."""
        mock_response = {
            "data": {
                "segments": [
                    {
                        "id": "seg_all",
                        "name": "All Subscribers",
                        "subscriber_count": 15000
                    },
                    {
                        "id": "seg_active",
                        "name": "Active Shoppers",
                        "subscriber_count": 8500
                    },
                    {
                        "id": "seg_vip",
                        "name": "VIP Customers",
                        "subscriber_count": 1200
                    }
                ]
            }
        }

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await check_segment_size(client)

            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert "seg_all" in result[0].text
            assert "All Subscribers" in result[0].text
            assert "15000" in result[0].text
            assert "VIP Customers" in result[0].text
            assert "1200" in result[0].text
            mock_get.assert_called_once_with("/segments")

    @pytest.mark.asyncio
    async def test_check_segment_size_empty(self, client):
        """Test empty segments."""
        mock_response = {"data": {"segments": []}}

        with patch.object(client, "get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            result = await check_segment_size(client)

            assert len(result) == 1
            assert "no segments" in result[0].text.lower()


class TestPostscriptClient:
    """Tests for PostscriptClient."""

    def test_client_initialization(self, mock_env):
        """Test client initializes with correct defaults."""
        client = PostscriptClient()

        assert client.api_key == "test-api-key-12345"
        assert client.base_url == "https://api.postscript.io/api/v2"

    def test_client_custom_base_url(self, monkeypatch):
        """Test client with custom base URL."""
        monkeypatch.setenv("POSTSCRIPT_API_KEY", "test-key")
        monkeypatch.setenv("POSTSCRIPT_API_BASE", "https://staging.postscript.io/api/v2")

        client = PostscriptClient()

        assert client.base_url == "https://staging.postscript.io/api/v2"

    def test_client_missing_api_key(self, monkeypatch):
        """Test client raises error without API key."""
        monkeypatch.delenv("POSTSCRIPT_API_KEY", raising=False)

        with pytest.raises(ValueError, match="POSTSCRIPT_API_KEY"):
            PostscriptClient()

    @pytest.mark.asyncio
    async def test_client_get_headers(self, client):
        """Test that get request includes correct headers."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": []}

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            await client.get("/test")

            mock_get.assert_called_once()
            call_kwargs = mock_get.call_args.kwargs
            assert "Authorization" in call_kwargs["headers"]
            assert call_kwargs["headers"]["Authorization"] == "Bearer test-api-key-12345"
            assert call_kwargs["headers"]["Content-Type"] == "application/json"

    @pytest.mark.asyncio
    async def test_client_post_headers(self, client):
        """Test that post request includes correct headers."""
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"data": {}}

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            await client.post("/test", json_data={"key": "value"})

            mock_post.assert_called_once()
            call_kwargs = mock_post.call_args.kwargs
            assert "Authorization" in call_kwargs["headers"]
            assert call_kwargs["headers"]["Authorization"] == "Bearer test-api-key-12345"

    @pytest.mark.asyncio
    async def test_client_rate_limit_handling(self, client):
        """Test rate limit error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_response.text = "Rate limit exceeded"

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with pytest.raises(PostscriptAPIError) as exc_info:
                await client.get("/test")

            assert exc_info.value.status_code == 429
            assert "rate limit" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_client_generic_error(self, client):
        """Test generic API error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal server error"

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with pytest.raises(PostscriptAPIError) as exc_info:
                await client.get("/test")

            assert exc_info.value.status_code == 500
