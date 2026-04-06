import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

class ThreadAnalyzer:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        # Working model from diagnostic: gemini-2.0-flash
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"

    def analyze_thread(self, title, text):
        """Analyzes a thread using Gemini API (via direct request) and returns a score and flags."""
        prompt = f"""
        Analyze the following Reddit thread for 'FQ Source' (an AI-powered procurement platform for industrial technology).
        
        Thread Title: {title}
        Thread Content: {text}
        
        Task:
        1. Identify buying intent (looking for suppliers, RFX help, procurement automation).
        2. Identify competitor mentions (e.g., Jaggaer, SAP Ariba, Coupa, Ivalua, or generic sourcing consultants).
        3. Score the thread from 0 to 10 based on how valuable it is for FQ Source to engage (10 is high value).
        
        Output MUST be a valid JSON object WITH NO MARKDOWN FORMATTING, just the JSON string, with the following format:
        {{
            "intent_score": <int>,
            "buying_intent_detected": <bool>,
            "competitor_mentions": [<str>],
            "engagement_score": <int>,
            "reasoning": "<brief_explanation>"
        }}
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
            
            # Extract text from Gemini response structure
            content = data['candidates'][0]['content']['parts'][0]['text'].strip()
            
            # Basic cleanup if model adds markdown
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                 content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"Error analyzing thread with Gemini API: {e}")
            return {
                "intent_score": 0,
                "buying_intent_detected": False,
                "competitor_mentions": [],
                "engagement_score": 0,
                "reasoning": f"Analysis failed: {e}"
            }

if __name__ == "__main__":
    analyzer = ThreadAnalyzer()
