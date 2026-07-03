"""
Thin wrapper around the Groq API.

Kept separate from app.py so the app logic doesn't know or care which
LLM provider is behind it -- swapping Groq for OpenAI/Anthropic later
only means editing this one file.
"""

from collections.abc import Iterator

from groq import Groq

from .config import settings

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.groq_api_key)
    return _client


def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    """Rough USD cost estimate for display in the UI (not for billing)."""
    input_cost = (input_tokens / 1_000_000) * settings.price_per_million_input_tokens
    output_cost = (output_tokens / 1_000_000) * settings.price_per_million_output_tokens
    return round(input_cost + output_cost, 6)


def stream_completion(messages: list[dict]) -> Iterator[str]:
    """Yield response text chunks as they arrive from the API."""
    client = get_client()
    stream = client.chat.completions.create(
        model=settings.model_name,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_output_tokens,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def run_completion(messages: list[dict]) -> tuple[str, int, int]:
    """
    Non-streaming call. Returns (text, input_tokens, output_tokens).
    Used when we need the token counts for the cost tracker in one shot.
    """
    client = get_client()
    response = client.chat.completions.create(
        model=settings.model_name,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_output_tokens,
        stream=False,
    )
    text = response.choices[0].message.content or ""
    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0
    return text, input_tokens, output_tokens
