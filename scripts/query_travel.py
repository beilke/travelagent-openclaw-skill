#!/usr/bin/env python3
"""Ask Travel Agent a question about the user's travels. See SKILL.md for setup and use."""

from __future__ import annotations

import argparse

from app_client import AppError, base_url, call, one_line, read_args, run, sign_in

MAX_QUESTION = 2000  # characters, the limit of the app
ANSWER_WAIT = 130  # seconds; the app itself gives up after 120


def ask(query: str, conversation_id: str | None) -> dict:
    url = base_url("TRAVELAGENT_URL", "https://travelagent.beilke.com.br")
    token = sign_in("TRAVELAGENT_API_KEY", "TRAVELAGENT_AUTH_URL")
    payload = {"query": query}
    if conversation_id:
        payload["conversation_id"] = conversation_id
    try:
        return call(f"{url}/api/skill/query", payload, token, timeout=ANSWER_WAIT)
    except AppError as error:
        if error.status == 403:
            raise AppError("Your account has no access to Travel Agent.", 403) from None
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Travel Agent about your travels", allow_abbrev=False,
                                     epilog="--json alone reads these options as a JSON object from stdin.")
    parser.add_argument("--query", required=True, help=f"the question, up to {MAX_QUESTION} characters")
    parser.add_argument("--conversation-id", metavar="UUID", help="continue a conversation: the id of the last answer")
    args = read_args(parser)
    query = args.query.strip()
    if not 0 < len(query) <= MAX_QUESTION:
        parser.error(f"the question must have 1 to {MAX_QUESTION} characters")

    result = ask(query, args.conversation_id)
    answer = (result.get("answer") or "").strip()
    if not answer:
        raise AppError("Travel Agent returned an empty answer.")
    print(answer)
    if result.get("places"):
        print("\n📍 Places mentioned: " + ", ".join(one_line(place) for place in result["places"]))
    if result.get("conversation_id"):
        print(f"\n[conversation: {result['conversation_id']}]")


if __name__ == "__main__":
    run(main)
