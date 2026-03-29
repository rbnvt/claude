from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import anthropic
    import praw

from reddit_agent.config import AppConfig
from reddit_agent.llm.content import generate_post_reply, generate_mention_reply
from reddit_agent.reddit.reader import fetch_new_posts, fetch_inbox_mentions, get_thread_context
from reddit_agent.reddit.writer import reply_to_post, reply_to_comment

logger = logging.getLogger(__name__)

PROCESSED_FILE = "processed_posts.json"


class EngagerAgent:
    def __init__(
        self,
        reddit: praw.Reddit,
        anthropic_client: anthropic.Anthropic,
        config: AppConfig,
    ):
        self.reddit = reddit
        self.anthropic_client = anthropic_client
        self.config = config
        self._reply_timestamps: list[float] = []
        self._processed_ids: set[str] = self._load_processed()

    def _load_processed(self) -> set[str]:
        path = Path(PROCESSED_FILE)
        if path.exists():
            with open(path) as f:
                return set(json.load(f))
        return set()

    def _save_processed(self) -> None:
        with open(PROCESSED_FILE, "w") as f:
            json.dump(list(self._processed_ids), f)

    def _is_rate_limited(self) -> bool:
        now = time.time()
        one_hour_ago = now - 3600
        self._reply_timestamps = [t for t in self._reply_timestamps if t > one_hour_ago]
        return len(self._reply_timestamps) >= self.config.engagement.max_replies_per_hour

    def _record_reply(self) -> None:
        self._reply_timestamps.append(time.time())

    def run(self) -> None:
        logger.info("Engager agent running...")

        self._engage_subreddits()
        self._engage_mentions()

        self._save_processed()
        logger.info("Engager agent cycle complete.")

    def _engage_subreddits(self) -> None:
        for subreddit_name in self.config.engagement.subreddits:
            if self._is_rate_limited():
                logger.info("Rate limit reached, stopping for this cycle.")
                return

            logger.info("Checking r/%s for new posts...", subreddit_name)
            try:
                posts = fetch_new_posts(
                    self.reddit, subreddit_name, self.config.engagement
                )
            except Exception:
                logger.exception("Error fetching posts from r/%s", subreddit_name)
                continue

            for post in posts:
                if self._is_rate_limited():
                    return

                if post.id in self._processed_ids:
                    continue

                if not post.selftext or len(post.selftext.strip()) < 20:
                    self._processed_ids.add(post.id)
                    continue

                logger.info("Generating reply for: %s", post.title)
                try:
                    reply_body = generate_post_reply(
                        client=self.anthropic_client,
                        config=self.config,
                        post_title=post.title,
                        post_body=post.selftext,
                        subreddit=subreddit_name,
                    )

                    reply_to_post(
                        post,
                        reply_body,
                        dry_run=self.config.engagement.dry_run,
                    )
                    self._record_reply()
                except Exception:
                    logger.exception("Error replying to post '%s'", post.title)

                self._processed_ids.add(post.id)

    def _engage_mentions(self) -> None:
        if self._is_rate_limited():
            return

        logger.info("Checking inbox mentions...")
        try:
            mentions = fetch_inbox_mentions(self.reddit)
        except Exception:
            logger.exception("Error fetching inbox mentions")
            return

        for mention in mentions:
            if self._is_rate_limited():
                return

            if mention.id in self._processed_ids:
                continue

            subreddit_name = mention.subreddit.display_name if mention.subreddit else "unknown"
            thread_context = get_thread_context(mention)

            logger.info("Generating reply to mention by u/%s", mention.author.name if mention.author else "[deleted]")
            try:
                reply_body = generate_mention_reply(
                    client=self.anthropic_client,
                    config=self.config,
                    comment_body=mention.body,
                    thread_context=thread_context,
                    subreddit=subreddit_name,
                )

                reply_to_comment(
                    mention,
                    reply_body,
                    dry_run=self.config.engagement.dry_run,
                )
                self._record_reply()

                mention.mark_read()
            except Exception:
                logger.exception("Error replying to mention")

            self._processed_ids.add(mention.id)
