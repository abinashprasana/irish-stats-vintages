"""One HTTP client for every source: paced, retried, identified and logged."""

import logging
import os
import time

import httpx

log = logging.getLogger("vintage.http")

RETRY_STATUS = {429, 500, 502, 503, 504}


class Client:
    """Sequential GET with at most one request per `min_gap` seconds to each host."""

    def __init__(
        self,
        min_gap: float = 1.0,
        attempts: int = 3,
        transport: httpx.BaseTransport | None = None,
    ):
        contact = os.environ.get("CONTACT")
        agent = "vintage-archive/0.1" + (f" (+{contact})" if contact else "")
        self.http = httpx.Client(
            headers={"User-Agent": agent}, timeout=180, follow_redirects=True, transport=transport
        )
        self.min_gap = min_gap
        self.attempts = attempts
        self.last: dict[str, float] = {}
        self.log: list[dict] = []

    def get(self, url: str, params: dict | None = None) -> httpx.Response:
        """Return the final response, whatever its status. Raise if the server is unreachable."""
        request = self.http.build_request("GET", url, params=params)
        host = request.url.host
        for attempt in range(1, self.attempts + 1):
            # The gap grows after each failure: 1, 5, 9 times min_gap.
            wait = self.min_gap * (4 * attempt - 3)
            time.sleep(max(0.0, self.last.get(host, float("-inf")) + wait - time.monotonic()))
            self.last[host] = time.monotonic()
            try:
                response = self.http.send(request)
            except httpx.TransportError as error:
                self._record(request.url, type(error).__name__, 0)
                if attempt == self.attempts:
                    raise
                continue
            self._record(request.url, response.status_code, len(response.content))
            if response.status_code not in RETRY_STATUS:
                break
        return response

    def _record(self, url: httpx.URL, status: int | str, size: int) -> None:
        seconds = round(time.monotonic() - self.last[url.host], 2)
        entry = {"url": str(url), "status": status, "bytes": size, "seconds": seconds}
        self.log.append(entry)
        log.info("request", extra={"data": entry})
