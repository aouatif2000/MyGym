from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QScrollArea, QFrame, QSizePolicy, QComboBox, QTabWidget)
from PyQt5.QtCore import Qt
from components import KPICard, BarChartWidget, LineChartWidget, StyledTable
from database import get_kpis, get_leads_table, get_referral_stats, get_locations
from styles import PRIMARY, SECONDARY, ACCENT, SUCCESS, WARNING, DANGER, TEXT_MUTED, PURPLE


class SalesKPIPage(QWidget):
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
        title = QLabel("Sales and KPI Tracking")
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
            header.addWidget(QLabel("Filter:"))
            header.addWidget(self.loc_combo)

        outer.addLayout(header)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{ border: none; background: transparent; }}
            QTabBar::tab {{ background: white; color: {PRIMARY}; padding: 10px 20px;
                            border-radius: 8px 8px 0 0; font-size: 13px; margin-right: 4px; }}
            QTabBar::tab:selected {{ background: {PRIMARY}; color: white; font-weight: bold; }}
        """)

        self.kpi_tab = QWidget()
        self.kpi_tab.setStyleSheet("background: transparent;")
        self.kpi_layout = QVBoxLayout(self.kpi_tab)
        self.kpi_layout.setContentsMargins(0, 16, 0, 0)
        self.kpi_layout.setSpacing(16)

        self.leads_tab = QWidget()
        self.leads_tab.setStyleSheet("background: transparent;")
        self.leads_layout = QVBoxLayout(self.leads_tab)
        self.leads_layout.setContentsMargins(0, 16, 0, 0)

        self.referrals_tab = QWidget()
        self.referrals_tab.setStyleSheet("background: transparent;")
        self.referrals_layout = QVBoxLayout(self.referrals_tab)
        self.referrals_layout.setContentsMargins(0, 16, 0, 0)

        self.tabs.addTab(self.kpi_tab,       "KPI Overview")
        self.tabs.addTab(self.leads_tab,    "Leads Pipeline")
        self.tabs.addTab(self.referrals_tab, "Referral Insights")

        outer.addWidget(self.tabs)

    def _on_location_changed(self, index):
        self.current_location_id = self.loc_combo.currentData()
        self._load_data()

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _load_data(self):
        loc_id = self.current_location_id
        kpis = get_kpis(loc_id)

        # KPI Tab
        self._clear_layout(self.kpi_layout)

        row1 = QHBoxLayout()
        row1.setSpacing(16)
        cards = [
            ("Total Leads",     kpis["total_leads"],             "All time",              PURPLE, ""),
            ("New Members",     kpis["new_members"],             "Last 30 days",          SECONDARY, ""),
            ("Conversion Rate", f"{kpis['conversion_rate']}%",  "Leads to members",      SUCCESS,   ""),
            ("Active Members",  kpis["active_members"],          "Currently enrolled",    PRIMARY,   ""),
        ]
        for title, val, sub, color, icon in cards:
            row1.addWidget(KPICard(title, val, sub, color, icon))
        self.kpi_layout.addLayout(row1)

        # Conversion rate explanation
        info = QLabel(f"Conversion rate is calculated as converted leads divided by total leads contacted. "
                      f"Current rate: {kpis['conversion_rate']}%")
        info.setWordWrap(True)
        info.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px; background: white; "
                           f"border-radius: 8px; padding: 12px; border-left: 4px solid {SECONDARY};")
        self.kpi_layout.addWidget(info)
        self.kpi_layout.addStretch()

        # Leads Tab
        self._clear_layout(self.leads_layout)
        leads_title = QLabel("All Leads")
        leads_title.setStyleSheet(f"color: {PRIMARY}; font-size: 15px; font-weight: bold;")
        self.leads_layout.addWidget(leads_title)

        leads = get_leads_table(loc_id)
        table = StyledTable(["Name", "Location", "Date Contacted", "Status", "Source"])
        status_colors = {
            "converted": SUCCESS, "contacted": SECONDARY,
            "lost": DANGER, "follow-up": WARNING
        }
        table.load_data(leads, status_col=3, status_colors=status_colors)
        self.leads_layout.addWidget(table)

        # Status summary
        statuses = {}
        for row in leads:
            s = row[3]
            statuses[s] = statuses.get(s, 0) + 1

        summary_row = QHBoxLayout()
        summary_row.setSpacing(12)
        color_map = {"converted": SUCCESS, "contacted": SECONDARY, "lost": DANGER, "follow-up": WARNING}
        for status, count in statuses.items():
            pill = QLabel(f"  {status.capitalize()}: {count}  ")
            pill.setStyleSheet(f"background: {color_map.get(status, '#ccc')}20; color: {color_map.get(status, PRIMARY)}; "
                               f"border-radius: 10px; padding: 4px 8px; font-size: 12px; font-weight: bold;")
            summary_row.addWidget(pill)
        summary_row.addStretch()
        self.leads_layout.addLayout(summary_row)

        # Referrals Tab
        self._clear_layout(self.referrals_layout)

        ref_header = QHBoxLayout()
        ref_kpi = KPICard("Total Referrals", kpis["referrals"], "Members brought by members", WARNING, "")
        ref_header.addWidget(ref_kpi)
        ref_header.addStretch()
        self.referrals_layout.addLayout(ref_header)

        ref_title = QLabel("Top Referrers")
        ref_title.setStyleSheet(f"color: {PRIMARY}; font-size: 15px; font-weight: bold; margin-top: 8px;")
        self.referrals_layout.addWidget(ref_title)

        referrers = get_referral_stats(loc_id)
        ref_table = StyledTable(["Member Name", "Referrals Made"])
        ref_table.setFixedHeight(200)
        ref_table.load_data(referrers)
        self.referrals_layout.addWidget(ref_table)

        if referrers:
            names = [r[0] for r in referrers]
            counts = [r[1] for r in referrers]
            bar = BarChartWidget("Top Referrers", names, counts, WARNING)
            self.referrals_layout.addWidget(bar)

        self.referrals_layout.addStretch()
