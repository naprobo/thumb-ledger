"""
Precise rate-limiting helpers for authentication flows.

The MVP uses an in-process sliding window counter. Replace it with a Redis
backend before running multiple application replicas.
"""
from collections import defaultdict, deque
from dataclasses import dataclass, field
from time import monotonic
from typing import Callable, Deque, Dict


@dataclass
class RateLimitResult:
    allowed: bool
    retry_after: int = 0


@dataclass
class SlidingWindowRateLimiter:
    limit: int
    window_seconds: int
    clock: Callable[[], float] = monotonic
    _events: Dict[str, Deque[float]] = field(default_factory=lambda: defaultdict(deque))

    def _prune(self, key: str, now: float) -> Deque[float]:
        events = self._events[key]
        cutoff = now - self.window_seconds
        while events and events[0] <= cutoff:
            events.popleft()
        return events

    def check(self, key: str) -> RateLimitResult:
        now = self.clock()
        events = self._prune(key, now)
        if len(events) < self.limit:
            return RateLimitResult(allowed=True)

        retry_after = max(1, int(self.window_seconds - (now - events[0])))
        return RateLimitResult(allowed=False, retry_after=retry_after)

    def hit(self, key: str) -> RateLimitResult:
        result = self.check(key)
        if not result.allowed:
            return result

        self._events[key].append(self.clock())
        return RateLimitResult(allowed=True)

    def clear(self, key: str) -> None:
        self._events.pop(key, None)


login_failed_limiter = SlidingWindowRateLimiter(limit=10, window_seconds=15 * 60)
password_reset_limiter = SlidingWindowRateLimiter(limit=5, window_seconds=60 * 60)
register_limiter = SlidingWindowRateLimiter(limit=10, window_seconds=60 * 60)
