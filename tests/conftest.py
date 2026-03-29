from __future__ import annotations

from unittest.mock import MagicMock
import pytest

from reddit_agent.config import (
    AppConfig,
    RedditConfig,
    AnthropicConfig,
    PromotionConfig,
    EngagementConfig,
    PersonalityConfig,
    Secrets,
)


@pytest.fixture
def app_config():
    return AppConfig(
        reddit=RedditConfig(user_agent="test-agent/1.0"),
        anthropic=AnthropicConfig(model="claude-sonnet-4-20250514"),
        promotion=PromotionConfig(
            youtube_channel="https://youtube.com/@nicevilletutoring",
            website="https://nicevilletutoring.com/test-prep",
            mention_frequency=0.4,
        ),
        engagement=EngagementConfig(
            subreddits=["SAT", "ACT"],
            polling_interval_seconds=120,
            max_replies_per_hour=5,
            dry_run=True,
        ),
        personality=PersonalityConfig(
            tone="friendly tutor",
            expertise=["SAT math", "ACT science"],
            rules=["Be helpful", "Keep replies under 300 words"],
        ),
        secrets=Secrets(
            reddit_client_id="test_id",
            reddit_client_secret="test_secret",
            reddit_username="test_user",
            reddit_password="test_pass",
            anthropic_api_key="test_key",
        ),
    )


@pytest.fixture
def mock_reddit():
    return MagicMock()


@pytest.fixture
def mock_anthropic():
    client = MagicMock()
    message = MagicMock()
    message.content = [MagicMock(text="This is a helpful reply about SAT prep.")]
    client.messages.create.return_value = message
    return client
