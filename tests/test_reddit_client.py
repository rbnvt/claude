from unittest.mock import MagicMock

from reddit_agent.reddit.reader import fetch_new_posts, get_thread_context
from reddit_agent.config import EngagementConfig


def test_fetch_new_posts_filters_by_score():
    reddit = MagicMock()
    config = EngagementConfig(min_post_score=3, max_posts_per_poll=10)

    post_good = MagicMock()
    post_good.score = 5
    post_good.is_self = True

    post_bad = MagicMock()
    post_bad.score = 1
    post_bad.is_self = True

    subreddit = MagicMock()
    subreddit.new.return_value = [post_good, post_bad]
    reddit.subreddit.return_value = subreddit

    posts = fetch_new_posts(reddit, "SAT", config)
    assert len(posts) == 1
    assert posts[0] == post_good


def test_fetch_new_posts_filters_link_posts():
    reddit = MagicMock()
    config = EngagementConfig(min_post_score=1, max_posts_per_poll=10)

    text_post = MagicMock()
    text_post.score = 5
    text_post.is_self = True

    link_post = MagicMock()
    link_post.score = 5
    link_post.is_self = False

    subreddit = MagicMock()
    subreddit.new.return_value = [text_post, link_post]
    reddit.subreddit.return_value = subreddit

    posts = fetch_new_posts(reddit, "SAT", config)
    assert len(posts) == 1
    assert posts[0] == text_post


def test_get_thread_context():
    grandparent = MagicMock(spec=["body", "selftext"])
    grandparent.selftext = "Original post about SAT"
    grandparent.body = "Original post about SAT"

    parent = MagicMock(spec=["body", "parent"])
    parent.body = "First reply"
    parent.parent.return_value = grandparent

    comment = MagicMock(spec=["body", "parent"])
    comment.body = "Mentioned comment"
    comment.parent.return_value = parent

    context = get_thread_context(comment, max_depth=3)
    assert len(context) == 2
    assert "Original post" in context[0]
    assert "First reply" in context[1]
