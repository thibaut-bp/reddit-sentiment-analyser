"""
Reddit Sentiment Analyzer
A personal research tool for analyzing sentiment trends in technology-focused subreddits.
Read-only — does not post, vote, comment, or interact with Reddit in any way.
"""

import praw
import json
import os
import time
from datetime import datetime, timezone
from collections import defaultdict

# --- Configuration ---

SUBREDDITS = [
    "technology",
    "programming",
    "webdev",
    "MachineLearning",
    "comfyui",
    "StableDiffusion",
    "artificial",
    "AItools",
    "LocalLLaMA",
    "deeplearning",
]

POSTS_PER_SUBREDDIT = 25  # Keep volume low
COMMENTS_PER_POST = 10
OUTPUT_DIR = "data"


def create_reddit_client():
    """
    Create an authenticated Reddit client using OAuth2.
    Credentials should be set as environment variables:
        REDDIT_CLIENT_ID
        REDDIT_CLIENT_SECRET
        REDDIT_USER_AGENT
    """
    return praw.Reddit(
        client_id=os.environ.get("REDDIT_CLIENT_ID"),
        client_secret=os.environ.get("REDDIT_CLIENT_SECRET"),
        user_agent=os.environ.get(
            "REDDIT_USER_AGENT",
            "sentiment-analyzer:v0.1.0 (personal research project)",
        ),
    )


def fetch_subreddit_posts(reddit, subreddit_name, limit=POSTS_PER_SUBREDDIT):
    """
    Fetch recent posts from a subreddit (read-only).
    Returns a list of post dicts with title, text, score, and top comments.
    """
    subreddit = reddit.subreddit(subreddit_name)
    posts = []

    for submission in subreddit.hot(limit=limit):
        post_data = {
            "id": submission.id,
            "subreddit": subreddit_name,
            "title": submission.title,
            "selftext": submission.selftext[:2000] if submission.selftext else "",
            "score": submission.score,
            "num_comments": submission.num_comments,
            "created_utc": datetime.fromtimestamp(
                submission.created_utc, tz=timezone.utc
            ).isoformat(),
            "url": submission.url,
            "comments": [],
        }

        # Fetch top-level comments (read-only)
        submission.comment_sort = "top"
        submission.comments.replace_more(limit=0)
        for comment in submission.comments[:COMMENTS_PER_POST]:
            post_data["comments"].append(
                {
                    "id": comment.id,
                    "body": comment.body[:1000] if comment.body else "",
                    "score": comment.score,
                    "created_utc": datetime.fromtimestamp(
                        comment.created_utc, tz=timezone.utc
                    ).isoformat(),
                }
            )

        posts.append(post_data)

    return posts


def simple_sentiment_score(text):
    """
    Basic keyword-based sentiment scoring.
    Returns a float between -1.0 (negative) and 1.0 (positive).

    This is a naive implementation for demonstration purposes.
    A production version would use a proper NLP library (e.g. VADER, TextBlob, or a transformer model).
    """
    positive_words = {
        "great", "awesome", "love", "excellent", "amazing", "good", "best",
        "fantastic", "helpful", "easy", "fast", "powerful", "useful", "nice",
        "perfect", "recommend", "improved", "exciting", "innovative", "clean",
    }
    negative_words = {
        "bad", "terrible", "hate", "awful", "worst", "slow", "broken",
        "annoying", "frustrating", "difficult", "complicated", "expensive",
        "bug", "crash", "fail", "error", "useless", "disappointed", "ugly",
        "painful", "confusing", "bloated", "laggy", "unreliable",
    }

    words = text.lower().split()
    if not words:
        return 0.0

    pos_count = sum(1 for w in words if w in positive_words)
    neg_count = sum(1 for w in words if w in negative_words)
    total = pos_count + neg_count

    if total == 0:
        return 0.0

    return round((pos_count - neg_count) / total, 3)


def analyze_posts(posts):
    """
    Run sentiment analysis on a list of posts and their comments.
    Returns enriched post data with sentiment scores.
    """
    for post in posts:
        combined_text = post["title"] + " " + post["selftext"]
        post["sentiment"] = simple_sentiment_score(combined_text)

        comment_sentiments = []
        for comment in post["comments"]:
            score = simple_sentiment_score(comment["body"])
            comment["sentiment"] = score
            comment_sentiments.append(score)

        post["avg_comment_sentiment"] = (
            round(sum(comment_sentiments) / len(comment_sentiments), 3)
            if comment_sentiments
            else 0.0
        )

    return posts


def generate_summary(all_posts):
    """
    Generate a high-level sentiment summary across all subreddits.
    """
    by_subreddit = defaultdict(list)
    for post in all_posts:
        by_subreddit[post["subreddit"]].append(post)

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_posts_analyzed": len(all_posts),
        "subreddits": {},
    }

    for sub, posts in by_subreddit.items():
        sentiments = [p["sentiment"] for p in posts]
        comment_sentiments = [p["avg_comment_sentiment"] for p in posts]

        summary["subreddits"][sub] = {
            "posts_analyzed": len(posts),
            "avg_post_sentiment": round(sum(sentiments) / len(sentiments), 3),
            "avg_comment_sentiment": (
                round(sum(comment_sentiments) / len(comment_sentiments), 3)
                if comment_sentiments
                else 0.0
            ),
            "most_positive_post": max(posts, key=lambda p: p["sentiment"])["title"],
            "most_negative_post": min(posts, key=lambda p: p["sentiment"])["title"],
        }

    return summary


def save_results(all_posts, summary):
    """Save raw data and summary to JSON files."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    raw_path = os.path.join(OUTPUT_DIR, f"posts_{timestamp}.json")
    with open(raw_path, "w") as f:
        json.dump(all_posts, f, indent=2)

    summary_path = os.path.join(OUTPUT_DIR, f"summary_{timestamp}.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"Saved {len(all_posts)} posts to {raw_path}")
    print(f"Saved summary to {summary_path}")


def main():
    print("Reddit Sentiment Analyzer — Personal Research Tool")
    print("=" * 50)
    print(f"Subreddits: {', '.join(SUBREDDITS)}")
    print(f"Posts per subreddit: {POSTS_PER_SUBREDDIT}")
    print()

    reddit = create_reddit_client()
    all_posts = []

    for subreddit_name in SUBREDDITS:
        print(f"Fetching r/{subreddit_name}...")
        try:
            posts = fetch_subreddit_posts(reddit, subreddit_name)
            analyzed = analyze_posts(posts)
            all_posts.extend(analyzed)
            print(f"  -> {len(posts)} posts fetched and analyzed")
        except Exception as e:
            print(f"  -> Error fetching r/{subreddit_name}: {e}")

        # Respect rate limits
        time.sleep(2)

    if all_posts:
        summary = generate_summary(all_posts)
        save_results(all_posts, summary)

        print()
        print("Summary")
        print("-" * 40)
        for sub, data in summary["subreddits"].items():
            print(
                f"  r/{sub}: avg sentiment = {data['avg_post_sentiment']:.3f} "
                f"({data['posts_analyzed']} posts)"
            )
    else:
        print("No posts were fetched. Check your credentials and network connection.")


if __name__ == "__main__":
    main()
