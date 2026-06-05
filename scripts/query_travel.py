#!/usr/bin/env python3
"""
Travel Agent OpenClaw Skill — query_travel.py
=============================================
Answers natural language questions about the user's travel history and
geotagged photos via the Travel Agent AI backend.

Usage:
    python query_travel.py --query "Have I been to Japan?"
    python query_travel.py --query "..." --conversation-id <uuid>

Environment variables:
    TRAVELAGENT_API_KEY    Your personal key from Travel Agent Settings (required)
    TRAVELAGENT_URL        Base URL of your Travel Agent instance (required)
                           e.g. https://travelagent.beilke.com.br
    TRAVELAGENT_AUTH_URL   Auth service override (default: https://auth.beilke.com.br)

No third-party dependencies required — uses Python stdlib urllib.
If the 'requests' package is installed it is used instead (faster, better errors).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

# ---------------------------------------------------------------------------
# Configuration from environment
# ---------------------------------------------------------------------------

AUTH_URL = os.getenv("TRAVELAGENT_AUTH_URL", "https://auth.beilke.com.br").rstrip("/")
SERVICE_URL = os.getenv("TRAVELAGENT_URL", "").rstrip("/")
API_KEY = os.getenv("TRAVELAGENT_API_KEY", "")

# ---------------------------------------------------------------------------
# HTTP helpers (stdlib urllib — no pip required)
# ---------------------------------------------------------------------------

try:
    import requests as _requests  # type: ignore
    _HAS_REQUESTS = True
except ImportError:
    _HAS_REQUESTS = False


def _post(url: str, payload: dict, token: str | None = None) -> dict[str, Any]:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(payload).encode("utf-8")

    if _HAS_REQUESTS:
        resp = _requests.post(url, data=body, headers=headers, timeout=60)
        _check_status(resp.status_code, resp.text, url)
        return resp.json()

    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace")
        _check_status(exc.code, body_text, url)
        raise  # unreachable after _check_status exits


def _check_status(status: int, body: str, url: str) -> None:
    if status in (200, 201):
        return
    if status == 401:
        print(
            "❌ Authentication failed — your API key is invalid or has been revoked.\n"
            "   Generate a new key in Travel Agent → Settings → OpenClaw.",
            file=sys.stderr,
        )
        sys.exit(1)
    if status == 402:
        print(
            "⚠️ You've reached your usage limit.\n"
            "   Visit your Travel Agent instance → Settings for details.",
            file=sys.stderr,
        )
        sys.exit(1)
    if status == 400:
        print(f"❌ Bad request to {url}: {body}", file=sys.stderr)
        sys.exit(1)
    if status >= 500:
        print(
            f"❌ Travel Agent service error (HTTP {status}). Please try again later.",
            file=sys.stderr,
        )
        sys.exit(1)
    print(f"❌ Unexpected HTTP {status} from {url}: {body}", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# Business logic
# ---------------------------------------------------------------------------

def query_travel(api_key: str, query: str, conversation_id: str | None) -> dict[str, Any]:
    """POST to /api/skill/query and return the response dict."""
    url = f"{SERVICE_URL}/api/skill/query"
    payload: dict[str, Any] = {"api_key": api_key, "query": query}
    if conversation_id:
        payload["conversation_id"] = conversation_id

    try:
        return _post(url, payload)
    except SystemExit:
        raise
    except Exception as exc:
        print(f"❌ Could not reach Travel Agent ({SERVICE_URL}): {exc}", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    if not API_KEY:
        print(
            "❌ TRAVELAGENT_API_KEY is not set.\n\n"
            "To set up the Travel Agent skill:\n"
            "  1. Open your Travel Agent instance → Settings → OpenClaw\n"
            "  2. Click 'Generate Key' and copy the key\n"
            "  3. Add TRAVELAGENT_API_KEY=<key> to your OpenClaw environment settings\n"
            "  4. Reload OpenClaw",
            file=sys.stderr,
        )
        sys.exit(1)

    if not SERVICE_URL:
        print(
            "❌ TRAVELAGENT_URL is not set.\n\n"
            "Add TRAVELAGENT_URL=https://your-travelagent-instance to your OpenClaw\n"
            "environment settings, then reload OpenClaw.",
            file=sys.stderr,
        )
        sys.exit(1)

    parser = argparse.ArgumentParser(
        description="Query your travel history via the Travel Agent AI"
    )
    parser.add_argument(
        "--query",
        required=True,
        help="Natural language question about your travel history",
    )
    parser.add_argument(
        "--conversation-id",
        default=None,
        metavar="UUID",
        help="Continue a prior conversation (pass the UUID printed by the previous call)",
    )
    args = parser.parse_args()

    result = query_travel(API_KEY, args.query, args.conversation_id)

    answer = result.get("answer", "").strip()
    conv_id = result.get("conversation_id", "")
    places = result.get("places", [])

    if not answer:
        print("❌ Travel Agent returned an empty answer.", file=sys.stderr)
        sys.exit(1)

    print(answer)
    if places:
        print()
        print("📍 Places mentioned: " + ", ".join(places))
    if conv_id:
        print()
        print(f"[conversation: {conv_id}]")


if __name__ == "__main__":
    main()
