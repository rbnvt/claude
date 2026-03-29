from unittest.mock import patch

from reddit_agent.llm.content import generate_post_reply, generate_mention_reply
from reddit_agent.llm.prompts import build_system_prompt, build_reply_prompt


def test_build_system_prompt_without_promotion(app_config):
    prompt = build_system_prompt(app_config, include_promotion=False)
    assert "SAT math" in prompt
    assert "friendly tutor" in prompt
    assert "youtube.com" not in prompt


def test_build_system_prompt_with_promotion(app_config):
    prompt = build_system_prompt(app_config, include_promotion=True)
    assert "youtube.com/@nicevilletutoring" in prompt
    assert "nicevilletutoring.com/test-prep" in prompt


def test_build_reply_prompt():
    prompt = build_reply_prompt(
        post_title="Help with SAT math",
        post_body="I'm struggling with algebra questions.",
        subreddit="SAT",
    )
    assert "r/SAT" in prompt
    assert "Help with SAT math" in prompt
    assert "algebra" in prompt


def test_generate_post_reply(mock_anthropic, app_config):
    with patch("reddit_agent.llm.content.random") as mock_random:
        mock_random.random.return_value = 0.5  # Above 0.4, no promotion
        reply = generate_post_reply(
            client=mock_anthropic,
            config=app_config,
            post_title="SAT math help",
            post_body="How do I improve my math score?",
            subreddit="SAT",
        )
    assert reply == "This is a helpful reply about SAT prep."
    mock_anthropic.messages.create.assert_called_once()


def test_generate_mention_reply(mock_anthropic, app_config):
    with patch("reddit_agent.llm.content.random") as mock_random:
        mock_random.random.return_value = 0.1  # Below 0.4, include promotion
        reply = generate_mention_reply(
            client=mock_anthropic,
            config=app_config,
            comment_body="Can you help me with ACT science?",
            thread_context=["Original post about ACT"],
            subreddit="ACT",
        )
    assert reply == "This is a helpful reply about SAT prep."
    call_kwargs = mock_anthropic.messages.create.call_args
    assert "nicevilletutoring" in call_kwargs.kwargs["system"]
