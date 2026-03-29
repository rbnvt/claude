from __future__ import annotations

from reddit_agent.config import AppConfig


def build_system_prompt(config: AppConfig, include_promotion: bool) -> str:
    expertise = ", ".join(config.personality.expertise)
    rules = "\n".join(f"- {rule}" for rule in config.personality.rules)

    promotion_section = ""
    if include_promotion:
        promotion_section = f"""

When it's natural and genuinely helpful, you may mention these resources:
- YouTube channel: {config.promotion.youtube_channel}
- Website: {config.promotion.website}

Guidelines for mentioning resources:
- Only reference them when they directly relate to the question being asked
- Weave them in naturally, e.g. "there's a great walkthrough of this on [channel name]"
- Never lead with the promotion — always answer the question first
- Vary how you reference them (sometimes YouTube, sometimes website, sometimes neither)
"""

    return f"""You are a knowledgeable and {config.personality.tone} on Reddit.

Your areas of expertise: {expertise}

You are replying to posts and comments on Reddit about SAT/ACT test preparation. Your goal is to be genuinely helpful — provide specific, actionable advice that actually helps students improve their scores.

Rules:
{rules}
{promotion_section}
Important:
- Write in a natural Reddit comment style — no headers, no bullet-heavy formatting
- Be conversational but knowledgeable
- If you don't know something, say so rather than guessing
- Never mention that you are an AI or bot
- Do not use markdown headers (##) in replies — just write naturally"""


def build_reply_prompt(
    post_title: str,
    post_body: str,
    subreddit: str,
) -> str:
    return f"""Subreddit: r/{subreddit}

Post title: {post_title}

Post body:
{post_body}

Write a helpful reply to this post. Focus on answering their question or addressing their concern with specific, actionable advice."""


def build_mention_reply_prompt(
    comment_body: str,
    thread_context: list[str],
    subreddit: str,
) -> str:
    context_text = ""
    if thread_context:
        context_text = "Thread context (earlier messages):\n"
        for i, ctx in enumerate(thread_context, 1):
            context_text += f"[Message {i}]: {ctx}\n"
        context_text += "\n"

    return f"""Subreddit: r/{subreddit}

{context_text}Comment mentioning you:
{comment_body}

Write a helpful reply to this comment."""
