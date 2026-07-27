"""Thin wrapper around the Anthropic Claude API."""

import os

from anthropic import Anthropic

MODEL = "claude-sonnet-5"
MAX_TOKENS = 4096

_client: Anthropic | None = None


def get_client() -> Anthropic:
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Add it to backend/.env or the environment."
            )
        _client = Anthropic(api_key=api_key)
    return _client


def send_message(history: list[dict]) -> str:
    """Send full conversation history to Claude and return the assistant's reply text."""
    client = get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        messages=history,
    )

    if response.stop_reason == "refusal":
        return "I'm not able to help with that request."

    for block in response.content:
        if block.type == "text":
            return block.text
    return ""
