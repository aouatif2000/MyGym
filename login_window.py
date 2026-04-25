from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from styles import LOGIN_STYLESHEET, PRIMARY, TEXT_MUTED, SIDEBAR_BG, SECONDARY, ACCENT
from database import authenticate


class LoginWindow(QWidget):
    login_success = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MyGym Dashboard - Login")
        self.setMinimumSize(900, 600)
        self.setStyleSheet(LOGIN_STYLESHEET)
        self._build_ui()

    def _build_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Left branding panel
        left = QWidget()
        left.setStyleSheet(f"background-color: {SIDEBAR_BG};")
        left_layout = QVBoxLayout(left)
        left_layout.setAlignment(Qt.AlignCenter)
        left_layout.setSpacing(14)

        badge = QLabel("MG")
        badge.setAlignment(Qt.AlignCenter)
        badge.setFixedSize(80, 80)
        badge.setStyleSheet(
            f"background-color: rgba(6,182,212,0.18); color: {ACCENT}; "
            "border-radius: 16px; font-size: 30px; font-weight: bold;"
        )
        left_layout.addWidget(badge)

        brand = QLabel("MyGym")
        brand.setAlignment(Qt.AlignCenter)
        brand.setStyleSheet("color: white; font-size: 34px; font-weight: bold; "
                            "letter-spacing: 1px; background: transparent;")
        left_layout.addWidget(brand)

        tagline = QLabel("Smart Gym Management\nDashboard")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setStyleSheet("color: #7A9CC0; font-size: 14px; background: transparent; line-height: 1.6;")
        left_layout.addWidget(tagline)

        outer.addWidget(left, 1)

        # Right login card
        right = QWidget()
        right.setStyleSheet("background-color: #F4F6FB;")
        right_layout = QVBoxLayout(right)
        right_layout.setAlignment(Qt.AlignCenter)

        card = QWidget()
        card.setObjectName("login_card")
        card.setFixedWidth(400)
        card.setStyleSheet("background-color: white; border-radius: 16px; padding: 10px;")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(16)
        card_layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("Welcome Back")
        title.setObjectName("login_title")
        title.setStyleSheet("color: #1F3864; font-size: 24px; font-weight: bold;")
        card_layout.addWidget(title)

        sub = QLabel("Sign in to your MyGym account")
        sub.setObjectName("login_sub")
        sub.setStyleSheet("color: #6B7280; font-size: 13px;")
        card_layout.addWidget(sub)

        card_layout.addSpacing(10)

        user_label = QLabel("Username")
        user_label.setObjectName("field_label")
        user_label.setStyleSheet("color: #1A1A2E; font-size: 13px; font-weight: bold;")
        card_layout.addWidget(user_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setFixedHeight(44)
        card_layout.addWidget(self.username_input)

        pass_label = QLabel("Password")
        pass_label.setObjectName("field_label")
        pass_label.setStyleSheet("color: #1A1A2E; font-size: 13px; font-weight: bold;")
        card_layout.addWidget(pass_label)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(44)
        self.password_input.returnPressed.connect(self._do_login)
        card_layout.addWidget(self.password_input)

        self.error_label = QLabel("")
        self.error_label.setObjectName("error_label")
        self.error_label.setStyleSheet("color: #EF4444; font-size: 12px;")
        self.error_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(self.error_label)

        login_btn = QPushButton("Sign In")
        login_btn.setObjectName("login_btn")
        login_btn.setFixedHeight(48)
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.setStyleSheet("""
            QPushButton { background-color: #4F46E5; color: white; border: none;
                          border-radius: 8px; font-size: 15px; font-weight: bold; }
            QPushButton:hover { background-color: #4338CA; }
            QPushButton:pressed { background-color: #06B6D4; }
        """)
        login_btn.clicked.connect(self._do_login)
        card_layout.addWidget(login_btn)

        card_layout.addSpacing(10)

        hint = QLabel("Demo \u2014 owner / owner123\nManager \u2014 manager_local1 / manager123")
        hint.setObjectName("hint_label")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        card_layout.addWidget(hint)

        right_layout.addWidget(card)
        outer.addWidget(right, 1)

    def _do_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            self.error_label.setText("Please enter your username and password.")
            return
        user = authenticate(username, password)
        if user:
            self.error_label.setText("")
            self.login_success.emit(user)
        else:
            self.error_label.setText("Incorrect username or password.")
            self.password_input.clear()
