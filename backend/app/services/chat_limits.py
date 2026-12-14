from collections import defaultdict, deque
from math import ceil
from threading import Lock
from time import monotonic


class ChatRateLimiter:
    window_seconds = 60
    overall_limit = 240

    def __init__(self, per_client_limit: int):
        self.per_client_limit = per_client_limit
        self._requests = deque()
        self._clients = defaultdict(deque)
        self._lock = Lock()

    def retry_after(self, client: str) -> int | None:
        with self._lock:
            now = monotonic()
            while self._requests and now - self._requests[0][0] >= self.window_seconds:
                _, expired_client = self._requests.popleft()
                self._clients[expired_client].popleft()
                if not self._clients[expired_client]:
                    del self._clients[expired_client]

            if len(self._requests) >= self.overall_limit:
                return max(1, ceil(self._requests[0][0] + self.window_seconds - now))
            requests = self._clients[client]
            if len(requests) >= self.per_client_limit:
                return max(1, ceil(requests[0] + self.window_seconds - now))

            self._requests.append((now, client))
            requests.append(now)
            return None
