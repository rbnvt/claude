from reddit_agent.config import load_config, AppConfig


def test_load_config_defaults():
    config = load_config("nonexistent.yaml")
    assert isinstance(config, AppConfig)
    assert config.engagement.dry_run is True
    assert config.promotion.mention_frequency == 0.4


def test_config_has_expected_fields(app_config):
    assert app_config.reddit.user_agent == "test-agent/1.0"
    assert "SAT" in app_config.engagement.subreddits
    assert app_config.engagement.max_replies_per_hour == 5
    assert app_config.personality.tone == "friendly tutor"
    assert len(app_config.personality.rules) == 2
