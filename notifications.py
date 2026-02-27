import requests
import os
from dotenv import load_dotenv

load_dotenv()

class GrokService:
    def __init__(self, api_key=None):
        # The user specifically mentioned Groq (gsk_...)
        self.api_key = api_key or os.getenv("GROQ_API_KEY") or os.getenv("XAI_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

    def summarize(self, email_content):
        if not self.api_key:
            return "Error: No API Key provided for Groq."
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        prompt = f"Resume de forma concisa el siguiente correo electrónico, destacando lo más importante:\n\n{email_content}"
        
        data = {
            "model": "llama-3.3-70b-versatile", # Groq model
            "messages": [
                {"role": "system", "content": "Eres un asistente experto en resumir correos electrónicos de forma ejecutiva y clara en español."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.5
        }

        try:
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Error llamando a Groq: {e}"

class TelegramService:
    def __init__(self, bot_token=None, chat_id=None):
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")

    def send_message(self, message):
        if not self.bot_token or not self.chat_id:
            return "Error: Telegram configuration missing."
        
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        
        # Helper to send and check
        def attempt_send(text, mode=None):
            payload = {
                "chat_id": self.chat_id,
                "text": text
            }
            if mode:
                payload["parse_mode"] = mode
            try:
                resp = requests.post(url, data=payload, timeout=10)
                return resp
            except Exception as e:
                print(f"Connection error to Telegram: {e}")
                return None

        # 1. Try with Markdown
        response = attempt_send(message, "Markdown")
        
        # 2. If it failed with 400 (usually parse error), try plain text
        if response is not None and response.status_code == 400:
            print(f"Telegram Markdown failed (400). Retrying as plain text. Message: {message[:100]}...")
            response = attempt_send(message)
        
        if response and response.status_code == 200:
            return True
        else:
            status = response.status_code if response else "Unknown"
            text = response.text if response else "No response"
            print(f"Telegram final failure. Status: {status}, Response: {text}")
            return False
