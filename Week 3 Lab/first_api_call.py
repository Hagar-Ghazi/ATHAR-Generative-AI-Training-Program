"""
Week 3 Assignment - Your First API Call

Sends a system prompt and a user prompt to an OpenAI-compatible chat-completions
endpoint, prints the model's answer, reports token usage, and estimates the
call cost from the provider's per-million-token rates.

Supported providers (configured via .env or --provider):
  - openai : OpenAI API (requires OPENAI_API_KEY in .env)
  - gemini : Google Gemini OpenAI-compatible endpoint (requires GEMINI_API_KEY in .env)
  - ollama : Local Ollama server at http://localhost:11434/v1/ (free, no real key needed)
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    OpenAI,
    RateLimitError,
)


# ---------------------------------------------------------------------------
# Provider, model, and pricing configuration (change one block to switch)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ProviderConfig:
    """Connection and authentication settings for an OpenAI-compatible provider."""

    name: str
    env_var: str
    model_env_var: str
    base_url: str | None
    default_model: str
    requires_key: bool


@dataclass(frozen=True)
class ModelPrice:
    """Token pricing in USD per 1 million tokens (verified 24 Oct 2026)."""

    input_per_1m: float
    output_per_1m: float
    note: str = ""


PROVIDERS: dict[str, ProviderConfig] = {
    "openai": ProviderConfig(
        name="openai",
        env_var="OPENAI_API_KEY",
        model_env_var="OPENAI_MODEL",
        base_url=None,  # uses the openai library's default endpoint
        default_model="gpt-6-luna",
        requires_key=True,
    ),
    "gemini": ProviderConfig(
        name="gemini",
        env_var="GEMINI_API_KEY",
        model_env_var="GEMINI_MODEL",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        default_model="gemini-3.1-flash-lite",
        requires_key=True,
    ),
    "ollama": ProviderConfig(
        name="ollama",
        env_var="OLLAMA_API_KEY",
        model_env_var="OLLAMA_MODEL",
        base_url="http://localhost:11434/v1/",
        default_model="llama3.2",
        requires_key=False,
    ),
}

# Prices per 1,000,000 tokens in USD.
MODEL_PRICING: dict[str, ModelPrice] = {
    "gpt-6-luna": ModelPrice(0.10, 0.50),
    "gpt-6.1-sol": ModelPrice(2.00, 10.00),
    "gpt-6-astra": ModelPrice(10.00, 50.00),
    "gemini-3.5-flash-lite": ModelPrice(0.30, 2.50, "free tier available; paid rate shown"),
    "gemini-3.8-flash": ModelPrice(0.75, 3.75, "free tier available; paid rate shown"),
    "gemini-3.1-flash-lite": ModelPrice(0.25, 1.50, "free tier available; paid rate shown"),
    "llama3.2": ModelPrice(0.0, 0.0, "local Ollama model"),
    "aya-expanse:latest": ModelPrice(0.0, 0.0, "local Ollama model"),
    "gemma4:latest": ModelPrice(0.0, 0.0, "local Ollama model"),
}

DEFAULT_PROVIDER = "openai"
DEFAULT_TEMPERATURE: float | None = None  # None = use the model's own default
DEFAULT_MAX_TOKENS: int | None = None

SYSTEM_PROMPT = (
    "You are a concise, precise machine learning tutor explaining core concepts "
    "clearly for computer science students."
)
USER_PROMPT = (
    "Explain in 3 short bullet points why fixed random seeds and pinned library "
    "versions matter for reproducibility in Generative AI experiments."
)

PLACEHOLDER_KEYS = {
    "",
    "paste-your-key-here",
    "your_key_here",
    "your_api_key_here",
}


@dataclass(frozen=True)
class CallResult:
    """Structured result of a single chat-completion call."""

    provider: str
    model: str
    answer: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: float | None
    price_note: str


# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def resolve_provider_and_key(
    provider_name: str,
    model_override: str | None = None,
) -> tuple[ProviderConfig, str, str]:
    """Return the provider config, resolved model name, and validated API key."""
    key = provider_name.strip().lower()
    if key not in PROVIDERS:
        valid = ", ".join(PROVIDERS)
        raise ValueError(f"Unknown provider '{provider_name}'. Choose one of: {valid}.")

    config = PROVIDERS[key]
    model = model_override or os.getenv(config.model_env_var) or config.default_model

    api_key = (os.getenv(config.env_var) or "").strip()
    if config.requires_key:
        if api_key in PLACEHOLDER_KEYS:
            raise ValueError(
                f"Missing API key: {config.env_var} is not set in .env "
                f"(or still contains the placeholder value). "
                f"Create .env next to this script and set {config.env_var}=<your-key>, "
                f"or switch LLM_PROVIDER=ollama for local execution."
            )
    elif not api_key:
        api_key = "ollama"

    return config, model, api_key


def create_client(config: ProviderConfig, api_key: str) -> OpenAI:
    """Instantiate an OpenAI client configured for the target provider."""
    if config.base_url:
        return OpenAI(api_key=api_key, base_url=config.base_url, timeout=120.0)
    return OpenAI(api_key=api_key, timeout=120.0)


def calculate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int,
    provider: str | None = None,
) -> tuple[float | None, str]:
    """Compute (input * input_price + output * output_price) / 1,000,000."""
    price = MODEL_PRICING.get(model)
    if price is None and provider == "ollama":
        return 0.0, "local Ollama model"  # any local model runs on your machine for free
    if price is None:
        return None, "model not in local pricing table"
    cost = (input_tokens * price.input_per_1m + output_tokens * price.output_per_1m) / 1_000_000
    return cost, price.note


def run_chat_completion(
    client: OpenAI,
    provider: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float | None = DEFAULT_TEMPERATURE,
    max_tokens: int | None = DEFAULT_MAX_TOKENS,
) -> CallResult:
    """Send one chat-completion request, validate usage fields, and compute cost."""
    request_kwargs: dict[str, object] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if temperature is not None:
        request_kwargs["temperature"] = temperature
    if max_tokens is not None:
        # OpenAI's newer models require max_completion_tokens; Gemini/Ollama accept max_tokens.
        limit_name = "max_completion_tokens" if provider == "openai" else "max_tokens"
        request_kwargs[limit_name] = max_tokens

    response = client.chat.completions.create(**request_kwargs)

    if not response.choices:
        raise RuntimeError(f"Model '{model}' returned no choices in the response.")

    answer = (response.choices[0].message.content or "").strip()
    if not answer:
        raise RuntimeError(
            f"Model '{model}' returned an empty answer. "
            "If this is a reasoning model, increase --max-tokens or omit the limit."
        )

    usage = response.usage
    if usage is None:
        raise RuntimeError(
            f"Provider '{provider}' / model '{model}' did not return a usage object. "
            "Token counts are required for cost estimation; try another model."
        )

    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens
    if input_tokens is None or output_tokens is None or total_tokens is None:
        raise RuntimeError(
            f"Model '{model}' returned incomplete token counts ({usage}). "
            "Try another model that reports prompt, completion, and total tokens."
        )

    cost, price_note = calculate_cost(model, input_tokens, output_tokens, provider)
    return CallResult(
        provider=provider,
        model=model,
        answer=answer,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        estimated_cost=cost,
        price_note=price_note,
    )


def format_api_error(exc: Exception, config: ProviderConfig, model: str) -> str:
    """Translate OpenAI SDK errors into clear, secret-free troubleshooting messages."""
    if isinstance(exc, AuthenticationError):
        return (
            f"Authentication error (401) for provider '{config.name}'. "
            f"Check that {config.env_var} in .env is valid and not expired."
        )
    if isinstance(exc, NotFoundError):
        return (
            f"Model '{model}' was not found on '{config.name}'. "
            "Verify the exact model name and endpoint."
        )
    if isinstance(exc, RateLimitError):
        return (
            f"Rate limit or quota error (429) on '{config.name}'. "
            "Check billing/quota, wait briefly, or switch to a free fallback provider."
        )
    if isinstance(exc, (APITimeoutError, APIConnectionError)):
        extra = " Ensure the Ollama service is running locally." if config.name == "ollama" else ""
        return (
            f"Connection or timeout error reaching '{config.name}'.{extra} "
            f"Details: {exc}"
        )
    if isinstance(exc, BadRequestError):
        return (
            f"The model rejected a request setting (400): {exc}. "
            "Read the message above and adjust the parameter."
        )
    if isinstance(exc, APIError):
        return f"API error from '{config.name}': {exc}"
    return str(exc)


# ---------------------------------------------------------------------------
# Formatted output
# ---------------------------------------------------------------------------

def print_result(result: CallResult) -> None:
    """Print the model's answer, token counts, and estimated cost."""
    print(result.answer)
    print()
    print(f"Provider:       {result.provider}")
    print(f"Model:          {result.model}")
    print(f"Input tokens:   {result.input_tokens}")
    print(f"Output tokens:  {result.output_tokens}")
    print(f"Total tokens:   {result.total_tokens}")

    if result.estimated_cost is None:
        print(f"Estimated cost: N/A ({result.price_note})")
    else:
        per_1000 = result.estimated_cost * 1_000
        note_suffix = f" [{result.price_note}]" if result.price_note else ""
        print(
            f"Estimated cost: ${result.estimated_cost:.6f}  "
            f"(about ${per_1000:.2f} per 1,000 calls){note_suffix}"
        )


