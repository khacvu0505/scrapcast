"""Polite HTTP GET used by every source: clear User-Agent, timeout, small retry.

Only network errors and 5xx are retried. 4xx means "the server refused" (rate limit,
forbidden, moved): retrying would just hammer the site, so it fails at once.
"""
from __future__ import annotations

import time

import requests

USER_AGENT = "scrapcast/0.1 (personal research)"
# Yahoo rejects unknown agents; it is a cross-check source only.
BROWSER_USER_AGENT = "Mozilla/5.0"
TIMEOUT_SECONDS = 20
RETRIES = 2


class NotFound(Exception):
    """HTTP 404. Only SHFE treats this as 'no trading that day'; elsewhere it is a failure."""


class ClientError(Exception):
    """HTTP 4xx other than 404 (e.g. 403, 429). Never retried."""


def get(url: str, *, browser_ua: bool = False, timeout: int = TIMEOUT_SECONDS,
        retries: int = RETRIES) -> requests.Response:
    headers = {"User-Agent": BROWSER_USER_AGENT if browser_ua else USER_AGENT}
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
        except requests.RequestException as exc:        # network problem: retry
            last_error = exc
        else:
            if resp.status_code == 404:
                raise NotFound(url)
            if 400 <= resp.status_code < 500:
                raise ClientError(f"HTTP {resp.status_code} for {url}")
            if resp.status_code < 400:
                return resp
            last_error = requests.HTTPError(f"HTTP {resp.status_code} for {url}")  # 5xx: retry
        if attempt < retries:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET failed after {retries + 1} tries: {url}: {last_error}")
