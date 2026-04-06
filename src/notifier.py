import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
from dotenv import load_dotenv

load_dotenv()

class Notifier:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.recipient_email = os.getenv("RECIPIENT_EMAIL")

    def send_digest(self, opportunities_data):
        """Sends a daily email digest with all found opportunities and replies."""
        if not opportunities_data:
            print("No opportunities to send in digest.")
            return False

        subject = f"FQ Source Reddit Agent: Daily Digest - {len(opportunities_data)} opportunities"
        
        template_str = """
        <html>
        <body>
        <h2>FQ Source Reddit Agent Daily Digest</h2>
        <p>Found {{ opportunities_data|length }} prospective opportunities on Reddit.</p>
        <hr>
        {% for opp in opportunities_data %}
        <div style="margin-bottom: 20px; border-bottom: 1px solid #ccc; padding-bottom: 10px;">
            <h3>Subreddit: r/{{ opp.subreddit }}</h3>
            <p><strong>Title:</strong> {{ opp.title }}</p>
            <p><strong>URL:</strong> <a href="{{ opp.url }}">{{ opp.url }}</a></p>
            <p><strong>Engagement Score:</strong> {{ opp.analysis.engagement_score }}/10</p>
            <p><strong>Intent reasoning:</strong> {{ opp.analysis.reasoning }}</p>
            <p><strong>Drafted Reply:</strong></p>
            <blockquote style="background-color: #f9f9f9; padding: 10px; border-left: 5px solid #007bff;">
                {{ opp.drafted_reply }}
            </blockquote>
        </div>
        {% endfor %}
        </body>
        </html>
        """
        
        template = Template(template_str)
        html_content = template.render(opportunities_data=opportunities_data)

        msg = MIMEMultipart()
        msg["From"] = self.smtp_username
        msg["To"] = self.recipient_email
        msg["Subject"] = subject
        msg.attach(MIMEText(html_content, "html"))

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            print("Daily digest email sent successfully.")
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

if __name__ == "__main__":
    # Test notifier (mock data)
    notifier = Notifier()
    # mock_data = [{
    #     "subreddit": "procurement",
    #     "title": "CNC Supplier needed",
    #     "url": "https://reddit.com/r/procurement/test",
    #     "analysis": {"engagement_score": 9, "reasoning": "High intent."},
    #     "drafted_reply": "Hi! We help with that."
    # }]
    # notifier.send_digest(mock_data)
