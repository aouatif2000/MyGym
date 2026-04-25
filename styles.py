from PyQt5.QtGui import QColor, QFont, QPalette
from PyQt5.QtCore import Qt

# === Color Palette ===
PRIMARY      = "#1E293B"   # Slate-800
SECONDARY    = "#4F46E5"   # Indigo-600  (distinctive accent)
ACCENT       = "#06B6D4"   # Cyan-500
BG           = "#F1F5F9"   # Slate-100
WHITE        = "#FFFFFF"
CARD_BG      = "#FFFFFF"
TEXT_DARK    = "#0F172A"   # Slate-900
TEXT_MUTED   = "#64748B"   # Slate-500
SUCCESS      = "#10B981"
WARNING      = "#F59E0B"
DANGER       = "#EF4444"
SIDEBAR_BG   = "#0F172A"   # Slate-900 (near-black — premium look)
SIDEBAR_TEXT = "#94A3B8"   # Slate-400
SIDEBAR_HOVER= "#1E293B"   # Slate-800
BORDER       = "#E2E8F0"   # Slate-200
PURPLE       = "#8B5CF6"   # Violet-500

STYLESHEET = f"""
QMainWindow, QWidget#central {{
    background-color: {BG};
}}
QWidget#sidebar {{
    background-color: {SIDEBAR_BG};
}}
QLabel#logo {{
    color: white;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 1px;
}}
QPushButton#nav_btn {{
    background-color: transparent;
    color: {SIDEBAR_TEXT};
    border: none;
    text-align: left;
    padding: 13px 24px;
    font-size: 13px;
    border-radius: 0px;
    letter-spacing: 0.4px;
}}
QPushButton#nav_btn:hover {{
    background-color: {SIDEBAR_HOVER};
    color: white;
}}
QPushButton#nav_btn:checked {{
    background-color: {SIDEBAR_HOVER};
    color: white;
    border-left: 3px solid {ACCENT};
    font-weight: bold;
}}
QWidget#card {{
    background-color: {CARD_BG};
    border-radius: 10px;
    border: 1px solid {BORDER};
}}
QLabel#card_title {{
    color: {TEXT_MUTED};
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
}}
QLabel#card_value {{
    color: {TEXT_DARK};
    font-size: 28px;
    font-weight: bold;
}}
QLabel#card_sub {{
    color: {TEXT_MUTED};
    font-size: 11px;
}}
QLabel#section_title {{
    color: {PRIMARY};
    font-size: 16px;
    font-weight: bold;
}}
QLabel#page_title {{
    color: {PRIMARY};
    font-size: 22px;
    font-weight: bold;
    letter-spacing: 0.5px;
}}
QTableWidget {{
    background-color: white;
    border: 1px solid {BORDER};
    border-radius: 8px;
    gridline-color: #F1F5F9;
    font-size: 13px;
}}
QTableWidget::item {{
    padding: 10px 8px;
    color: {TEXT_DARK};
}}
QTableWidget::item:selected {{
    background-color: {SECONDARY};
    color: white;
}}
QHeaderView::section {{
    background-color: {PRIMARY};
    color: white;
    padding: 10px;
    font-weight: bold;
    font-size: 11px;
    border: none;
    letter-spacing: 0.5px;
}}
QPushButton#primary_btn {{
    background-color: {SECONDARY};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: bold;
}}
QPushButton#primary_btn:hover {{
    background-color: {PRIMARY};
}}
QComboBox {{
    background-color: white;
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 13px;
    color: {TEXT_DARK};
    selection-background-color: {SECONDARY};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: white;
    border: 1px solid {BORDER};
    border-radius: 6px;
    selection-background-color: {SECONDARY};
    selection-color: white;
    outline: none;
    font-size: 13px;
}}
QScrollBar:vertical {{
    background: {BG};
    width: 7px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: #CBD5E1;
    border-radius: 4px;
    min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{
    background: {TEXT_MUTED};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""

LOGIN_STYLESHEET = f"""
QWidget {{
    background-color: {SIDEBAR_BG};
    font-family: 'Segoe UI', Arial;
}}
QWidget#login_card {{
    background-color: white;
    border-radius: 16px;
}}
QLabel#login_title {{
    color: {PRIMARY};
    font-size: 26px;
    font-weight: bold;
    letter-spacing: 0.5px;
}}
QLabel#login_sub {{
    color: {TEXT_MUTED};
    font-size: 13px;
}}
QLabel#field_label {{
    color: {TEXT_DARK};
    font-size: 13px;
    font-weight: bold;
}}
QLineEdit {{
    background-color: {BG};
    border: 1.5px solid {BORDER};
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 14px;
    color: {TEXT_DARK};
}}
QLineEdit:focus {{
    border-color: {SECONDARY};
    background-color: white;
}}
QPushButton#login_btn {{
    background-color: {PRIMARY};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px;
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 0.5px;
}}
QPushButton#login_btn:hover {{
    background-color: {SECONDARY};
}}
QPushButton#login_btn:pressed {{
    background-color: {ACCENT};
}}
QLabel#error_label {{
    color: {DANGER};
    font-size: 12px;
}}
QLabel#hint_label {{
    color: {TEXT_MUTED};
    font-size: 11px;
}}
"""
