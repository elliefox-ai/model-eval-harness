"""Model adapters — send prompts to different providers."""

from .config import ModelConfig, get_api_key


def query_model(config: ModelConfig, prompt: str, system: str = "") -> str:
    """Send a prompt to a model and return the response text."""
    if config.provider == "openai":
        return _query_openai(config, prompt, system)
    elif config.provider == "anthropic":
        return _query_anthropic(config, prompt, system)
    elif config.provider == "openai_compatible":
        return _query_openai(config, prompt, system)  # same client, different base_url
    else:
        raise ValueError(f"Unknown provider: {config.provider}")


def _query_openai(config: ModelConfig, prompt: str, system: str) -> str:
    from openai import OpenAI

    client = OpenAI(
        api_key=get_api_key(config),
        base_url=config.base_url,
    )
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=config.model_id,
        messages=messages,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )
    return response.choices[0].message.content or ""


def _query_anthropic(config: ModelConfig, prompt: str, system: str) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=get_api_key(config))
    response = client.messages.create(
        model=config.model_id,
        max_tokens=config.max_tokens,
        temperature=config.temperature,
        system=system or anthropic.NOT_GIVEN,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text if response.content else ""
