import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, 
                             QPushButton, QLabel, QListWidget, QTextEdit, 
                             QLineEdit, QDialog, QFormLayout, QMessageBox, QHBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from services import GmailMonitor, AccountManager
from notifications import GrokService, TelegramService
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class UpdateSignal(QObject):
    log_signal = pyqtSignal(str)
    account_signal = pyqtSignal()

class AddAccountDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Gmail Account")
        layout = QFormLayout(self)

        self.email_input = QLineEdit()
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        layout.addRow("Gmail Address:", self.email_input)
        layout.addRow("App Password:", self.pass_input)

        buttons = QHBoxLayout()
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.accept)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        buttons.addWidget(self.add_btn)
        buttons.addWidget(self.cancel_btn)
        layout.addRow(buttons)

    def get_data(self):
        return self.email_input.text(), self.pass_input.text()

class LeemailApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Leemail v2 - Gmail Summarizer")
        self.setMinimumSize(900, 700)
        
        self.account_manager = AccountManager()
        self.grok = GrokService()
        self.telegram = TelegramService()
        self.monitors = {}
        self.signals = UpdateSignal()
        
        self.signals.log_signal.connect(self.add_log)
        self.signals.account_signal.connect(self.refresh_accounts)
        
        self.init_ui()
        self.refresh_accounts()
        self.start_all_monitors()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Left Panel: Accounts
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        title = QLabel("Accounts")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        left_layout.addWidget(title)

        self.account_list = QListWidget()
        left_layout.addWidget(self.account_list)

        btn_layout = QHBoxLayout()
        self.add_account_btn = QPushButton("Add Account")
        self.add_account_btn.clicked.connect(self.show_add_account)
        self.start_account_btn = QPushButton("Start/Restart")
        self.start_account_btn.clicked.connect(self.start_selected_account)
        self.remove_account_btn = QPushButton("Remove")
        self.remove_account_btn.clicked.connect(self.remove_selected_account)
        
        btn_layout.addWidget(self.add_account_btn)
        btn_layout.addWidget(self.start_account_btn)
        btn_layout.addWidget(self.remove_account_btn)
        left_layout.addLayout(btn_layout)
        
        main_layout.addWidget(left_panel, 1)

        # Right Panel: Logs & Settings
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        log_title = QLabel("Activity & Summaries")
        log_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(log_title)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; font-family: Consolas;")
        right_layout.addWidget(self.log_view)

        main_layout.addWidget(right_panel, 2)

        self.statusBar().showMessage("Ready")

    def show_add_account(self):
        dialog = AddAccountDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            email, password = dialog.get_data()
            if email and password:
                if self.account_manager.add_account(email, password):
                    self.refresh_accounts()
                    self.start_monitor(email, password)
                    self.add_log(f"Account added: {email}")
                else:
                    QMessageBox.warning(self, "Error", "Account already exists.")

    def remove_selected_account(self):
        current_item = self.account_list.currentItem()
        if current_item:
            email = current_item.text().split(" [")[0]
            self.account_manager.remove_account(email)
            if email in self.monitors:
                self.monitors[email].stop()
                del self.monitors[email]
            self.signals.account_signal.emit()
            self.add_log(f"Account removed: {email}")

    def start_selected_account(self):
        current_item = self.account_list.currentItem()
        if current_item:
            email = current_item.text().split(" [")[0]
            # Find password
            acc = next((a for a in self.account_manager.accounts if a["email"] == email), None)
            if acc:
                self.start_monitor(email, acc["password"])
                self.add_log(f"Manual start triggered for {email}")
                self.signals.account_signal.emit()

    def refresh_accounts(self):
        self.account_list.clear()
        for acc in self.account_manager.accounts:
            email_addr = acc["email"]
            is_running = email_addr in self.monitors and self.monitors[email_addr].running
            status = "🟢 Running" if is_running else "🔴 Stopped"
            self.account_list.addItem(f"{email_addr} [{status}]")

    def start_all_monitors(self):
        for acc in self.account_manager.accounts:
            self.start_monitor(acc["email"], acc["password"])
        self.signals.account_signal.emit()

    def start_monitor(self, email, password):
        if email in self.monitors:
            self.monitors[email].stop()
        
        monitor = GmailMonitor(email, password, self.on_new_email)
        self.monitors[email] = monitor
        monitor.start()
        self.add_log(f"Monitoring started for {email}")

    def on_new_email(self, data):
        if "error" in data:
            self.signals.log_signal.emit(f"ERROR: {data['error']}")
            return

        acc = data["account"]
        subj = data["subject"]
        sender = data["from"]
        body = data["body"]
        
        self.signals.log_signal.emit(f"New mail in {acc} from {sender}: {subj}")
        
        # Summarize with Grok
        summary = self.grok.summarize(body)
        self.signals.log_signal.emit(f"SUMMARY: {summary}")
        
        # Send to Telegram
        full_msg = f"*Nuevo correo en {acc}*\n*De:* {sender}\n*Asunto:* {subj}\n\n*Resumen:* \n{summary}"
        if self.telegram.send_message(full_msg):
            self.signals.log_signal.emit("SUCCESS: Summary sent to Telegram.")
        else:
            self.signals.log_signal.emit("FAILED: Could not send to Telegram.")

    def add_log(self, text):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_view.append(f"[{timestamp}] {text}")
        self.refresh_accounts() # Update status display

if __name__ == "__main__":
    from datetime import datetime
    app = QApplication(sys.argv)
    
    # Modern Dark Theme
    app.setStyle("Fusion")
    window = LeemailApp()
    window.show()
    sys.exit(app.exec())
