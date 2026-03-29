import json
import time
from unittest.mock import MagicMock, patch

from reddit_agent.agents.engager import EngagerAgent


def test_rate_limiting(mock_reddit, mock_anthropic, app_config):
    app_config.engagement.max_replies_per_hour = 2
    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)

    agent._record_reply()
    agent._record_reply()
    assert agent._is_rate_limited() is True


def test_rate_limit_expires(mock_reddit, mock_anthropic, app_config):
    app_config.engagement.max_replies_per_hour = 1
    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)

    agent._reply_timestamps = [time.time() - 3700]  # Over an hour ago
    assert agent._is_rate_limited() is False


def test_skips_processed_posts(mock_reddit, mock_anthropic, app_config):
    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)
    agent._processed_ids = {"abc123"}

    post = MagicMock()
    post.id = "abc123"
    post.selftext = "Some question about SAT"
    post.score = 5
    post.is_self = True

    subreddit = MagicMock()
    subreddit.new.return_value = [post]
    mock_reddit.subreddit.return_value = subreddit

    with patch("reddit_agent.agents.engager.generate_post_reply") as mock_gen:
        agent._engage_subreddits()
        mock_gen.assert_not_called()


def test_skips_short_posts(mock_reddit, mock_anthropic, app_config):
    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)

    post = MagicMock()
    post.id = "short1"
    post.selftext = "Help"
    post.score = 5
    post.is_self = True

    subreddit = MagicMock()
    subreddit.new.return_value = [post]
    mock_reddit.subreddit.return_value = subreddit

    with patch("reddit_agent.agents.engager.generate_post_reply") as mock_gen:
        agent._engage_subreddits()
        mock_gen.assert_not_called()


def test_engages_valid_post(mock_reddit, mock_anthropic, app_config, tmp_path):
    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)

    post = MagicMock()
    post.id = "valid1"
    post.title = "How to improve SAT math score?"
    post.selftext = "I'm scoring around 600 on math and want to get to 750. What strategies should I use?"
    post.score = 5
    post.is_self = True
    post.subreddit.display_name = "SAT"

    subreddit = MagicMock()
    subreddit.new.return_value = [post]
    mock_reddit.subreddit.return_value = subreddit

    with patch("reddit_agent.agents.engager.generate_post_reply", return_value="Great question! Here's how..."):
        agent._engage_subreddits()

    assert "valid1" in agent._processed_ids


def test_save_and_load_processed(mock_reddit, mock_anthropic, app_config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    agent = EngagerAgent(mock_reddit, mock_anthropic, app_config)
    agent._processed_ids = {"a", "b", "c"}
    agent._save_processed()

    agent2 = EngagerAgent(mock_reddit, mock_anthropic, app_config)
    assert agent2._processed_ids == {"a", "b", "c"}
