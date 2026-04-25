from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QScrollArea, QFrame, QSizePolicy, QComboBox)
from PyQt5.QtCore import Qt
from components import KPICard, BarChartWidget, LineChartWidget, StyledTable
from database import get_kpis, get_monthly_new_members, get_location_comparison, get_locations
from styles import PRIMARY, SECONDARY, ACCENT, SUCCESS, WARNING, DANGER, TEXT_MUTED, PURPLE


class DashboardPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.is_owner = user["role"] == "owner"
        self.current_location_id = user.get("location_id")
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        self.setStyleSheet("background-color: #F1F5F9;")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(20)

        # Header
        header = QHBoxLayout()
        title = QLabel("Dashboard Overview")
        title.setStyleSheet(f"color: {PRIMARY}; font-size: 22px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        if self.is_owner:
            self.loc_combo = QComboBox()
            self.loc_combo.setFixedWidth(220)
            self.loc_combo.addItem("All Locations", None)
            for loc_id, loc_name in get_locations():
                self.loc_combo.addItem(loc_name, loc_id)
            self.loc_combo.currentIndexChanged.connect(self._on_location_changed)
            header.addWidget(QLabel("Filter by location:"))
            header.addWidget(self.loc_combo)

        outer.addLayout(header)

        # Role badge
        role_text = "Owner - Global View" if self.is_owner else f"Manager - {self._get_location_name()}"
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

    def _get_location_name(self):
        if not self.current_location_id:
            return "All Locations"
        for loc_id, name in get_locations():
            if loc_id == self.current_location_id:
                return name
        return "Unknown"

    def _on_location_changed(self, index):
        self.current_location_id = self.loc_combo.currentData()
        self._load_data()

    def _clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _load_data(self):
        self._clear_content()
        loc_id = self.current_location_id
        kpis = get_kpis(loc_id)

        # KPI Cards row
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(16)

        cards = [
            ("Active Members",  kpis["active_members"], "Total enrolled",         PRIMARY,    ""),
            ("New Members",     kpis["new_members"],    "Last 30 days",           SECONDARY,  ""),
            ("Leads Contacted", kpis["total_leads"],    "All time",               PURPLE,    ""),
            ("Conversion Rate", f"{kpis['conversion_rate']}%", "Lead to member",  SUCCESS,    ""),
            ("Referrals",       kpis["referrals"],      "Member-brought members", WARNING,    ""),
        ]
        for title, val, sub, color, icon in cards:
            card = KPICard(title, val, sub, color, icon)
            kpi_row.addWidget(card)

        self.content_layout.addLayout(kpi_row)

        # Charts row
        charts_row = QHBoxLayout()
        charts_row.setSpacing(16)

        monthly = get_monthly_new_members(loc_id)
        if monthly:
            months = [r[0][5:] for r in monthly]
            counts = [r[1] for r in monthly]
            line = LineChartWidget("New Members (Last 6 Months)", months, counts)
            charts_row.addWidget(line)

        if self.is_owner and not loc_id:
            comp = get_location_comparison()
            if comp:
                loc_names = [r[0] for r in comp]
                loc_counts = [r[1] for r in comp]
                bar = BarChartWidget("Active Members by Location", loc_names, loc_counts)
                charts_row.addWidget(bar)

        self.content_layout.addLayout(charts_row)

        # Leads table
        section = QLabel("Recent Leads")
        section.setStyleSheet(f"color: {PRIMARY}; font-size: 16px; font-weight: bold; margin-top: 8px;")
        self.content_layout.addWidget(section)

        from database import get_leads_table
        leads = get_leads_table(loc_id)[:8]
        table = StyledTable(["Name", "Location", "Date", "Status", "Source"])
        table.setFixedHeight(280)
        status_colors = {
            "converted": SUCCESS,
            "contacted": SECONDARY,
            "lost": DANGER,
            "follow-up": WARNING
        }
        table.load_data(leads, status_col=3, status_colors=status_colors)
        self.content_layout.addWidget(table)
        self.content_layout.addStretch()
