import os
import praw
import requests
from dotenv import load_dotenv

load_dotenv()

class ReplyAgent:
    def __init__(self):
        # Initialize Reddit if credentials exist
        try:
            self.reddit = praw.Reddit(
                client_id=os.getenv("REDDIT_CLIENT_ID"),
                client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
                password=os.getenv("REDDIT_PASSWORD"),
                user_agent=os.getenv("REDDIT_USER_AGENT", "FQSourceAgent:v1.0 (by /u/admin)"),
                username=os.getenv("REDDIT_USERNAME")
            )
        except Exception as e:
            print(f"Warning: Reddit client not initialized: {e}")
            self.reddit = None

        self.api_key = os.getenv("GEMINI_API_KEY")
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"
        self.dry_run = os.getenv("DRY_RUN", "True").lower() == "true"

    def draft_reply(self, thread_title, thread_text):
        """Drafts a human-sounding reply using Gemini API (via direct request)."""
        prompt = f"""
        Draft a human-sounding response to this Reddit thread on behalf of FQ Source (www.fqsource.com).
        
        FQ Source Description: AI-powered procurement platform for industrial technology. Automates supplier discovery and RFX orchestration.
        
        Thread Title: {thread_title}
        Thread Content: {thread_text}
        
        Guidelines:
        - Sound human, helpful, and professional.
        - DO NOT sound like a typical corporate ad.
        - Acknowledge their specific problem.
        - Briefly mention how FQ Source might help solve it.
        - Keep it concise (2-4 sentences).
        
        Draft:
        """
        
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        
        try:
            response = requests.post(self.url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data['candidates'][0]['content']['parts'][0]['text'].strip()
        except Exception as e:
            print(f"Error drafting reply with Gemini API: {e}")
            return ""

    def post_reply(self, thread_id, reply_text):
        """Posts a reply to a thread."""
        if self.dry_run:
            print(f"[DRY-RUN] Posting to {thread_id}: {reply_text}")
            return True
        
        if not self.reddit:
            print("Error: Cannot post, Reddit client not configured.")
            return False

        try:
            submission = self.reddit.submission(id=thread_id)
            submission.reply(reply_text)
            return True
        except Exception as e:
            print(f"Error posting reply: {e}")
            return False

if __name__ == "__main__":
    agent = ReplyAgent()
