"""Tests for rate limiter."""
from gateway.rate_limiter import RateLimiter


def test_rate_limiter_allows():
    rl = RateLimiter(per_minute=2, per_day=10)
    allowed, _ = rl.is_allowed("key1")
    assert allowed is True


def test_rate_limiter_blocks():
    rl = RateLimiter(per_minute=1, per_day=10)
    rl.is_allowed("key1")
    allowed, _ = rl.is_allowed("key1")
    assert allowed is False
