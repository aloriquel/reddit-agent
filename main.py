import os
import time
import schedule
from dotenv import load_dotenv
from src.reddit_scanner import RedditScanner
from src.thread_analyzer import ThreadAnalyzer
from src.reply_agent import ReplyAgent
from src.notifier import Notifier

load_dotenv()

def run_job():
    print(f"[{time.ctime()}] Starting daily Reddit scan...")
    
    scanner = RedditScanner()
    analyzer = ThreadAnalyzer()
    replier = ReplyAgent()
    notifier = Notifier()

    # 1. Scan for threads (last 24 hours)
    raw_threads = scanner.scan_threads(hours=24)
    print(f"Found {len(raw_threads)} potential threads.")

    processed_opportunities = []

    for thread in raw_threads:
        # 2. Analyze thread
        analysis = analyzer.analyze_thread(thread["title"], thread["text"])
        
        # 3. Score threshold (e.g., only engage if score >= 7)
        if analysis.get("engagement_score", 0) >= 7:
            print(f"Top Opportunity: {thread['title']} (Score: {analysis['engagement_score']})")
            
            # 4. Draft reply
            reply_text = replier.draft_reply(thread["title"], thread["text"])
            
            # 5. Post reply (will be dry-run if configured)
            if reply_text:
                success = replier.post_reply(thread["id"], reply_text)
                
                # Add to report
                thread["analysis"] = analysis
                thread["drafted_reply"] = reply_text
                thread["posted_success"] = success
                processed_opportunities.append(thread)
        else:
            print(f"Skipping thread: {thread['title']} (Score: {analysis.get('engagement_score', 0)})")

    # 6. Send summary digest
    if processed_opportunities:
        notifier.send_digest(processed_opportunities)
    else:
        print("No high-value opportunities found today.")

def main():
    print("FQ Source Reddit Agent is running...")
    
    # Run once immediately (optional, or just wait for schedule)
    # run_job()

    # Schedule for daily execution (e.g., at 09:00 AM)
    schedule.every().day.at("09:00").do(run_job)

    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main()
