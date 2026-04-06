import os
import praw
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class RedditScanner:
    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            password=os.getenv("REDDIT_PASSWORD"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "FQSourceAgent:v1.0 (by /u/admin)"),
            username=os.getenv("REDDIT_USERNAME"),
        )
        self.subreddits = os.getenv("SUBREDDITS", "procurement,manufacturing,robotics").split(",")

    def scan_threads(self, hours=24):
        """Scans threads in target subreddits from the last `hours`."""
        opportunities = []
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)

        for sub_name in self.subreddits:
            try:
                subreddit = self.reddit.subreddit(sub_name.strip())
                for submission in subreddit.new(limit=50):
                    created_at = datetime.utcfromtimestamp(submission.created_utc)
                    if created_at > cutoff_time:
                        opportunities.append({
                            "id": submission.id,
                            "title": submission.title,
                            "text": submission.selftext,
                            "url": submission.url,
                            "subreddit": sub_name,
                            "created_at": created_at.isoformat()
                        })
                    else:
                        # Since it's sorted by new, we can stop if we hit older threads
                        break
            except Exception as e:
                print(f"Error scanning r/{sub_name}: {e}")
        
        return opportunities

if __name__ == "__main__":
    # Test scanner
    scanner = RedditScanner()
    # threads = scanner.scan_threads()
    # print(f"Found {len(threads)} potential opportunities.")
