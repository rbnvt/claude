from __future__ import annotations

import yaml
from pathlib import Path
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class RedditConfig(BaseModel):
    user_agent: str = "sat-act-helper/1.0"


class AnthropicConfig(BaseModel):
    model: str = "claude-sonnet-4-20250514"


class PromotionConfig(BaseModel):
    youtube_channel: str = "https://youtube.com/@nicevilletutoring"
    website: str = "https://nicevilletutoring.com/test-prep"
    mention_frequency: float = 0.4


class EngagementConfig(BaseModel):
    subreddits: list[str] = ["SAT", "ACT", "ApplyingToCollege"]
    polling_interval_seconds: int = 120
    max_replies_per_hour: int = 5
    min_post_score: int = 1
    post_sort: str = "new"
    max_posts_per_poll: int = 10
    dry_run: bool = True


class PersonalityConfig(BaseModel):
    tone: str = "friendly, knowledgeable tutor who genuinely wants to help"
    expertise: list[str] = []
    rules: list[str] = []


class Secrets(BaseSettings):
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_username: str = ""
    reddit_password: str = ""
    anthropic_api_key: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


class AppConfig(BaseModel):
    reddit: RedditConfig = RedditConfig()
    anthropic: AnthropicConfig = AnthropicConfig()
    promotion: PromotionConfig = PromotionConfig()
    engagement: EngagementConfig = EngagementConfig()
    personality: PersonalityConfig = PersonalityConfig()
    secrets: Secrets = Secrets()


def load_config(config_path: str = "config.yaml") -> AppConfig:
    path = Path(config_path)
    if path.exists():
        with open(path) as f:
            data = yaml.safe_load(f) or {}
    else:
        data = {}

    secrets = Secrets()
    return AppConfig(
        reddit=RedditConfig(**data.get("reddit", {})),
        anthropic=AnthropicConfig(**data.get("anthropic", {})),
        promotion=PromotionConfig(**data.get("promotion", {})),
        engagement=EngagementConfig(**data.get("engagement", {})),
        personality=PersonalityConfig(**data.get("personality", {})),
        secrets=secrets,
    )
