"""Tests for proxy."""
from unittest.mock import patch

from gateway.proxy import proxy_generate


async def test_proxy_generate():
    with patch("gateway.proxy.client") as mock_client:
        mock_client.post.return_value.json.return_value = {"response": "hello"}
        result, latency, headers = await proxy_generate({"model": "test", "prompt": "hi"}, "req-1")
        assert result["response"] == "hello"
