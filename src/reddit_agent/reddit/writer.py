from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import praw.models

logger = logging.getLogger(__name__)


def reply_to_post(
    post: praw.models.Submission,
    body: str,
    dry_run: bool = True,
) -> praw.models.Comment | None:
    if dry_run:
        logger.info(
            "[DRY RUN] Would reply to post '%s' in r/%s:\n%s",
            post.title,
            post.subreddit.display_name,
            body,
        )
        return None

    comment = post.reply(body)
    logger.info(
        "Replied to post '%s' in r/%s",
        post.title,
        post.subreddit.display_name,
    )
    return comment


def reply_to_comment(
    comment: praw.models.Comment,
    body: str,
    dry_run: bool = True,
) -> praw.models.Comment | None:
    if dry_run:
        logger.info(
            "[DRY RUN] Would reply to comment by u/%s:\n%s",
            comment.author.name if comment.author else "[deleted]",
            body,
        )
        return None

    reply = comment.reply(body)
    logger.info("Replied to comment by u/%s", comment.author.name if comment.author else "[deleted]")
    return reply
