import imaplib
import email
from email.header import decode_header
import json
import os
import threading
import time
from datetime import datetime

class GmailMonitor:
    def __init__(self, email_addr, app_password, callback):
        self.email_addr = email_addr
        self.app_password = app_password
        self.callback = callback  # Function to call when a new email arrives
        self.running = False
        self.last_checked_id = None

    def connect(self):
        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(self.email_addr, self.app_password)
            return mail
        except Exception as e:
            print(f"Error connecting to {self.email_addr}: {e}")
            return None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _monitor_loop(self):
        # Initial check to get the latest IDs and ignore them
        mail = self.connect()
        if not mail:
            self.callback({"error": f"Could not connect to {self.email_addr}"})
            return

        try:
            mail.select("INBOX")
            status, messages = mail.search(None, "ALL")
            if status == "OK":
                id_list = messages[0].split()
                if id_list:
                    # We store the set of current IDs to ignore them
                    self.processed_ids = set(id_list)
                    self.last_checked_id = id_list[-1]
                else:
                    self.processed_ids = set()
            mail.logout()
        except Exception as e:
            print(f"Initial sync error for {self.email_addr}: {e}")
            self.processed_ids = set()

        while self.running:
            try:
                mail = self.connect()
                if not mail:
                    time.sleep(30)
                    continue

                mail.select("INBOX")
                # Search for ALL messages and find the ones we haven't seen in this session
                status, messages = mail.search(None, "ALL")
                if status == "OK":
                    id_list = messages[0].split()
                    for msg_id in id_list:
                        if msg_id not in self.processed_ids:
                            # Process only NEW message
                            res, msg_data = mail.fetch(msg_id, "(RFC822)")
                            for response_part in msg_data:
                                if isinstance(response_part, tuple):
                                    msg = email.message_from_bytes(response_part[1])
                                    self._process_email(msg)
                            self.processed_ids.add(msg_id)
                
                mail.logout()
            except Exception as e:
                print(f"Monitor error for {self.email_addr}: {e}")
            
            time.sleep(30) # Poll every 30 seconds

    def _process_email(self, msg):
        try:
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                try:
                    subject = subject.decode(encoding if encoding else "utf-8")
                except:
                    subject = subject.decode("latin-1", errors="replace")
            
            from_ = msg.get("From")
            
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))
                    if content_type == "text/plain" and "attachment" not in content_disposition:
                        payload = part.get_payload(decode=True)
                        try:
                            body = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
                        except:
                            body = payload.decode("latin-1", errors="replace")
                        break
            else:
                payload = msg.get_payload(decode=True)
                try:
                    body = payload.decode(msg.get_content_charset() or "utf-8", errors="replace")
                except:
                    body = payload.decode("latin-1", errors="replace")

            email_data = {
                "account": self.email_addr,
                "from": from_,
                "subject": subject,
                "body": body,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.callback(email_data)
        except Exception as e:
            print(f"Critical error processing email from {self.email_addr}: {e}")

class AccountManager:
    def __init__(self, data_file="accounts.json"):
        self.data_file = data_file
        self.accounts = self._load_accounts()

    def _load_accounts(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r") as f:
                return json.load(f)
        return []

    def save_accounts(self):
        with open(self.data_file, "w") as f:
            json.dump(self.accounts, f, indent=4)

    def add_account(self, email_addr, app_password):
        if any(acc["email"] == email_addr for acc in self.accounts):
            return False
        self.accounts.append({"email": email_addr, "password": app_password})
        self.save_accounts()
        return True

    def remove_account(self, email_addr):
        self.accounts = [acc for acc in self.accounts if acc["email"] != email_addr]
        self.save_accounts()
