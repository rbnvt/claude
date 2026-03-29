from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import praw
    import praw.models

from reddit_agent.config import EngagementConfig

logger = logging.getLogger(__name__)


def fetch_new_posts(
    reddit: praw.Reddit,
    subreddit_name: str,
    config: EngagementConfig,
) -> list[praw.models.Submission]:
    subreddit = reddit.subreddit(subreddit_name)

    if config.post_sort == "new":
        posts = subreddit.new(limit=config.max_posts_per_poll)
    elif config.post_sort == "hot":
        posts = subreddit.hot(limit=config.max_posts_per_poll)
    else:
        posts = subreddit.new(limit=config.max_posts_per_poll)

    results = []
    for post in posts:
        if post.score >= config.min_post_score and post.is_self:
            results.append(post)

    return results


def fetch_inbox_mentions(reddit: praw.Reddit) -> list[praw.models.Comment]:
    mentions = []
    for item in reddit.inbox.mentions(limit=25):
        if not item.new:
            continue
        mentions.append(item)
    return mentions


def get_thread_context(comment: praw.models.Comment, max_depth: int = 3) -> list[str]:
    context = []
    current = comment
    for _ in range(max_depth):
        try:
            parent = current.parent()
        except Exception:
            break
        if hasattr(parent, "body"):
            context.append(parent.body)
        elif hasattr(parent, "selftext"):
            context.append(parent.selftext)
        current = parent
    context.reverse()
    return context