def print_comparison(first: CallResult, second: CallResult) -> None:
    """Print a side-by-side comparison of two runs."""
    print()
    print("=" * 72)
    print("  MODEL / SETTING COMPARISON")
    print("=" * 72)
    header = f"  {'Model':<24}{'Input':>8}{'Output':>9}{'Total':>8}{'Cost ($)':>14}"
    print(header)
    print("  " + "-" * (len(header) - 2))
    for r in (first, second):
        cost_str = f"${r.estimated_cost:.6f}" if r.estimated_cost is not None else "N/A"
        print(
            f"  {r.model[:23]:<24}{r.input_tokens:>8}{r.output_tokens:>9}"
            f"{r.total_tokens:>8}{cost_str:>14}"
        )


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Make a chat-completion API call and report tokens + estimated cost."
    )
    parser.add_argument(
        "--provider",
        choices=sorted(PROVIDERS),
        default=None,
        help="Provider to call (defaults to LLM_PROVIDER in .env, or 'openai').",
    )
    parser.add_argument("--model", default=None, help="Override the model name.")
    parser.add_argument(
        "--compare-model",
        default=None,
        help="Optional second model on the same provider to run and compare.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=DEFAULT_TEMPERATURE,
        help="Sampling temperature (default: the model's own default).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=DEFAULT_MAX_TOKENS,
        help="Optional max_tokens limit for the completion.",
    )
    parser.add_argument("--system", default=SYSTEM_PROMPT, help="Custom system prompt.")
    parser.add_argument("--prompt", default=USER_PROMPT, help="Custom user prompt.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=env_path)

    args = parse_args(argv)
    provider_name = args.provider or os.getenv("LLM_PROVIDER") or DEFAULT_PROVIDER

    try:
        config, model, api_key = resolve_provider_and_key(provider_name, args.model)
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    client = create_client(config, api_key)

    try:
        primary = run_chat_completion(
            client=client,
            provider=config.name,
            model=model,
            system_prompt=args.system,
            user_prompt=args.prompt,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
        )
    except (APIError, RuntimeError) as exc:
        print(f"Error: {format_api_error(exc, config, model)}", file=sys.stderr)
        return 1

    print_result(primary)

    if args.compare_model:
        print("\n" + "-" * 72)
        print(f"Comparison run with model: {args.compare_model}")
        print("-" * 72 + "\n")
        try:
            secondary = run_chat_completion(
                client=client,
                provider=config.name,
                model=args.compare_model,
                system_prompt=args.system,
                user_prompt=args.prompt,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
            )
        except (APIError, RuntimeError) as exc:
            print(f"Comparison error: {format_api_error(exc, config, args.compare_model)}", file=sys.stderr)
            return 1

        print_result(secondary)
        print_comparison(primary, secondary)

    return 0


if __name__ == "__main__":
    sys.exit(main())
