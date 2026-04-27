from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QScrollArea, QFrame, QSizePolicy, QComboBox,
                             QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QColor, QPainter, QPainterPath, QPalette
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.colors import LinearSegmentedColormap

from components import KPICard, LineChartWidget, _apply_shadow
from database import (get_locations, get_peak_hours, get_checkins_heatmap,
                      get_bottleneck_slots, get_daily_traffic,
                      get_daily_traffic_per_location)
from styles import PRIMARY, SECONDARY, ACCENT, SUCCESS, WARNING, DANGER, TEXT_MUTED

_DAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ── Heatmap widget ────────────────────────────────────────────────────────────

class HeatmapWidget(QWidget):
    """7×24 check-in heatmap with hover tooltip."""

    def __init__(self, title, matrix):
        super().__init__()
        self.setStyleSheet("background-color: white; border-radius: 10px;")
        _apply_shadow(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        t = QLabel(title)
        t.setStyleSheet(f"color: {PRIMARY}; font-size: 14px; font-weight: bold; letter-spacing: 0.3px;")
        layout.addWidget(t)

        data = np.array(matrix, dtype=float)  # shape (7, 24)

        fig = Figure(figsize=(10, 2.8), facecolor='white')
        ax = fig.add_subplot(111)

        # Custom colormap: white → SECONDARY (indigo)
        cmap = LinearSegmentedColormap.from_list(
            "checkin", ["#EEF2FF", SECONDARY], N=256
        )
        im = ax.imshow(data, aspect='auto', cmap=cmap,
                       vmin=0, vmax=max(data.max(), 1))

        ax.set_yticks(range(7))
        ax.set_yticklabels(_DAY_LABELS, fontsize=9, color='#64748B')
        ax.set_xticks(range(0, 24, 2))
        ax.set_xticklabels([f"{h:02d}h" for h in range(0, 24, 2)],
                           fontsize=8, color='#64748B', rotation=45)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        fig.tight_layout(pad=0.5)

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        # Hover tooltip
        annot = ax.annotate(
            "", xy=(0, 0), xytext=(10, 10), textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.5", fc=PRIMARY, ec="none"),
            fontsize=10, color='white', fontweight='bold'
        )
        annot.set_visible(False)

        def on_hover(event):
            if event.inaxes == ax and event.xdata is not None and event.ydata is not None:
                h = int(round(event.xdata))
                d = int(round(event.ydata))
                if 0 <= h < 24 and 0 <= d < 7:
                    count = int(data[d, h])
                    annot.xy = (event.xdata, event.ydata)
                    annot.set_text(f"{_DAY_LABELS[d]}  {h:02d}h  •  {count} check-ins")
                    annot.set_visible(True)
                    canvas.draw_idle()
                    return
            if annot.get_visible():
                annot.set_visible(False)
                canvas.draw_idle()

        canvas.mpl_connect("motion_notify_event", on_hover)


# ── Multi-line traffic chart ──────────────────────────────────────────────────

class MultiLineChartWidget(QWidget):
    """Daily traffic line chart with one line per location (owner view)."""

    def __init__(self, title, series):
        """
        series: dict {label: [(date_str, count), ...]}
        """
        super().__init__()
        self.setStyleSheet("background-color: white; border-radius: 10px;")
        _apply_shadow(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        t = QLabel(title)
        t.setStyleSheet(f"color: {PRIMARY}; font-size: 14px; font-weight: bold; letter-spacing: 0.3px;")
        layout.addWidget(t)

        fig = Figure(figsize=(10, 2.8), facecolor='white')
        ax = fig.add_subplot(111)

        palette = [ACCENT, SECONDARY, WARNING, SUCCESS, DANGER]

        # Build a unified date axis from all series
        all_dates = sorted({d for pts in series.values() for d, _ in pts})
        if not all_dates:
            canvas = FigureCanvas(fig)
            layout.addWidget(canvas)
            return

        x_idx = list(range(len(all_dates)))
        date_to_idx = {d: i for i, d in enumerate(all_dates)}

        lines_data = []
        for i, (label, pts) in enumerate(series.items()):
            date_map = {d: cnt for d, cnt in pts}
            y = [date_map.get(d, 0) for d in all_dates]
            color = palette[i % len(palette)]
            line, = ax.plot(x_idx, y, color=color, linewidth=2, marker='o',
                            markersize=4, label=label, zorder=3,
                            markerfacecolor='white', markeredgecolor=color, markeredgewidth=1.5)
            ax.fill_between(x_idx, y, alpha=0.06, color=color)
            lines_data.append((label, np.array(x_idx, dtype=float), np.array(y, dtype=float), color))

        # X-tick every ~5 days
        step = max(1, len(all_dates) // 6)
        ax.set_xticks(x_idx[::step])
        ax.set_xticklabels([all_dates[i][5:] for i in x_idx[::step]],
                           fontsize=8, rotation=30, color='#64748B')
        ax.set_facecolor('#F8FAFC')
        ax.grid(axis='y', linestyle='--', alpha=0.4, zorder=0, color='#CBD5E1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#E2E8F0')
        ax.spines['bottom'].set_color('#E2E8F0')
        ax.tick_params(axis='y', labelsize=9, colors='#64748B')
        if len(series) > 1:
            ax.legend(fontsize=9, frameon=False, labelcolor='#475569')
        fig.tight_layout()

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        # Hover tooltip
        annot = ax.annotate(
            "", xy=(0, 0), xytext=(12, 12), textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.45", fc=PRIMARY, ec="none"),
            fontsize=10, color='white', fontweight='bold'
        )
        annot.set_visible(False)

        def on_hover(event):
            if event.inaxes == ax and event.xdata is not None:
                for label, xs, ys, color in lines_data:
                    dists = np.abs(xs - event.xdata)
                    idx = int(np.argmin(dists))
                    if dists[idx] < 0.5:
                        annot.xy = (xs[idx], ys[idx])
                        annot.set_text(f"{label}  •  {all_dates[idx][5:]}  •  {int(ys[idx])}")
                        annot.set_visible(True)
                        canvas.draw_idle()
                        return
            if annot.get_visible():
                annot.set_visible(False)
                canvas.draw_idle()

        canvas.mpl_connect("motion_notify_event", on_hover)


# ── Insights panel ────────────────────────────────────────────────────────────

class InsightsPanel(QFrame):
    """Styled read-only scheduling insights block."""

    def __init__(self):
        super().__init__()
        self.setObjectName("insights_panel")
        self.setStyleSheet(
            "QFrame#insights_panel { background-color: white; border-radius: 10px; }"
        )
        _apply_shadow(self)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(20, 16, 20, 16)
        self._layout.setSpacing(12)

        title = QLabel("Scheduling Insights")
        title.setStyleSheet(f"color: {PRIMARY}; font-size: 14px; font-weight: bold;")
        self._layout.addWidget(title)

        self._body = QLabel("Loading…")
        self._body.setWordWrap(True)
        self._body.setStyleSheet(f"color: #334155; font-size: 12px; line-height: 1.6;")
        self._body.setTextFormat(Qt.RichText)
        self._layout.addWidget(self._body)

    def update_insights(self, bottlenecks, peak_hours, location_name="the gym"):
        if not bottlenecks and not peak_hours:
            self._body.setText("No data available yet.")
            return

        # Determine top morning / lunch / evening peaks
        hour_counts = {h: cnt for h, cnt in peak_hours}

        morning = [(h, hour_counts.get(h, 0)) for h in range(7, 10)]
        lunch   = [(h, hour_counts.get(h, 0)) for h in range(12, 15)]
        evening = [(h, hour_counts.get(h, 0)) for h in range(17, 21)]

        def fmt_peak(slots):
            slots = [s for s in slots if s[1] > 0]
            if not slots:
                return "–"
            h_start = min(s[0] for s in slots)
            h_end   = max(s[0] for s in slots) + 1
            return f"{h_start:02d}h–{h_end:02d}h"

        morning_str = fmt_peak(morning)
        lunch_str   = fmt_peak(lunch)
        evening_str = fmt_peak(evening)

        # Bottleneck days
        bottleneck_days = sorted({s[0] for s in bottlenecks})
        days_str = ", ".join(bottleneck_days) if bottleneck_days else "–"

        bullet = "&#9679;"  # •
        color  = SECONDARY

        html = f"""
<table cellspacing="0" cellpadding="0" width="100%">
<tr><td style="padding: 4px 0;">
  <span style="color:{color}; font-size:14px;">{bullet}</span>&nbsp;
  <b>Staff scheduling</b> — Recommended shift reinforcement at <b>{location_name}</b>:<br>
  &nbsp;&nbsp;&nbsp;Morning peak: <b>{morning_str}</b> &nbsp;|&nbsp;
  Lunch peak: <b>{lunch_str}</b> &nbsp;|&nbsp;
  Evening peak: <b>{evening_str}</b>
</td></tr>
<tr><td style="padding: 4px 0;">
  <span style="color:{color}; font-size:14px;">{bullet}</span>&nbsp;
  <b>Trainer availability</b> — High trainer demand slots:<br>
  &nbsp;&nbsp;&nbsp;Book additional trainers during <b>{morning_str}</b>
  and <b>{evening_str}</b> on <b>{days_str}</b>.
</td></tr>
<tr><td style="padding: 4px 0;">
  <span style="color:{color}; font-size:14px;">{bullet}</span>&nbsp;
  <b>HVAC / Utility</b> — Recommended ramp-up 30 min before peak slots:<br>
  &nbsp;&nbsp;&nbsp;Pre-heat/cool starting 30 min before <b>{morning_str}</b>,
  <b>{lunch_str}</b>, and <b>{evening_str}</b>.
</td></tr>
</table>
"""
        self._body.setText(html)


# ── Main page ─────────────────────────────────────────────────────────────────

class CheckinsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.is_owner = user["role"] == "owner"
        self.current_location_id = user.get("location_id")
        self._build_ui()
        self._load_data()

    # ── UI skeleton ──────────────────────────────────────────────────────────

    def _build_ui(self):
        self.setStyleSheet("background-color: #F1F5F9;")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(20)

        # Header
        header = QHBoxLayout()
        title = QLabel("Check-in Analytics")
        title.setStyleSheet(f"color: {PRIMARY}; font-size: 22px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        if self.is_owner:
            self.loc_combo = QComboBox()
            self.loc_combo.setFixedWidth(220)
            self.loc_combo.addItem("All Locations", None)
            for loc_id, loc_name in get_locations():
                self.loc_combo.addItem(loc_name, loc_id)
            filter_label = QLabel("Filter by location:")
            filter_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px;")
            header.addWidget(filter_label)
            header.addWidget(self.loc_combo)
            self.loc_combo.currentIndexChanged.connect(self._on_location_changed)

        outer.addLayout(header)

        # Role badge
        role_text = "Owner — Global View" if self.is_owner else f"Manager — {self._get_location_name()}"
        badge = QLabel(f"  {role_text}  ")
        badge.setFixedHeight(28)
        badge.setStyleSheet(f"""
            background-color: {'#EBF3FB' if self.is_owner else '#F0FDF4'};
            color: {PRIMARY if self.is_owner else SUCCESS};
            border-radius: 14px; font-size: 12px; font-weight: bold; padding: 2px 10px;
        """)
        outer.addWidget(badge, alignment=Qt.AlignLeft)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")

        self.content = QWidget()
        self.content.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setSpacing(20)
        self.content_layout.setContentsMargins(0, 0, 0, 0)

        scroll.setWidget(self.content)
        outer.addWidget(scroll)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _get_location_name(self):
        if not self.current_location_id:
            return "All Locations"
        for loc_id, name in get_locations():
            if loc_id == self.current_location_id:
                return name
        return "Unknown"

    def _on_location_changed(self, _index):
        self.current_location_id = self.loc_combo.currentData()
        self._load_data()

    def _clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ── Data loading ─────────────────────────────────────────────────────────

    def _load_data(self):
        self._clear_content()
        loc_id = self.current_location_id

        peak_hours = get_peak_hours(loc_id)
        matrix     = get_checkins_heatmap(loc_id)
        bottlenecks = get_bottleneck_slots(loc_id)
        daily      = get_daily_traffic(loc_id)

        # ── KPI row ──────────────────────────────────────────────────────────
        from datetime import date
        today_str = date.today().strftime("%Y-%m-%d")

        # Today's check-ins
        today_count = sum(cnt for d, cnt in daily if d == today_str)

        # Peak hour
        peak_hour_val = 0
        peak_hour_lbl = "–"
        if peak_hours:
            best = max(peak_hours, key=lambda x: x[1])
            if best[1] > 0:
                peak_hour_val = best[1]
                peak_hour_lbl = f"{best[0]:02d}h–{best[0]+1:02d}h"

        # Avg daily traffic (last 30 days)
        avg_daily = round(sum(cnt for _, cnt in daily) / max(len(daily), 1))

        # Busiest location (owner global view only)
        if self.is_owner and not loc_id:
            all_series = get_daily_traffic_per_location()
            busiest_name = "–"
            busiest_total = 0
            for name, pts in all_series.items():
                total = sum(c for _, c in pts)
                if total > busiest_total:
                    busiest_total = total
                    busiest_name = name
        else:
            busiest_name = self._get_location_name()

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(16)
        cards = [
            ("Today's Check-ins", today_count,    "Visits today",           SECONDARY, ""),
            ("Peak Hour",         peak_hour_lbl,  f"{peak_hour_val} visits", ACCENT,   ""),
            ("Busiest Location",  busiest_name,   "Last 30 days",            WARNING,  ""),
            ("Avg Daily Traffic", avg_daily,      "Last 30 days / day",      SUCCESS,  ""),
        ]
        for card_title, val, sub, color, icon in cards:
            card = KPICard(card_title, val, sub, color, icon)
            kpi_row.addWidget(card)
        self.content_layout.addLayout(kpi_row)

        # ── Heatmap ───────────────────────────────────────────────────────────
        heatmap_title = (
            f"Check-in Heatmap — {self._get_location_name()}"
            if loc_id else "Check-in Heatmap — All Locations"
        )
        heatmap = HeatmapWidget(heatmap_title, matrix)
        self.content_layout.addWidget(heatmap)

        # ── Daily traffic line chart ──────────────────────────────────────────
        if self.is_owner and not loc_id:
            series = get_daily_traffic_per_location()
            traffic_chart = MultiLineChartWidget("Daily Traffic — Last 30 Days (per location)", series)
        else:
            # Single line using LineChartWidget
            if daily:
                labels = [d[5:] for d, _ in daily]   # MM-DD
                values = [cnt for _, cnt in daily]
                loc_label = self._get_location_name()
                traffic_chart = LineChartWidget(
                    f"Daily Traffic — Last 30 Days ({loc_label})", labels, values
                )
            else:
                traffic_chart = QLabel("No traffic data available.")
                traffic_chart.setStyleSheet(f"color: {TEXT_MUTED};")

        self.content_layout.addWidget(traffic_chart)

        # ── Scheduling insights ───────────────────────────────────────────────
        self.insights = InsightsPanel()
        self.insights.update_insights(bottlenecks, peak_hours, self._get_location_name())
        self.content_layout.addWidget(self.insights)

        self.content_layout.addStretch()
