from __future__ import annotations

import argparse
import logging
import signal
import sys

from apscheduler.schedulers.blocking import BlockingScheduler

from reddit_agent.config import load_config
from reddit_agent.reddit.client import create_reddit_client
from reddit_agent.llm.client import create_anthropic_client
from reddit_agent.agents.engager import EngagerAgent

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Reddit SAT/ACT Prep Agent")
    parser.add_argument("--config", default="config.yaml", help="Path to config file")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run one cycle and exit (don't start scheduler)",
    )
    args = parser.parse_args()

    setup_logging(verbose=args.verbose)

    config = load_config(args.config)
    logger.info("Config loaded. Dry run: %s", config.engagement.dry_run)
    logger.info("Monitoring subreddits: %s", config.engagement.subreddits)

    reddit = create_reddit_client(config)
    anthropic_client = create_anthropic_client(config)

    agent = EngagerAgent(reddit, anthropic_client, config)

    if args.once:
        logger.info("Running single cycle...")
        agent.run()
        logger.info("Done.")
        return

    scheduler = BlockingScheduler()
    scheduler.add_job(
        agent.run,
        "interval",
        seconds=config.engagement.polling_interval_seconds,
        id="engager",
        name="Reddit Engager Agent",
    )

    def shutdown(signum, frame):
        logger.info("Shutting down...")
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info(
        "Starting scheduler (polling every %ds)...",
        config.engagement.polling_interval_seconds,
    )
    agent.run()  # Run once immediately
    scheduler.start()


if __name__ == "__main__":
    main()
