# Reddit Sentiment Analyzer

A personal research tool that analyzes sentiment trends across technology-focused subreddits using Reddit's official API.

## What It Does

- Fetches recent posts and comments from a curated list of tech subreddits (read-only)
- Runs basic sentiment analysis (keyword-based scoring)
- Generates summary reports showing sentiment trends by subreddit
- Saves results locally as JSON for personal review

## What It Does NOT Do

- Does not post, comment, vote, or send messages on Reddit
- Does not collect private or user-specific data
- Does not redistribute or publish any Reddit data
- Does not train AI/ML models on Reddit data
- Is not a commercial product or service

## Subreddits Monitored

- r/technology
- r/programming
- r/webdev
- r/MachineLearning

## Setup

1. Clone this repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your Reddit API credentials:
   ```
   cp .env.example .env
   ```
4. Run the analyzer:
   ```
   python sentiment_analyzer.py
   ```

## API Usage

This tool is designed to be lightweight and respectful of Reddit's infrastructure:

- Fetches ~25 posts per subreddit per run
- Includes a 2-second delay between subreddit requests
- Runs on a manual or weekly schedule (not continuous)
- Estimated usage: a few hundred API calls per week at most

## Privacy

See [PRIVACY.md](PRIVACY.md) for the full privacy policy.

## License

MIT — for personal use only.
