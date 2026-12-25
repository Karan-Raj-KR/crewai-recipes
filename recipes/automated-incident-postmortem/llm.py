"""
llm.py — identical in every recipe. Edit one, then run `python tools/sync_llm.py`.

Central LLM configuration using OpenAI-compatible endpoints.
Supports primary provider (LLM_API_KEY, LLM_MODEL, LLM_BASE_URL) and optional
secondary/fallback provider (LLM_FALLBACK_API_KEY, LLM_FALLBACK_MODEL, LLM_FALLBACK_BASE_URL).
"""

import os
import warnings
from typing import Optional

from crewai import LLM

# Default to NVIDIA NIM if not provided
DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "qwen/qwen4-35b-a3b"
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 120.0


def get_timeout() -> float:
    """Return the per-request LLM timeout in seconds (env LLM_TIMEOUT, default 120).

    A missing, non-numeric or non-positive value falls back to the default.
    """
    try:
        timeout = float(os.getenv("LLM_TIMEOUT", DEFAULT_TIMEOUT))
    except ValueError:
        return DEFAULT_TIMEOUT
    return timeout if timeout > 0 else DEFAULT_TIMEOUT


def get_llm(provider: Optional[str] = None) -> LLM:
    """Return a CrewAI LLM configured via environment variables.

    Supports primary provider configuration:
        LLM_API_KEY (or NVIDIA_API_KEY), LLM_MODEL, LLM_BASE_URL

    And optional secondary/fallback provider configuration:
        LLM_FALLBACK_API_KEY, LLM_FALLBACK_MODEL, LLM_FALLBACK_BASE_URL

    Args:
        provider: Optional explicit provider selection ("primary" or "fallback").
            If None, checks the LLM_PROVIDER environment variable (default: "primary").

    Returns:
        An LLM instance configured for the selected provider with retries enabled
        and a per-request timeout (LLM_TIMEOUT seconds, default 120).

    Raises:
        EnvironmentError: If required API keys are missing.
    """
    if provider is None:
        provider = os.getenv("LLM_PROVIDER", "primary").lower()

    if provider in ("fallback", "secondary"):
        api_key = os.getenv("LLM_FALLBACK_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "LLM_FALLBACK_API_KEY is not set.\n"
                "  1. Add LLM_FALLBACK_API_KEY=sk-or-... to your .env file\n"
                "  2. Optionally set LLM_FALLBACK_MODEL and LLM_FALLBACK_BASE_URL\n"
            )
        model = os.getenv("LLM_FALLBACK_MODEL", DEFAULT_MODEL)
        base_url = os.getenv("LLM_FALLBACK_BASE_URL", DEFAULT_BASE_URL)
    else:
        api_key = os.getenv("LLM_API_KEY")
        if not api_key:
            api_key = os.getenv("NVIDIA_API_KEY")
            if api_key:
                warnings.warn(
                    "NVIDIA_API_KEY is deprecated. Please use LLM_API_KEY instead.",
                    UserWarning,
                    stacklevel=2,
                )

        # Auto-fallback to secondary provider if primary key is missing but fallback key exists
        if not api_key and os.getenv("LLM_FALLBACK_API_KEY"):
            api_key = os.getenv("LLM_FALLBACK_API_KEY")
            model = os.getenv("LLM_FALLBACK_MODEL", DEFAULT_MODEL)
            base_url = os.getenv("LLM_FALLBACK_BASE_URL", DEFAULT_BASE_URL)
        elif not api_key:
            raise EnvironmentError(
                "LLM_API_KEY is not set.\n"
                "  1. Copy .env.example → .env\n"
                "  2. Add your key: LLM_API_KEY=your-key-here\n"
            )
        else:
            model = os.getenv("LLM_MODEL", os.getenv("NIM_MODEL", DEFAULT_MODEL))
            base_url = os.getenv("LLM_BASE_URL", DEFAULT_BASE_URL)

    # Ensure model starts with provider prefix for LiteLLM routing
    if not (
        model.startswith("openai/")
        or model.startswith("hosted_vllm/")
        or model.startswith("ollama/")
    ):
        full_model = f"openai/{model}"
    else:
        full_model = model

    request_options = {}
    if (
        model in (DEFAULT_MODEL, f"openai/{DEFAULT_MODEL}")
        and base_url.rstrip("/") == DEFAULT_BASE_URL
    ):
        # NIM counts reasoning tokens against the same budget as the answer.
        request_options["extra_body"] = {
            "chat_template_kwargs": {"enable_thinking": False}
        }

    return LLM(
        model=full_model,
        base_url=base_url,
        api_key=api_key,
        temperature=0.2,
        max_tokens=2048,
        max_retries=MAX_RETRIES,
        timeout=get_timeout(),
        **request_options,
    )
