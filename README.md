# Reddit SAT/ACT Prep Agent

A Reddit bot that monitors SAT/ACT prep subreddits, answers student questions using Claude, and naturally promotes [Niceville Tutoring](https://nicevilletutoring.com/test-prep) resources when relevant.

## How It Works

The agent polls r/SAT, r/ACT, and r/ApplyingToCollege for new posts. When it finds a question it can help with, it uses Claude to generate a helpful, specific reply. About 40% of the time, it naturally mentions the YouTube channel or website as an additional resource.

Key features:
- **Value-first approach** - always answers the question before any promotion
- **Rate limiting** - max 5 replies per hour to avoid spam
- **Dry-run mode** - enabled by default, logs replies without posting
- **Duplicate tracking** - never replies to the same post twice

## Setup

### 1. Reddit API Credentials

1. Create a Reddit account for your bot
2. Go to https://www.reddit.com/prefs/apps and create a "script" type application
3. Note the `client_id` (under the app name) and `client_secret`

### 2. Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

### 3. Install

```bash
pip install -e ".[dev]"
```

### 4. Configure

Edit `config.yaml` to customize subreddits, posting rules, and personality settings.

## Usage

```bash
# Run once (dry-run mode by default)
reddit-agent --once

# Run continuously with scheduler
reddit-agent

# Enable verbose logging
reddit-agent --verbose

# Use a custom config file
reddit-agent --config my-config.yaml
```

To actually post replies, set `dry_run: false` in `config.yaml`.

## Testing

```bash
pytest tests/ -v
```

## Project Structure

```
src/reddit_agent/
  config.py          - Configuration loading (YAML + .env)
  main.py            - Entry point with APScheduler
  reddit/
    client.py        - PRAW authentication
    reader.py        - Fetch posts and mentions
    writer.py        - Submit replies
  llm/
    client.py        - Anthropic SDK wrapper
    prompts.py       - System prompts for SAT/ACT tutoring
    content.py       - Reply generation logic
  agents/
    engager.py       - Main engagement agent loop
```
