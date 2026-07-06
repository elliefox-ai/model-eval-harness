"""Model configuration — add your API keys here or via environment variables."""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ModelConfig:
    name: str
    provider: str  # "openai", "anthropic", "openai_compatible"
    model_id: str
    api_key_env: str = ""
    base_url: Optional[str] = None
    temperature: float = 0.0
    max_tokens: int = 1024


# Registry of models to evaluate
# Add your own — these are examples
MODELS = [
    ModelConfig(
        name="gpt-4o",
        provider="openai",
        model_id="gpt-4o",
        api_key_env="OPENAI_API_KEY",
    ),
    ModelConfig(
        name="claude-sonnet",
        provider="anthropic",
        model_id="claude-sonnet-4-20250514",
        api_key_env="ANTHROPIC_API_KEY",
    ),
    # Local model via Ollama or other OpenAI-compatible endpoint
    # ModelConfig(
    #     name="llama-local",
    #     provider="openai_compatible",
    #     model_id="llama3",
    #     base_url="http://localhost:11434/v1",
    #     api_key_env="OLLAMA_API_KEY",
    # ),
]


def get_api_key(config: ModelConfig) -> str:
    if not config.api_key_env:
        return "dummy"
    key = os.environ.get(config.api_key_env, "")
    if not key:
        raise ValueError(f"Environment variable {config.api_key_env} not set for model {config.name}")
    return key
