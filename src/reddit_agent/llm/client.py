from __future__ import annotations

import anthropic

from reddit_agent.config import AppConfig


def create_anthropic_client(config: AppConfig) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=config.secrets.anthropic_api_key)


def generate_response(
    client: anthropic.Anthropic,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 1024,
) -> str:
    message = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text
