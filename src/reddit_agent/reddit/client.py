from __future__ import annotations

import praw

from reddit_agent.config import AppConfig


def create_reddit_client(config: AppConfig) -> praw.Reddit:
    return praw.Reddit(
        client_id=config.secrets.reddit_client_id,
        client_secret=config.secrets.reddit_client_secret,
        username=config.secrets.reddit_username,
        password=config.secrets.reddit_password,
        user_agent=config.reddit.user_agent,
    )
