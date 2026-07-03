"""
Central config for the AI Content Repurposing Tool.

All settings are loaded from environment variables so the same code
runs locally (.env file) and on a deployed platform (Streamlit Cloud
secrets, Render env vars, etc.) without any code changes.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # loads variables from a local .env file if present


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    model_name: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    max_output_tokens: int = int(os.getenv("MAX_OUTPUT_TOKENS", "800"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.7"))

    # Rough per-1M-token pricing (USD) used only for the in-app cost estimate.
    # These are approximate and meant for portfolio-demo purposes, not billing.
    price_per_million_input_tokens: float = 0.59
    price_per_million_output_tokens: float = 0.79


settings = Settings()


def validate_settings() -> str | None:
    """Return an error message if required config is missing, else None."""
    if not settings.groq_api_key:
        return (
            "GROQ_API_KEY is not set. Create a free key at "
            "https://console.groq.com/keys and add it to a .env file "
            "(see .env.example) or your deployment's environment variables."
        )
    return None
