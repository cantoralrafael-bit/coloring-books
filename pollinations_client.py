"""Shared Pollinations.ai client.

- With POLLINATIONS_API_KEY set (free account at https://enter.pollinations.ai),
  requests go to gen.pollinations.ai with the key: faster and no watermark.
- Without a key, requests go to the anonymous legacy endpoint, which allows
  roughly one request every 15 seconds; this client paces itself to match
  and backs off on HTTP 429.
"""

import os
import time
import logging
import urllib.parse
from typing import Optional

import requests

logger = logging.getLogger(__name__)

API_KEY = os.environ.get("POLLINATIONS_API_KEY", "").strip()
MODEL = os.environ.get("POLLINATIONS_MODEL", "flux")

# Minimum seconds between requests (anonymous tier is ~1 request / 15 s).
MIN_INTERVAL = float(os.environ.get("POLLINATIONS_MIN_INTERVAL", "3" if API_KEY else "16"))
MAX_ATTEMPTS = int(os.environ.get("POLLINATIONS_MAX_ATTEMPTS", "4"))

_last_request = 0.0


def _wait_for_slot() -> None:
    global _last_request
    elapsed = time.monotonic() - _last_request
    if elapsed < MIN_INTERVAL:
        time.sleep(MIN_INTERVAL - elapsed)
    _last_request = time.monotonic()


def _build_request(prompt: str, width: int, height: int):
    encoded = urllib.parse.quote(prompt)
    params = {"width": width, "height": height, "nologo": "true", "model": MODEL}
    if API_KEY:
        url = f"https://gen.pollinations.ai/image/{encoded}"
        headers = {"Authorization": f"Bearer {API_KEY}"}
    else:
        url = f"https://image.pollinations.ai/prompt/{encoded}"
        headers = {}
    return url, params, headers


def generate_image(prompt: str, width: int = 1024, height: int = 1024,
                   timeout: int = 180) -> Optional[bytes]:
    """Return image bytes, or None after MAX_ATTEMPTS failures."""
    url, params, headers = _build_request(prompt, width, height)
    tier = "keyed" if API_KEY else "anonymous"

    for attempt in range(1, MAX_ATTEMPTS + 1):
        _wait_for_slot()
        try:
            logger.info(f"  Requesting from Pollinations ({tier}), attempt {attempt}/{MAX_ATTEMPTS}...")
            resp = requests.get(url, params=params, headers=headers, timeout=timeout)
            ctype = resp.headers.get("content-type", "")
            if resp.status_code == 200 and ("image" in ctype or len(resp.content) > 10_000):
                logger.info(f"  Success! Got {len(resp.content)} bytes")
                return resp.content
            if resp.status_code == 429:
                wait = int(resp.headers.get("Retry-After", "0") or 0) or 20 * attempt
                logger.warning(f"  Rate limited (429); waiting {wait}s")
                time.sleep(wait)
                continue
            if resp.status_code in (401, 402, 403):
                logger.error(f"  Pollinations refused the request (HTTP {resp.status_code}). "
                             "Check POLLINATIONS_API_KEY / account balance.")
                return None
            logger.warning(f"  Pollinations error: HTTP {resp.status_code} ({ctype})")
        except requests.exceptions.RequestException as e:
            logger.warning(f"  Pollinations request failed: {e}")
        time.sleep(5 * attempt)

    return None
