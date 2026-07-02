import os

from PySide6.QtGui import QPixmap, QImage, QColor
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
    QLineEdit,
    QGridLayout,
    QStackedWidget,
    QMessageBox,
    QHeaderView,
    QAbstractItemView,
    QFrame,
    QDialog,
    QFormLayout,
    QComboBox,
    QCheckBox,
    QTimeEdit,
    QDateEdit,
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, QDate, QTime

from database import ManuscriptDatabase
from models import ManuscriptRecord, ActivityLog, COURSE_OPTIONS

class ManuscriptApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SGS Manuscript Submission Tracking System")
        self.resize(1100, 720)
        self.db = ManuscriptDatabase("database.db")
        self.init_ui()

    def init_ui(self):
        # global stylesheet (navy / yellow / orange / white)
        self.setStyleSheet("""
            /* Base */
            QMainWindow { background: #071a33; }
            QWidget { color: #ffffff; font-family: Segoe UI, Arial, sans-serif; }

            /* Sidebar - strong navy */
            QWidget#sidebar { background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 #04122a, stop:1 #082842); }
            QLabel#sidebarTitle { font-size: 20px; font-weight: bold; color: #ffd54a; }
            QLabel#sidebarSubtitle { color: #ffe9b3; font-size: 12px; }

            /* Content area */
            QFrame#contentArea { background: #0b2240; border-top-left-radius: 20px; border-bottom-left-radius: 20px; }
            QLabel#pageTitle { font-size: 26px; font-weight: 700; color: #ffffff; }
            QLabel#sectionSubtitle { color: #d8d6d6; font-size: 13px; }

            /* Stat cards */
            QLabel#cardTitle { color: #ffd54a; font-size: 13px; }
            QLabel#cardValue { color: #ffffff; font-size: 28px; font-weight: 700; }
            QFrame#card { background: #082642; border-radius: 18px; padding: 18px; border: 1px solid rgba(255,209,74,0.06); }

            /* Navigation buttons: yellow text on navy, hover -> yellow background, checked -> orange */
            QPushButton#navButton { background: transparent; color: #ffd54a; border: 1px solid rgba(255,213,74,0.08); border-radius: 12px; padding: 12px 14px; text-align: left; font-weight: 600; }
            /* Hover for normal (not-checked) nav buttons: solid yellow bg with dark text for clear contrast */
            QPushButton#navButton:hover { background: #ffd54a; color: #071a33; border: 1px solid rgba(7,26,51,0.06); }
            /* Checked state */
            QPushButton#navButton:checked { background: #ff8617; color: #ffffff; }
            /* Ensure checked buttons keep good contrast even on hover */
            QPushButton#navButton:checked:hover { background: #ff8617; color: #ffffff; }

            /* Inputs */
            /* Inputs: use a soft light background and dark text for visibility */
            QLineEdit, QComboBox, QDateEdit, QTimeEdit {
                background: #f3f7fb;
                color: #071a33;
                border: 1px solid rgba(255,213,74,0.12);
                border-radius: 10px;
                padding: 8px;
            }
            /* Placeholder and popup list color */
            QLineEdit::placeholder { color: #7a7a7a; }
            QComboBox QAbstractItemView { color: #071a33; background: #ffffff; }
            /* Disabled inputs should appear muted */
            QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled, QTimeEdit:disabled { background: #e8edf3; color: #8a8a8a; }

            /* Tables */
            QTableWidget { background: #ffffff; color: #071a33; gridline-color: #d9e2f3; border: none; }
            QTableWidget::item:selected { background: #ffb347; color: #071a33; }
            QHeaderView::section { background: #07203d; color: #ffffff; padding: 10px; border: none; }

            /* Header / hero */
            QFrame#headerPanel { background: transparent; border-radius: 18px; }
            QFrame#heroOverlay { background-color: rgba(7, 18, 38, 0.72); border-top-left-radius: 18px; border-bottom-left-radius: 18px; }
            QLabel#heroTitle { font-size: 24px; font-weight: 700; color: #ffffff; }
            QLabel#heroSubtitle { color: #f1f1f1; font-size: 14px; }

            /* Logos */
            QLabel#logoLabel { border-radius: 12px; background: rgba(255,255,255,0.04); }
        """)

        # main layout
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(260)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 24, 20, 24)
        sidebar_layout.setSpacing(16)

        sidebar_title = QLabel("SGS Manuscript System")
        sidebar_title.setObjectName("sidebarTitle")
        sidebar_title.setWordWrap(True)

        sidebar_subtitle = QLabel("Track submissions, verify requirements, and review activity logs.")
        sidebar_subtitle.setObjectName("sidebarSubtitle")
        sidebar_subtitle.setWordWrap(True)

        # navigation buttons
        self.dashboard_button = QPushButton("Dashboard")
        self.dashboard_button.setObjectName("navButton")
        self.dashboard_button.setCheckable(True)

        self.records_button = QPushButton("Manuscript Records")
        self.records_button.setObjectName("navButton")
        self.records_button.setCheckable(True)

        self.log_button = QPushButton("Activity Log")
        self.log_button.setObjectName("navButton")
        self.log_button.setCheckable(True)

        self.maed_button = QPushButton("MAED")
        self.maed_button.setObjectName("navButton")
        self.maed_button.setCheckable(True)

        self.master_mgt_button = QPushButton("Master of Management")
        self.master_mgt_button.setObjectName("navButton")
        self.master_mgt_button.setCheckable(True)

        self.doctor_mgt_button = QPushButton("Doctor of Management")
        self.doctor_mgt_button.setObjectName("navButton")
        self.doctor_mgt_button.setCheckable(True)

        self.doctor_ed_button = QPushButton("Doctor of Education")
        self.doctor_ed_button.setObjectName("navButton")
        self.doctor_ed_button.setCheckable(True)

        # Logo row
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(10)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.addWidget(self.create_image_label("assets/logo1.png", 100, 60, "Office Owner"))
        logo_layout.addWidget(self.create_image_label("assets/logo2.png", 100, 60, "School Logo"))

        sidebar_layout.addLayout(logo_layout)
        sidebar_layout.addWidget(sidebar_title)
        sidebar_layout.addWidget(sidebar_subtitle)
        sidebar_layout.addSpacing(12)
        sidebar_layout.addWidget(self.dashboard_button)
        sidebar_layout.addWidget(self.records_button)
        sidebar_layout.addWidget(self.log_button)
        sidebar_layout.addSpacing(16)
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setStyleSheet("color: rgba(255,255,255,0.12);")
        sidebar_layout.addWidget(divider)
        sidebar_layout.addSpacing(10)
        sidebar_layout.addWidget(self.maed_button)
        sidebar_layout.addWidget(self.master_mgt_button)
        sidebar_layout.addWidget(self.doctor_mgt_button)
        sidebar_layout.addWidget(self.doctor_ed_button)
        sidebar_layout.addStretch(1)

        # content
        content_frame = QFrame()
        content_frame.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)
        content_shadow = QGraphicsDropShadowEffect(self)
        content_shadow.setBlurRadius(42)
        content_shadow.setOffset(0, 10)
        content_shadow.setColor(QColor(0, 0, 0, 90))
        content_frame.setGraphicsEffect(content_shadow)

        # stacked pages
        self.stacked = QStackedWidget()
        self.dashboard_button.clicked.connect(lambda: self.stacked.setCurrentIndex(0))
        self.records_button.clicked.connect(lambda: self.stacked.setCurrentIndex(1))
        self.log_button.clicked.connect(lambda: self.stacked.setCurrentIndex(2))
        self.maed_button.clicked.connect(lambda: self.stacked.setCurrentIndex(5))
        self.master_mgt_button.clicked.connect(lambda: self.stacked.setCurrentIndex(6))
        self.doctor_mgt_button.clicked.connect(lambda: self.stacked.setCurrentIndex(7))
        self.doctor_ed_button.clicked.connect(lambda: self.stacked.setCurrentIndex(8))

        self.stacked.addWidget(self.build_dashboard_tab())
        self.stacked.addWidget(self.build_records_tab())
        self.stacked.addWidget(self.build_log_tab())
        self.stacked.addWidget(self.build_complete_tab())
        self.stacked.addWidget(self.build_incomplete_tab())
        self.stacked.addWidget(self.build_maed_tab())
        self.stacked.addWidget(self.build_master_management_tab())
        self.stacked.addWidget(self.build_doctor_management_tab())
        self.stacked.addWidget(self.build_doctor_education_tab())
        self.stacked.currentChanged.connect(self.update_sidebar_selection)

        content_layout.addWidget(self.stacked)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_frame)

        self.setCentralWidget(main_widget)
        self.stacked.setCurrentIndex(0)
        self.update_sidebar_selection(0)
        self.refresh_dashboard()
        self.refresh_records()

    def build_records_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Manuscript Records")
        title.setObjectName("pageTitle")

        subtitle = QLabel("Search, filter, and review manuscript submissions with instant access to course and submission details.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        search_row = QHBoxLayout()
        self.record_search_input = QLineEdit()
        self.record_search_input.setPlaceholderText("Search records by ID, title, researcher, date, or course")
        self.record_search_input.textChanged.connect(self.on_record_filters_changed)
        self.record_year_input = QComboBox()
        self.record_year_input.addItems(self.get_year_options())
        self.record_year_input.currentTextChanged.connect(self.on_record_filters_changed)
        self.record_recent_button = QPushButton("Recent")
        self.record_recent_button.setCheckable(True)
        self.record_recent_button.clicked.connect(self.on_record_filters_changed)
        search_row.addWidget(self.record_search_input)
        search_row.addWidget(self.record_year_input)
        search_row.addWidget(self.record_recent_button)

        action_row = QHBoxLayout()
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.on_add_record)
        self.edit_btn = QPushButton("Edit")
        self.edit_btn.setEnabled(False)
        self.edit_btn.setStyleSheet("background: #444444; color: #ffffff; border-radius: 10px; padding: 8px 16px;")
        self.edit_btn.clicked.connect(self.on_edit_record)
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.setEnabled(False)
        self.delete_btn.setStyleSheet("background: #444444; color: #ffffff; border-radius: 10px; padding: 8px 16px;")
        self.delete_btn.clicked.connect(self.on_delete_record)
        action_row.addWidget(self.add_btn)
        action_row.addWidget(self.edit_btn)
        action_row.addWidget(self.delete_btn)
        action_row.addStretch(1)

        self.record_table = QTableWidget(0, 7)
        self.record_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.record_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.record_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.record_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.record_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.record_table.setWordWrap(True)
        self.record_table.setAlternatingRowColors(True)
        self.record_table.selectionModel().selectionChanged.connect(self.on_record_selection_changed)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(search_row)
        layout.addLayout(action_row)
        layout.addWidget(self.record_table)

        return widget

    def build_dashboard_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(18)

        header_frame = QFrame()
        header_frame.setObjectName("headerPanel")
        header_frame.setMinimumHeight(220)

        image_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "assets", "office.png"))
        office_label = None
        if os.path.exists(image_path):
            pix = QPixmap(image_path)
            if not pix.isNull():
                office_label = QLabel()
                office_label.setObjectName("officeImage")
                target_w = 480
                target_h = max(200, header_frame.minimumHeight())
                scaled = pix.scaled(target_w, target_h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                office_label.setPixmap(scaled)
                office_label.setFixedWidth(int(target_w))
                office_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        else:
            # fallback background color
            header_frame.setStyleSheet(header_frame.styleSheet() + "background-color: rgba(10,20,40,0.6);")

        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)

        header_overlay = QFrame()
        header_overlay.setObjectName("heroOverlay")
        header_overlay.setMinimumWidth(520)
        header_overlay.setMaximumWidth(620)
        overlay_layout = QVBoxLayout(header_overlay)
        overlay_layout.setContentsMargins(32, 32, 32, 32)
        overlay_layout.setSpacing(12)

        header_title = QLabel("Welcome to the Manuscript Dashboard")
        header_title.setObjectName("heroTitle")
        header_caption = QLabel("Use the sidebar to navigate records and review activity history.")
        header_caption.setObjectName("heroSubtitle")
        header_caption.setWordWrap(True)
        header_caption.setMaximumWidth(420)

        overlay_layout.addWidget(header_title)
        overlay_layout.addWidget(header_caption)
        overlay_layout.addStretch(1)

        header_layout.addWidget(header_overlay)
        if office_label is not None:
            header_layout.addWidget(office_label)
        else:
            header_layout.addStretch(1)

        title = QLabel("Dashboard Overview")
        title.setObjectName("pageTitle")

        subtitle = QLabel("Monitor recent manuscript submissions and quickly review course enrollment for each record.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(14)
        stats_layout.addWidget(self.build_stat_card("Total Received", "0", "All submissions received", "total_value_label"))
        stats_layout.addWidget(self.build_stat_card("Courses", "0", "Unique courses in submissions", "complete_value_label", on_click=lambda: self.open_all_records_page()))
        stats_layout.addWidget(self.build_stat_card("Recent Submissions", "0", "Most recently received entries", "incomplete_value_label", on_click=lambda: self.open_recent_page()))

        recent_frame = QFrame()
        recent_frame.setObjectName("card")
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setSpacing(10)
        recent_label_title = QLabel("Recently received manuscripts")
        recent_label_title.setObjectName("cardTitle")
        self.recent_label = QLabel()
        self.recent_label.setWordWrap(True)
        recent_layout.addWidget(recent_label_title)
        recent_layout.addWidget(self.recent_label)

        layout.addWidget(header_frame)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(stats_layout)
        layout.addWidget(recent_frame)

        return widget

    def build_log_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Activity Log")
        title.setObjectName("pageTitle")

        subtitle = QLabel("Review the audit history of manuscript actions, including additions and updates.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        self.log_table = QTableWidget(0, 6)
        self.log_table.setHorizontalHeaderLabels([
            "Log ID",
            "Username",
            "Action",
            "Affected Manuscript",
            "Updated Value",
            "Date / Time",
        ])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.log_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.log_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.log_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.log_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.log_table)

        return widget

    def build_stat_card(self, title: str, value: str, subtitle: str, value_label_attr: str | None = None, on_click=None) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(8)

        label_title = QLabel(title)
        label_title.setObjectName("cardTitle")
        label_value = QLabel(value)
        label_value.setObjectName("cardValue")
        if value_label_attr:
            setattr(self, value_label_attr, label_value)
        label_subtitle = QLabel(subtitle)
        label_subtitle.setStyleSheet("color: #c3d7f7; font-size: 12px;")
        label_subtitle.setWordWrap(True)

        card_shadow = QGraphicsDropShadowEffect(self)
        card_shadow.setBlurRadius(24)
        card_shadow.setOffset(0, 6)
        card_shadow.setColor(QColor(0, 0, 0, 70))
        card.setGraphicsEffect(card_shadow)

        card_layout.addWidget(label_title)
        if on_click is not None:
            btn = QPushButton(str(value))
            btn.setObjectName("cardButton")
            btn.setStyleSheet("background: transparent; color: #ffffff; font-size: 28px; font-weight: 700; border: none;")
            btn.clicked.connect(on_click)
            if value_label_attr:
                setattr(self, value_label_attr, btn)
            card_layout.addWidget(btn)
        else:
            card_layout.addWidget(label_value)
        card_layout.addWidget(label_subtitle)

        return card

    def create_image_label(self, relative_path: str, max_width: int, max_height: int, alt_text: str) -> QLabel:
        label = QLabel()
        label.setObjectName("logoLabel")
        label.setFixedSize(max_width, max_height)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("border-radius: 12px; background: rgba(255,255,255,0.08);")
        image_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", relative_path))
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                image = pixmap.toImage().convertToFormat(QImage.Format_ARGB32)
                w = image.width()
                h = image.height()
                for yy in range(h):
                    for xx in range(w):
                        col = QColor(image.pixel(xx, yy))
                        if col.red() > 240 and col.green() > 240 and col.blue() > 240:
                            col.setAlpha(0)
                            image.setPixelColor(xx, yy, col)
                pixmap = QPixmap.fromImage(image)
                pixmap = pixmap.scaled(max_width, max_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                label.setPixmap(pixmap)
        if label.pixmap() is None:
            label.setText(alt_text)
            label.setStyleSheet("color: #ffffff; font-size: 11px; border: 1px dashed #ffffff; padding: 6px; border-radius: 12px; background: rgba(255,255,255,0.08);")
            label.setWordWrap(True)
        return label

    def refresh_dashboard(self) -> None:
        summary = self.db.get_summary()
        recent = self.db.get_recent_submissions()
        self.total_value_label.setText(str(summary['total']))
        self.complete_value_label.setText(str(summary['courses']))
        self.incomplete_value_label.setText(str(summary['recent']))

        recent_text = "<ul style='margin:0; padding-left:16px;'>"
        for record in recent:
            recent_text += f"<li>{record.tracking_id} — {record.manuscript_title} ({record.date_received})</li>"
        recent_text += "</ul>" if recent else "No recent records available."
        self.recent_label.setText(recent_text)

    def refresh_records(self, records: list[ManuscriptRecord] | None = None) -> None:
        if records is None:
            records = self.db.get_all_records()
        self.record_table.setRowCount(0)
        for record in records:
            row = self.record_table.rowCount()
            self.record_table.insertRow(row)
            id_item = QTableWidgetItem(str(record.tracking_id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            id_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.record_table.setItem(row, 0, id_item)
            title_item = QTableWidgetItem(record.manuscript_title)
            title_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.record_table.setItem(row, 1, title_item)
            researchers_item = QTableWidgetItem(record.researchers)
            researchers_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.record_table.setItem(row, 2, researchers_item)
            course_item = QTableWidgetItem(record.course)
            course_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.record_table.setItem(row, 3, course_item)
            date_item = QTableWidgetItem(record.date_received)
            date_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.record_table.setItem(row, 4, date_item)
            time_item = QTableWidgetItem(record.time_received)
            time_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.record_table.setItem(row, 5, time_item)
            received_item = QTableWidgetItem(record.received_by)
            received_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.record_table.setItem(row, 6, received_item)
        self.record_table.resizeRowsToContents()
        for row_idx in range(self.record_table.rowCount()):
            current_height = self.record_table.rowHeight(row_idx)
            max_height = 80
            if current_height > max_height:
                self.record_table.setRowHeight(row_idx, max_height)

    def get_year_options(self) -> list[str]:
        years = sorted({record.date_received.split("-")[0] for record in self.db.get_all_records() if record.date_received}, reverse=True)
        return ["All Years"] + years

    def filter_records(self, records: list[ManuscriptRecord], search_text: str, year_text: str, recent_only: bool) -> list[ManuscriptRecord]:
        text = search_text.strip().lower()
        if text:
            records = [
                record for record in records
                if text in str(record.tracking_id).lower()
                or text in record.manuscript_title.lower()
                or text in record.researchers.lower()
                or text in record.course.lower()
                or text in record.date_received.lower()
            ]
        if year_text and year_text != "All Years":
            records = [record for record in records if record.date_received.startswith(year_text)]
        if recent_only:
            records = sorted(records, key=lambda r: (r.date_received, r.time_received), reverse=True)[:10]
        return records

    def on_record_filters_changed(self, text: str | None = None) -> None:
        records = self.filter_records(
            self.db.get_all_records(),
            self.record_search_input.text(),
            self.record_year_input.currentText(),
            self.record_recent_button.isChecked(),
        )
        self.refresh_records(records)

    def on_complete_filters_changed(self, text: str | None = None) -> None:
        records = self.filter_records(
            self.db.get_all_records(),
            self.complete_search_input.text(),
            self.complete_year_input.currentText(),
            self.complete_recent_button.isChecked(),
        )
        self.populate_table(self.complete_table, records)

    def on_incomplete_filters_changed(self, text: str | None = None) -> None:
        records = self.filter_records(
            self.db.get_all_records(),
            self.incomplete_search_input.text(),
            self.incomplete_year_input.currentText(),
            self.incomplete_recent_button.isChecked(),
        )
        self.populate_table(self.incomplete_table, records)

    def on_maed_filters_changed(self, text: str | None = None) -> None:
        all_records = self.db.get_all_records()
        if getattr(self, 'active_maed_major', 'All MAED') == "All MAED":
            records = [r for r in all_records if r.course.startswith("MAED:")]
        else:
            records = [r for r in all_records if r.course == f"MAED: {self.active_maed_major}"]
        records = self.filter_records(
            records,
            self.maed_search_input.text(),
            self.maed_year_input.currentText(),
            self.maed_recent_button.isChecked(),
        )
        self.populate_table(self.maed_table, records)
        self.maed_table.resizeRowsToContents()

    def on_master_filters_changed(self, text: str | None = None) -> None:
        records = [r for r in self.db.get_all_records() if r.course.startswith("Master of Management:")]
        records = self.filter_records(
            records,
            self.master_mgt_search_input.text(),
            self.master_mgt_year_input.currentText(),
            self.master_mgt_recent_button.isChecked(),
        )
        self.populate_table(self.master_mgt_table, records)

    def on_doctor_mgt_filters_changed(self, text: str | None = None) -> None:
        records = [r for r in self.db.get_all_records() if r.course.startswith("Doctor of Management:")]
        records = self.filter_records(
            records,
            self.doctor_mgt_search_input.text(),
            self.doctor_mgt_year_input.currentText(),
            self.doctor_mgt_recent_button.isChecked(),
        )
        self.populate_table(self.doctor_mgt_table, records)

    def on_doctor_ed_filters_changed(self, text: str | None = None) -> None:
        records = [r for r in self.db.get_all_records() if r.course.startswith("Doctor of Education:")]
        records = self.filter_records(
            records,
            self.doctor_ed_search_input.text(),
            self.doctor_ed_year_input.currentText(),
            self.doctor_ed_recent_button.isChecked(),
        )
        self.populate_table(self.doctor_ed_table, records)

    def update_sidebar_selection(self, index: int) -> None:
        # Map stacked widget index to the appropriate sidebar button index.
        # Some stacked pages (complete/incomplete) are sub-pages that should still
        # highlight the "Manuscript Records" sidebar button.
        if index == 0:
            target = 0  # Dashboard
        elif index == 1 or index in (3, 4):
            target = 1  # Manuscript Records (including All / Recent pages)
        elif index == 2:
            target = 2  # Activity Log
        elif index == 5:
            target = 3  # MAED
        elif index == 6:
            target = 4  # Master of Management
        elif index == 7:
            target = 5  # Doctor of Management
        elif index == 8:
            target = 6  # Doctor of Education
        else:
            target = -1

        buttons = [
            self.dashboard_button,
            self.records_button,
            self.log_button,
            self.maed_button,
            self.master_mgt_button,
            self.doctor_mgt_button,
            self.doctor_ed_button,
        ]
        for i, button in enumerate(buttons):
            button.setChecked(i == target)

    def go_to_records_filter(self, query: str | None = None) -> None:
        self.stacked.setCurrentIndex(1)
        if query is not None:
            self.record_search_input.setText(query)
            self.on_record_filters_changed(query)
        else:
            self.refresh_records(self.db.get_all_records())

    def build_complete_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("All Manuscript Records")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse all submissions. Use the search below to filter by title, researcher, course, or date.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        row = QHBoxLayout()
        self.complete_search_input = QLineEdit()
        self.complete_search_input.setPlaceholderText("Search records by ID, title, researcher, course, or date")
        self.complete_search_input.textChanged.connect(self.on_complete_filters_changed)
        self.complete_year_input = QComboBox()
        self.complete_year_input.addItems(self.get_year_options())
        self.complete_year_input.currentTextChanged.connect(self.on_complete_filters_changed)
        self.complete_recent_button = QPushButton("Recent")
        self.complete_recent_button.setCheckable(True)
        self.complete_recent_button.clicked.connect(self.on_complete_filters_changed)
        row.addWidget(self.complete_search_input)
        row.addWidget(self.complete_year_input)
        row.addWidget(self.complete_recent_button)

        self.complete_table = QTableWidget(0, 7)
        self.complete_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.complete_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.complete_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.complete_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.complete_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.complete_table.setWordWrap(True)
        self.complete_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(row)
        layout.addWidget(self.complete_table)

        return widget

    def build_incomplete_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Recent Manuscripts")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Most recently received manuscript entries.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        row = QHBoxLayout()
        self.incomplete_search_input = QLineEdit()
        self.incomplete_search_input.setPlaceholderText("Search recent submissions by ID, title, researcher, course, or date")
        self.incomplete_search_input.textChanged.connect(self.on_incomplete_filters_changed)
        self.incomplete_year_input = QComboBox()
        self.incomplete_year_input.addItems(self.get_year_options())
        self.incomplete_year_input.currentTextChanged.connect(self.on_incomplete_filters_changed)
        self.incomplete_recent_button = QPushButton("Recent")
        self.incomplete_recent_button.setCheckable(True)
        self.incomplete_recent_button.clicked.connect(self.on_incomplete_filters_changed)
        row.addWidget(self.incomplete_search_input)
        row.addWidget(self.incomplete_year_input)
        row.addWidget(self.incomplete_recent_button)

        self.incomplete_table = QTableWidget(0, 7)
        self.incomplete_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.incomplete_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.incomplete_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.incomplete_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.incomplete_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.incomplete_table.setWordWrap(True)
        self.incomplete_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(row)
        layout.addWidget(self.incomplete_table)

        return widget

    def open_all_records_page(self) -> None:
        self.stacked.setCurrentIndex(3)
        self.complete_search_input.setText("")
        self.populate_table(self.complete_table, self.db.get_all_records())

    def open_recent_page(self) -> None:
        self.stacked.setCurrentIndex(4)
        self.incomplete_search_input.setText("")
        self.populate_table(self.incomplete_table, self.db.get_recent_submissions())

    def build_maed_tab(self) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(16)

        nav_frame = QFrame()
        nav_frame.setFixedWidth(220)
        nav_layout = QVBoxLayout(nav_frame)
        nav_layout.setContentsMargins(12, 12, 12, 12)
        nav_layout.setSpacing(10)

        nav_title = QLabel("MAED Majors")
        nav_title.setObjectName("pageTitle")
        nav_title.setStyleSheet("font-size: 18px; margin-bottom: 12px;")
        nav_layout.addWidget(nav_title)

        self.active_maed_major = "All MAED"
        self.maed_buttons = []
        majors = [
            "All MAED",
            "Educational Management",
            "Elementary Education",
            "English",
            "Filipino",
            "Mathematics",
            "Science",
        ]
        for major in majors:
            btn = QPushButton(major)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, major=major: self.load_maed_records(major))
            btn.setStyleSheet("text-align:left; padding: 10px;")
            nav_layout.addWidget(btn)
            self.maed_buttons.append((btn, major))

        nav_layout.addStretch(1)

        content_frame = QWidget()
        content_layout = QVBoxLayout(content_frame)
        content_layout.setSpacing(12)

        title = QLabel("MAED Course Tracker")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse submission records by MAED major.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        search_row = QHBoxLayout()
        self.maed_search_input = QLineEdit()
        self.maed_search_input.setPlaceholderText("Search MAED submissions by ID, title, researcher, course, or date")
        self.maed_search_input.textChanged.connect(self.on_maed_filters_changed)
        self.maed_year_input = QComboBox()
        self.maed_year_input.addItems(self.get_year_options())
        self.maed_year_input.currentTextChanged.connect(self.on_maed_filters_changed)
        self.maed_recent_button = QPushButton("Recent")
        self.maed_recent_button.setCheckable(True)
        self.maed_recent_button.clicked.connect(self.on_maed_filters_changed)
        search_row.addWidget(self.maed_search_input)
        search_row.addWidget(self.maed_year_input)
        search_row.addWidget(self.maed_recent_button)

        self.maed_table = QTableWidget(0, 7)
        self.maed_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.maed_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.maed_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.maed_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.maed_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.maed_table.setWordWrap(True)
        self.maed_table.setAlternatingRowColors(True)

        content_layout.addWidget(title)
        content_layout.addWidget(subtitle)
        content_layout.addLayout(search_row)
        content_layout.addWidget(self.maed_table)

        layout.addWidget(nav_frame)
        layout.addWidget(content_frame)

        self.load_maed_records("All MAED")
        return widget

    def build_master_management_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Master of Management: Human Resource Management")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse submissions for Master of Management: Human Resource Management.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        row = QHBoxLayout()
        self.master_mgt_search_input = QLineEdit()
        self.master_mgt_search_input.setPlaceholderText("Search Master of Management: Human Resource Management submissions")
        self.master_mgt_search_input.textChanged.connect(self.on_master_filters_changed)
        self.master_mgt_year_input = QComboBox()
        self.master_mgt_year_input.addItems(self.get_year_options())
        self.master_mgt_year_input.currentTextChanged.connect(self.on_master_filters_changed)
        self.master_mgt_recent_button = QPushButton("Recent")
        self.master_mgt_recent_button.setCheckable(True)
        self.master_mgt_recent_button.clicked.connect(self.on_master_filters_changed)
        row.addWidget(self.master_mgt_search_input)
        row.addWidget(self.master_mgt_year_input)
        row.addWidget(self.master_mgt_recent_button)

        self.master_mgt_table = QTableWidget(0, 7)
        self.master_mgt_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.master_mgt_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.master_mgt_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.master_mgt_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.master_mgt_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.master_mgt_table.setWordWrap(True)
        self.master_mgt_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(row)
        layout.addWidget(self.master_mgt_table)

        self.load_category_records(self.master_mgt_table, "Master of Management")
        return widget

    def build_doctor_management_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Doctor of Management: Human Resource Management")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse submissions for Doctor of Management: Human Resource Management.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        row = QHBoxLayout()
        self.doctor_mgt_search_input = QLineEdit()
        self.doctor_mgt_search_input.setPlaceholderText("Search Doctor of Management: Human Resource Management submissions")
        self.doctor_mgt_search_input.textChanged.connect(self.on_doctor_mgt_filters_changed)
        self.doctor_mgt_year_input = QComboBox()
        self.doctor_mgt_year_input.addItems(self.get_year_options())
        self.doctor_mgt_year_input.currentTextChanged.connect(self.on_doctor_mgt_filters_changed)
        self.doctor_mgt_recent_button = QPushButton("Recent")
        self.doctor_mgt_recent_button.setCheckable(True)
        self.doctor_mgt_recent_button.clicked.connect(self.on_doctor_mgt_filters_changed)
        row.addWidget(self.doctor_mgt_search_input)
        row.addWidget(self.doctor_mgt_year_input)
        row.addWidget(self.doctor_mgt_recent_button)

        self.doctor_mgt_table = QTableWidget(0, 7)
        self.doctor_mgt_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.doctor_mgt_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.doctor_mgt_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.doctor_mgt_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.doctor_mgt_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.doctor_mgt_table.setWordWrap(True)
        self.doctor_mgt_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(row)
        layout.addWidget(self.doctor_mgt_table)

        self.load_category_records(self.doctor_mgt_table, "Doctor of Management")
        return widget

    def build_doctor_education_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        title = QLabel("Doctor of Education: Educational Management")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Browse submissions for Doctor of Education: Educational Management.")
        subtitle.setObjectName("sectionSubtitle")
        subtitle.setWordWrap(True)

        row = QHBoxLayout()
        self.doctor_ed_search_input = QLineEdit()
        self.doctor_ed_search_input.setPlaceholderText("Search Doctor of Education: Educational Management submissions")
        self.doctor_ed_search_input.textChanged.connect(self.on_doctor_ed_filters_changed)
        self.doctor_ed_year_input = QComboBox()
        self.doctor_ed_year_input.addItems(self.get_year_options())
        self.doctor_ed_year_input.currentTextChanged.connect(self.on_doctor_ed_filters_changed)
        self.doctor_ed_recent_button = QPushButton("Recent")
        self.doctor_ed_recent_button.setCheckable(True)
        self.doctor_ed_recent_button.clicked.connect(self.on_doctor_ed_filters_changed)
        row.addWidget(self.doctor_ed_search_input)
        row.addWidget(self.doctor_ed_year_input)
        row.addWidget(self.doctor_ed_recent_button)

        self.doctor_ed_table = QTableWidget(0, 7)
        self.doctor_ed_table.setHorizontalHeaderLabels([
            "Tracking ID",
            "Title",
            "Researchers",
            "Course",
            "Date Received",
            "Time Received",
            "Received By",
        ])
        self.doctor_ed_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.doctor_ed_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.doctor_ed_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.doctor_ed_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.doctor_ed_table.setWordWrap(True)
        self.doctor_ed_table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(row)
        layout.addWidget(self.doctor_ed_table)

        self.load_category_records(self.doctor_ed_table, "Doctor of Education")
        return widget

    def load_maed_records(self, major: str) -> None:
        self.active_maed_major = major
        for btn, btn_major in self.maed_buttons:
            btn.setChecked(btn_major == major)
        self.on_maed_filters_changed()

    def load_category_records(self, table: QTableWidget, category_prefix: str) -> None:
        all_records = self.db.get_all_records()
        filtered = [r for r in all_records if r.course.startswith(f"{category_prefix}:")]
        self.populate_table(table, filtered)

    def on_master_search_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = [r for r in self.db.search_records(text) if r.course.startswith("Master of Management:")]
        else:
            records = [r for r in self.db.get_all_records() if r.course.startswith("Master of Management:")]
        self.populate_table(self.master_mgt_table, records)

    def on_doctor_mgt_search_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = [r for r in self.db.search_records(text) if r.course.startswith("Doctor of Management:")]
        else:
            records = [r for r in self.db.get_all_records() if r.course.startswith("Doctor of Management:")]
        self.populate_table(self.doctor_mgt_table, records)

    def on_doctor_ed_search_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = [r for r in self.db.search_records(text) if r.course.startswith("Doctor of Education:")]
        else:
            records = [r for r in self.db.get_all_records() if r.course.startswith("Doctor of Education:")]
        self.populate_table(self.doctor_ed_table, records)

    def populate_table(self, table: QTableWidget, records: list[ManuscriptRecord]) -> None:
        table.setRowCount(0)
        for record in records:
            row = table.rowCount()
            table.insertRow(row)
            id_item = QTableWidgetItem(str(record.tracking_id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            id_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            table.setItem(row, 0, id_item)
            title_item = QTableWidgetItem(record.manuscript_title)
            title_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            table.setItem(row, 1, title_item)
            researchers_item = QTableWidgetItem(record.researchers)
            researchers_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            table.setItem(row, 2, researchers_item)
            course_item = QTableWidgetItem(record.course)
            course_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            table.setItem(row, 3, course_item)
            date_item = QTableWidgetItem(record.date_received)
            date_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            table.setItem(row, 4, date_item)
            time_item = QTableWidgetItem(record.time_received)
            time_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            table.setItem(row, 5, time_item)
            received_item = QTableWidgetItem(record.received_by)
            received_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            table.setItem(row, 6, received_item)
        table.resizeRowsToContents()
        # Limit row heights to prevent excessive expansion
        for row_idx in range(table.rowCount()):
            current_height = table.rowHeight(row_idx)
            max_height = 80
            if current_height > max_height:
                table.setRowHeight(row_idx, max_height)

    def on_complete_search_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = self.db.search_records(text)
        else:
            records = self.db.get_all_records()
        self.populate_table(self.complete_table, records)

    def on_incomplete_search_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = self.db.search_records(text)
        else:
            records = self.db.get_recent_submissions()
        self.populate_table(self.incomplete_table, records)

    def refresh_log(self) -> None:
        logs = self.db.get_activity_logs()
        self.log_table.setRowCount(0)
        for log in logs:
            row = self.log_table.rowCount()
            self.log_table.insertRow(row)
            log_id_item = QTableWidgetItem(str(log.log_id))
            log_id_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.log_table.setItem(row, 0, log_id_item)
            username_item = QTableWidgetItem(log.username)
            username_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.log_table.setItem(row, 1, username_item)
            action_item = QTableWidgetItem(log.action)
            action_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.log_table.setItem(row, 2, action_item)
            affected_item = QTableWidgetItem(log.affected_manuscript or "—")
            affected_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.log_table.setItem(row, 3, affected_item)
            updated_item = QTableWidgetItem(log.updated_value or "—")
            updated_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.log_table.setItem(row, 4, updated_item)
            timestamp_item = QTableWidgetItem(log.timestamp)
            timestamp_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.log_table.setItem(row, 5, timestamp_item)
        self.log_table.resizeRowsToContents()
        for row_idx in range(self.log_table.rowCount()):
            current_height = self.log_table.rowHeight(row_idx)
            max_height = 80
            if current_height > max_height:
                self.log_table.setRowHeight(row_idx, max_height)

    def on_search_text_changed(self, text: str) -> None:
        text = text.strip()
        if text:
            records = self.db.search_records(text)
        else:
            records = self.db.get_all_records()
        self.refresh_records(records)

    def on_record_selection_changed(self, selected=None, deselected=None) -> None:
        has_selection = bool(self.record_table.selectedItems())
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        if has_selection:
            self.edit_btn.setStyleSheet("background: #ffb347; color: #071a33; border-radius: 10px; padding: 8px 16px;")
            self.delete_btn.setStyleSheet("background: #ff5b5b; color: #ffffff; border-radius: 10px; padding: 8px 16px;")
        else:
            self.edit_btn.setStyleSheet("background: #444444; color: #ffffff; border-radius: 10px; padding: 8px 16px;")
            self.delete_btn.setStyleSheet("background: #444444; color: #ffffff; border-radius: 10px; padding: 8px 16px;")

    def on_add_record(self) -> None:
        self.open_record_dialog()

    def on_edit_record(self) -> None:
        row = self.record_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Edit Record", "Please select a record first.")
            return
        tracking_item = self.record_table.item(row, 0)
        if tracking_item is None:
            QMessageBox.warning(self, "Edit Record", "Cannot determine selected record.")
            return
        tracking_id = int(tracking_item.text())
        record = self.db.get_record_by_id(tracking_id)
        if record is None:
            QMessageBox.warning(self, "Edit Record", "Selected record could not be found.")
            return
        self.open_record_dialog(record)

    def open_record_dialog(self, record: ManuscriptRecord | None = None) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Record" if record else "Add Record")
        dialog.resize(500, 420)
        dialog.setStyleSheet("""
            QDialog {
                background: #0b2240;
                color: #ffffff;
            }
            QLabel {
                color: #ffd54a;
                font-weight: 600;
                font-size: 12px;
            }
            QLineEdit, QComboBox, QDateEdit, QTimeEdit {
                background: #f3f7fb;
                color: #071a33;
                border: 1px solid rgba(255,213,74,0.2);
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus {
                border: 2px solid #ffd54a;
            }
            QComboBox QAbstractItemView {
                color: #071a33;
                background: #ffffff;
                selection-background-color: #ffb347;
            }
            QPushButton {
                border-radius: 8px;
                padding: 8px 20px;
                font-weight: 600;
                border: none;
            }
            QPushButton#saveBtn {
                background: #ffd54a;
                color: #071a33;
            }
            QPushButton#saveBtn:hover {
                background: #ffb347;
            }
            QPushButton#cancelBtn {
                background: #444444;
                color: #ffffff;
            }
            QPushButton#cancelBtn:hover {
                background: #555555;
            }
        """)

        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(12)
        
        title_input = QLineEdit(record.manuscript_title if record else "")
        researchers_input = QLineEdit(record.researchers if record else "")
        course_input = QComboBox()
        course_input.addItems(COURSE_OPTIONS)
        if record and record.course:
            course_input.setCurrentText(record.course)
        elif COURSE_OPTIONS:
            course_input.setCurrentIndex(0)
        date_input = QDateEdit(QDate.fromString(record.date_received if record else "2026-01-01", "yyyy-MM-dd"))
        time_input = QTimeEdit(QTime.fromString(record.time_received if record else "00:00", "hh:mm"))
        received_by_input = QLineEdit(record.received_by if record else "")

        form.addRow("Title", title_input)
        form.addRow("Researchers", researchers_input)
        form.addRow("Course", course_input)
        form.addRow("Date Received", date_input)
        form.addRow("Time Received", time_input)
        form.addRow("Received By", received_by_input)

        buttons = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setObjectName("saveBtn")
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("cancelBtn")
        buttons.addStretch(1)
        buttons.addWidget(cancel_btn)
        buttons.addWidget(save_btn)
        form.addRow(buttons)

        cancel_btn.clicked.connect(dialog.reject)

        def save():
            if not title_input.text().strip():
                QMessageBox.warning(dialog, "Validation", "Title is required.")
                return
            payload = ManuscriptRecord(
                tracking_id=record.tracking_id if record else 0,
                manuscript_title=title_input.text().strip(),
                researchers=researchers_input.text().strip(),
                course=course_input.currentText(),
                date_received=date_input.date().toString("yyyy-MM-dd"),
                time_received=time_input.time().toString("hh:mm"),
                received_by=received_by_input.text().strip(),
            )
            if record:
                self.db.update_record(payload)
            else:
                self.db.add_record(payload)
            dialog.accept()
            self.refresh_records()
            self.refresh_dashboard()
            self.refresh_log()

        save_btn.clicked.connect(save)
        if dialog.exec() == QDialog.Accepted:
            return

    def on_delete_record(self) -> None:
        selected = self.record_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Delete Record", "Please select a manuscript record first.")
            return

        row = self.record_table.currentRow()
        tracking_item = self.record_table.item(row, 0)
        if tracking_item is None:
            QMessageBox.warning(self, "Delete Record", "Cannot determine the selected record.")
            return

        tracking_id = int(tracking_item.text())
        answer = QMessageBox.question(
            self,
            "Delete Record",
            f"Delete manuscript record {tracking_id}?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        self.db.delete_record(tracking_id)
        self.refresh_records()
        self.refresh_dashboard()
        self.refresh_log()
        self.delete_btn.setEnabled(False)
        self.delete_btn.setStyleSheet("background: #444444; color: #ffffff; border-radius: 10px; padding: 8px 16px;")
