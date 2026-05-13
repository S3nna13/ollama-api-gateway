"""Per-key rate limiting."""
import time
from collections import defaultdict


class RateLimiter:
    def __init__(self, per_minute: int, per_day: int):
        self.per_minute = per_minute
        self.per_day = per_day
        self._requests: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, key: str) -> tuple[bool, dict]:
        now = time.time()
        reqs = self._requests[key]
        # Clean old entries
        self._requests[key] = [r for r in reqs if now - r < 86400]
        minute_reqs = [r for r in self._requests[key] if now - r < 60]

        if len(minute_reqs) >= self.per_minute:
            return False, {"limit": "per_minute", "retry_after": int(60 - (now - minute_reqs[0]))}
        if len(self._requests[key]) >= self.per_day:
            return False, {"limit": "per_day", "retry_after": int(86400 - (now - self._requests[key][0]))}

        self._requests[key].append(now)
        remaining = self.per_minute - len(minute_reqs) - 1
        reset = int(now + 60)
        return True, {"remaining": remaining, "reset": reset}
