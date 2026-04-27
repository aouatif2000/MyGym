from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QStackedWidget, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from datetime import datetime
from styles import STYLESHEET, PRIMARY, SECONDARY, ACCENT, SIDEBAR_BG, WHITE, TEXT_MUTED, BORDER
from dashboard_page import DashboardPage
from sales_page import SalesKPIPage
from checkins_page import CheckinsPage


class MainWindow(QMainWindow):
    logout_signal = pyqtSignal()

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("MyGym Dashboard")
        self.setMinimumSize(1200, 720)
        self.setStyleSheet(STYLESHEET)
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self._build_sidebar()
        main_layout.addWidget(sidebar)

        # Content area
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #F4F6FB;")

        self.dashboard_page = DashboardPage(self.user)
        self.sales_page = SalesKPIPage(self.user)
        self.checkins_page = CheckinsPage(self.user)

        self.stack.addWidget(self.dashboard_page)  # index 0
        self.stack.addWidget(self.sales_page)       # index 1
        self.stack.addWidget(self.checkins_page)    # index 2

        main_layout.addWidget(self.stack)

    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(f"background-color: {SIDEBAR_BG};")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo area
        logo_widget = QWidget()
        logo_widget.setStyleSheet(f"background-color: {PRIMARY}; border-bottom: 1px solid #253F6E;")
        logo_layout = QVBoxLayout(logo_widget)
        logo_layout.setContentsMargins(20, 20, 20, 20)
        logo_layout.setSpacing(6)

        badge = QLabel("MG")
        badge.setAlignment(Qt.AlignCenter)
        badge.setFixedSize(42, 42)
        badge.setStyleSheet(
            f"background-color: rgba(6,182,212,0.20); color: {ACCENT}; border-radius: 8px; "
            "font-size: 16px; font-weight: bold;"
        )
        logo_layout.addWidget(badge)

        logo_text = QLabel("MyGym")
        logo_text.setStyleSheet("color: white; font-size: 17px; font-weight: bold; letter-spacing: 1px;")
        logo_layout.addWidget(logo_text)

        layout.addWidget(logo_widget)

        # User info
        user_info = QWidget()
        user_info.setStyleSheet("background-color: #060F1E; padding: 12px;")
        user_layout = QVBoxLayout(user_info)
        user_layout.setContentsMargins(16, 12, 16, 12)
        user_layout.setSpacing(2)

        uname = QLabel(self.user["username"])
        uname.setStyleSheet("color: white; font-size: 13px; font-weight: bold;")
        user_layout.addWidget(uname)

        role_text = "Owner" if self.user["role"] == "owner" else "Location Manager"
        role_label = QLabel(role_text)
        role_label.setStyleSheet("color: #64748B; font-size: 11px;")
        user_layout.addWidget(role_label)

        layout.addWidget(user_info)

        # Separator
        sep = QLabel("MENU")
        sep.setStyleSheet("color: #1E293B; font-size: 10px; font-weight: bold; "
                          "letter-spacing: 1px; padding: 12px 20px 4px 20px;")
        layout.addWidget(sep)

        # Nav buttons
        self.nav_buttons = []
        nav_items = [
            ("Dashboard",      0),
            ("Sales & KPIs",   1),
            ("Check-ins",      2),
        ]

        for label, index in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("nav_btn")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(48)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent; color: #A8BEDB;
                    border: none; text-align: left; padding: 0px 24px;
                    font-size: 13px; letter-spacing: 0.3px;
                }}
                QPushButton:hover {{ background-color: #253F6E; color: white; }}
                QPushButton:checked {{ background-color: #253F6E; color: white;
                                       border-left: 3px solid {ACCENT}; font-weight: bold; }}
            """)
            btn.clicked.connect(lambda checked, i=index: self._switch_page(i))
            self.nav_buttons.append(btn)
            layout.addWidget(btn)

        self.nav_buttons[0].setChecked(True)

        layout.addStretch()

        # Footer — date
        footer_date = QLabel(datetime.now().strftime("%b %d, %Y"))
        footer_date.setStyleSheet("color: #334155; font-size: 10px; padding: 0px 24px 16px 24px;")
        layout.addWidget(footer_date)

        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("color: #253F6E;")
        layout.addWidget(sep2)

        # Sign out
        logout_btn = QPushButton("Sign Out")
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setFixedHeight(46)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent; color: #EF8080;
                border: none; text-align: left; padding: 0px 24px;
                font-size: 13px; letter-spacing: 0.3px;
            }}
            QPushButton:hover {{ background-color: #2D1515; color: #FF6B6B; }}
        """)
        logout_btn.clicked.connect(self.logout_signal.emit)
        layout.addWidget(logout_btn)

        return sidebar

    def _switch_page(self, index):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        self.stack.setCurrentIndex(index)
