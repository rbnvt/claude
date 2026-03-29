from __future__ import annotations

import random
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import anthropic

from reddit_agent.config import AppConfig
from reddit_agent.llm.client import generate_response
from reddit_agent.llm.prompts import (
    build_system_prompt,
    build_reply_prompt,
    build_mention_reply_prompt,
)

logger = logging.getLogger(__name__)


def generate_post_reply(
    client: anthropic.Anthropic,
    config: AppConfig,
    post_title: str,
    post_body: str,
    subreddit: str,
) -> str:
    include_promotion = random.random() < config.promotion.mention_frequency
    system_prompt = build_system_prompt(config, include_promotion=include_promotion)
    user_prompt = build_reply_prompt(post_title, post_body, subreddit)

    logger.debug(
        "Generating reply for '%s' (promotion=%s)", post_title, include_promotion
    )
    return generate_response(
        client=client,
        model=config.anthropic.model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )


def generate_mention_reply(
    client: anthropic.Anthropic,
    config: AppConfig,
    comment_body: str,
    thread_context: list[str],
    subreddit: str,
) -> str:
    include_promotion = random.random() < config.promotion.mention_frequency
    system_prompt = build_system_prompt(config, include_promotion=include_promotion)
    user_prompt = build_mention_reply_prompt(comment_body, thread_context, subreddit)

    return generate_response(
        client=client,
        model=config.anthropic.model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )
