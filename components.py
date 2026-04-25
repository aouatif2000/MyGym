from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFrame, QSizePolicy, QTableWidget, QTableWidgetItem,
                             QHeaderView, QAbstractItemView, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath, QPalette
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from styles import PRIMARY, SECONDARY, ACCENT, SUCCESS, WARNING, TEXT_MUTED, TEXT_DARK, BG, BORDER


def _apply_shadow(widget, blur=18, offset_y=4, alpha=22):
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, offset_y)
    shadow.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(shadow)


class KPICard(QWidget):
    def __init__(self, title, value, subtitle="", color=PRIMARY, icon=""):
        super().__init__()
        self._accent = QColor(color)

        # White palette so child labels inherit a proper white background on erase.
        # No stylesheet border-radius on this widget — that creates a Qt clip mask
        # which corrupts child rendering on every repaint (visible when switching pages).
        pal = self.palette()
        pal.setColor(QPalette.Window, QColor("#FFFFFF"))
        self.setPalette(pal)
        self.setAutoFillBackground(True)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(120)
        _apply_shadow(self)

        # Flat layout — labels sit directly in the card, top margin clears the accent strip
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 12)
        layout.setSpacing(3)

        title_label = QLabel(title.upper())
        title_label.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 10px; font-weight: bold; letter-spacing: 1.5px;"
        )
        layout.addWidget(title_label)

        val_label = QLabel(str(value))
        val_label.setStyleSheet(f"color: {color}; font-size: 26px; font-weight: bold;")
        layout.addWidget(val_label)

        if subtitle:
            sub_label = QLabel(subtitle)
            sub_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px;")
            layout.addWidget(sub_label)

        layout.addStretch()

    def paintEvent(self, event):
        # 1. super() fills the full rect with white (from palette + autoFillBackground)
        super().paintEvent(event)
        # 2. We overdraw the rounded white card + accent strip using QPainter,
        #    which has NO clip-mask side-effects on child widgets.
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        card = QPainterPath()
        card.addRoundedRect(r, 10.0, 10.0)
        painter.fillPath(card, QColor("#FFFFFF"))
        # Accent strip: top 4px of the rounded card
        clip = QPainterPath()
        clip.addRect(QRectF(r.x(), r.y(), r.width(), 4.0))
        painter.fillPath(card.intersected(clip), self._accent)
        painter.end()


class BarChartWidget(QWidget):
    def __init__(self, title, labels, values, color=SECONDARY):
        super().__init__()
        self.setStyleSheet("background-color: white; border-radius: 10px;")
        _apply_shadow(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        t = QLabel(title)
        t.setStyleSheet(f"color: {PRIMARY}; font-size: 14px; font-weight: bold; letter-spacing: 0.3px;")
        layout.addWidget(t)

        fig = Figure(figsize=(5, 2.8), facecolor='white')
        ax = fig.add_subplot(111)
        bars = ax.bar(labels, values, color=color, width=0.5, zorder=3, edgecolor='none', alpha=0.85)
        ax.set_facecolor('#F8FAFC')
        ax.grid(axis='y', linestyle='--', alpha=0.4, zorder=0, color='#CBD5E1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#E2E8F0')
        ax.spines['bottom'].set_color('#E2E8F0')
        ax.tick_params(axis='x', labelsize=9, rotation=15, colors='#64748B')
        ax.tick_params(axis='y', labelsize=9, colors='#64748B')
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                    str(val), ha='center', va='bottom', fontsize=9, fontweight='bold', color=PRIMARY)
        fig.tight_layout()

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        # Interactive hover tooltip
        annot = ax.annotate(
            "", xy=(0, 0), xytext=(0, 14), textcoords="offset points",
            ha='center', va='bottom',
            bbox=dict(boxstyle="round,pad=0.45", fc=PRIMARY, ec="none"),
            fontsize=10, color='white', fontweight='bold'
        )
        annot.set_visible(False)

        def on_hover(event):
            if event.inaxes == ax:
                for i, bar in enumerate(bars):
                    contained, _ = bar.contains(event)
                    if contained:
                        annot.xy = (bar.get_x() + bar.get_width() / 2, bar.get_height())
                        annot.set_text(f"{labels[i]}  •  {values[i]}")
                        annot.set_visible(True)
                        canvas.draw_idle()
                        return
            if annot.get_visible():
                annot.set_visible(False)
                canvas.draw_idle()

        canvas.mpl_connect("motion_notify_event", on_hover)


class LineChartWidget(QWidget):
    def __init__(self, title, labels, values, color=ACCENT):
        super().__init__()
        self.setStyleSheet("background-color: white; border-radius: 10px;")
        _apply_shadow(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        t = QLabel(title)
        t.setStyleSheet(f"color: {PRIMARY}; font-size: 14px; font-weight: bold; letter-spacing: 0.3px;")
        layout.addWidget(t)

        fig = Figure(figsize=(5, 2.8), facecolor='white')
        ax = fig.add_subplot(111)
        x_idx = list(range(len(labels)))
        ax.plot(x_idx, values, color=color, linewidth=2.5, marker='o', markersize=6,
                zorder=3, markerfacecolor='white', markeredgecolor=color, markeredgewidth=2)
        ax.fill_between(x_idx, values, alpha=0.08, color=color)
        ax.set_xticks(x_idx)
        ax.set_xticklabels(labels, fontsize=9, rotation=15, color='#64748B')
        ax.set_facecolor('#F8FAFC')
        ax.grid(axis='y', linestyle='--', alpha=0.4, zorder=0, color='#CBD5E1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#E2E8F0')
        ax.spines['bottom'].set_color('#E2E8F0')
        ax.tick_params(axis='y', labelsize=9, colors='#64748B')
        fig.tight_layout()

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        # Interactive hover: dot + annotation
        np_x = np.array(x_idx, dtype=float)
        np_y = np.array(values, dtype=float)

        annot = ax.annotate(
            "", xy=(0, 0), xytext=(14, 14), textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.45", fc=PRIMARY, ec="none"),
            fontsize=10, color='white', fontweight='bold'
        )
        annot.set_visible(False)
        dot, = ax.plot([], [], 'o', color=color, markersize=9, zorder=6,
                       markerfacecolor=color, markeredgecolor='white', markeredgewidth=2)

        def on_hover(event):
            if event.inaxes == ax and event.xdata is not None and len(np_x) > 0:
                dists = np.abs(np_x - event.xdata)
                idx = int(np.argmin(dists))
                if dists[idx] < 0.5:
                    annot.xy = (np_x[idx], np_y[idx])
                    annot.set_text(f"{labels[idx]}  \u2022  {int(values[idx])}")
                    annot.set_visible(True)
                    dot.set_data([np_x[idx]], [np_y[idx]])
                    canvas.draw_idle()
                    return
            if annot.get_visible():
                annot.set_visible(False)
                dot.set_data([], [])
                canvas.draw_idle()

        canvas.mpl_connect("motion_notify_event", on_hover)


class StyledTable(QTableWidget):
    def __init__(self, headers):
        super().__init__()
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)
        self.setStyleSheet(f"""
            QTableWidget {{
                background-color: white; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 13px; gridline-color: #F1F5F9;
            }}
            QTableWidget::item {{ padding: 10px 8px; color: #0F172A; }}
            QTableWidget::item:alternate {{ background-color: #F8FAFC; }}
            QTableWidget::item:selected {{ background-color: #4F46E5; color: white; }}
            QHeaderView::section {{
                background-color: #1E293B; color: white; padding: 10px;
                font-weight: bold; font-size: 11px; border: none; letter-spacing: 0.5px;
            }}
        """)

    def load_data(self, rows, status_col=None, status_colors=None):
        self.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                item = QTableWidgetItem(str(val) if val else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if status_col is not None and c == status_col and status_colors:
                    color = status_colors.get(str(val), "#6B7280")
                    item.setForeground(QColor(color))
                    font = QFont()
                    font.setBold(True)
                    item.setFont(font)
                self.setItem(r, c, item)
        self.resizeRowsToContents()
