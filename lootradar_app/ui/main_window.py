# Copyright (C) 2026 isostra (Meguustudio)
# SPDX-License-Identifier: GPL-3.0-or-later

import sys
import os
import json
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QThreadPool, QSettings, QSize, QFileSystemWatcher
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QScrollArea,
    QCheckBox, QPushButton, QLabel, QFrame, QProgressBar, QStackedWidget,
    QSystemTrayIcon, QMenu, QApplication, QLineEdit, QDialog
)
from PyQt6.QtGui import QFont, QIcon, QPixmap

from lootradar_app.style import GLOBAL_QSS, create_gear_icon
from lootradar_app.workers import FetchDataWorker, NetworkCheckWorker
from lootradar_app.ui.card import GiveawayCard, GridContentWidget

def set_autorun(enabled):
    """
    Writes or deletes Windows Registry entry to configure LootRadar to run on Windows startup.
    Fails silently on non-Windows platforms.
    """
    if sys.platform != "win32":
        return
        
    import winreg
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        if enabled:
            script_path = os.path.abspath(sys.argv[0])
            cmd = f'"{sys.executable}" "{script_path}"'
            winreg.SetValueEx(key, "LootRadar", 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, "LootRadar")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception as e:
        print(f"Error setting autorun registry key: {e}")


class SettingsDialog(QDialog):
    """
    Custom styled settings dialog for configuring startup behavior and exit-to-tray settings.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(340, 225)
        self.setStyleSheet(GLOBAL_QSS)

        self.settings = QSettings("LootRadar", "LootRadarApp")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("LootRadar Settings")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f172a;")
        layout.addWidget(title)

        # Checkboxes
        self.autorun_cb = QCheckBox("Run LootRadar on Windows Startup")
        self.autorun_cb.setStyleSheet("color: #334155; font-size: 13px;")
        layout.addWidget(self.autorun_cb)

        self.close_to_tray_cb = QCheckBox("Minimize to Tray on Window Close")
        self.close_to_tray_cb.setStyleSheet("color: #334155; font-size: 13px;")
        layout.addWidget(self.close_to_tray_cb)

        # Load values
        self.autorun_cb.setChecked(self.settings.value("autorun", False, type=bool))
        self.close_to_tray_cb.setChecked(self.settings.value("close_to_tray", True, type=bool))

        # Save Button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("Save Settings")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        # Attribution & License Footer
        footer_label = QLabel(
            'GPL-3.0 © 2026 isostra (Meguustudio) · '
            'Data powered by <a href="https://www.gamerpower.com/" style="color:#3b82f6;">GamerPower</a>'
        )
        footer_label.setOpenExternalLinks(True)
        footer_label.setWordWrap(True)
        footer_label.setStyleSheet("color: #64748b; font-size: 10px; margin-top: 4px;")
        layout.addWidget(footer_label)

    def save_settings(self):
        autorun = self.autorun_cb.isChecked()
        close_to_tray = self.close_to_tray_cb.isChecked()

        # Persist settings
        self.settings.setValue("autorun", autorun)
        self.settings.setValue("close_to_tray", close_to_tray)

        # Set system startup execution
        set_autorun(autorun)

        self.accept()


class StatusWidget(QWidget):
    """
    Centered status overlay that manages loading states and network errors
    with a retry button for high-quality error handling.
    """
    retry_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(15)

        self.message_label = QLabel("Initializing...")
        self.message_label.setStyleSheet("font-size: 15px; color: #475569; font-weight: bold;")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate progress spinner
        self.progress_bar.setFixedWidth(220)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                text-align: center;
                background-color: #f1f5f9;
                height: 6px;
            }
            QProgressBar::chunk {
                background-color: #3b82f6;
            }
        """)

        self.retry_btn = QPushButton("Retry Connection")
        self.retry_btn.setObjectName("refresh_btn")
        self.retry_btn.setFixedWidth(160)
        self.retry_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.retry_btn.setVisible(False)
        self.retry_btn.clicked.connect(self.retry_clicked.emit)

        layout.addWidget(self.message_label, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.progress_bar, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.retry_btn, 0, Qt.AlignmentFlag.AlignHCenter)

    def show_loading(self, message="Fetching giveaways..."):
        self.message_label.setText(message)
        self.progress_bar.setVisible(True)
        self.retry_btn.setVisible(False)

    def show_error(self, message):
        self.message_label.setText(f"Error loading giveaways:\n{message}")
        self.progress_bar.setVisible(False)
        self.retry_btn.setVisible(True)


class MainWindow(QMainWindow):
    """
    Main LootRadar App Window.
    Implements a responsive sidebar-content layout, asynchronous updates, and grid reflowing.
    """
    def __init__(self, image_manager):
        super().__init__()
        self.setWindowTitle("LootRadar")
        
        # Load window dimensions or fall back to default size
        self.settings = QSettings("LootRadar", "LootRadarApp")
        self.resize(1100, 750)
        if self.settings.value("geometry"):
            self.restoreGeometry(self.settings.value("geometry"))

        # Load wishlist item IDs (as a set of ints)
        self.wishlist_ids = set(self.settings.value("wishlist", [], type=int))

        # Resolve asset paths (parent of ui/ is lootradar_app/)
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.logo_path = os.path.join(self.base_dir, "assets", "icons", "logo.png")

        # Set Window Icon
        if os.path.exists(self.logo_path):
            self.setWindowIcon(QIcon(self.logo_path))

        # Application state variables
        self.all_items = []
        self.filtered_items = []
        self.cards = []
        self.current_cols = 0

        self.image_manager = image_manager
        self.setup_ui()
        self.setup_tray_icon()
        self.setStyleSheet(GLOBAL_QSS)

        # Setup periodic background check timer (ticking every 3 minutes)
        self.bg_timer = QTimer(self)
        self.bg_timer.timeout.connect(self.fetch_data_background)
        self.bg_timer.start(180000)

        # Setup real-time network status checker timer (ticking every 15 seconds)
        self.network_timer = QTimer(self)
        self.network_timer.timeout.connect(self.check_network)
        self.network_timer.start(15000)

        # Initial checks
        self.check_network()
        self.fetch_data()

        # Initialize optional developer trigger file watcher only when explicitly enabled
        if os.environ.get("LOOTRADAR_DEV_TRIGGER") == "1":
            self.setup_trigger_watcher()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- LEFT SIDEBAR (Width: 200px) ---
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(12)

        # Brand Logo (Top of sidebar)
        if os.path.exists(self.logo_path):
            logo_label = QLabel()
            logo_pixmap = QPixmap(self.logo_path)
            if not logo_pixmap.isNull():
                scaled_logo = logo_pixmap.scaled(60, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(scaled_logo)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sidebar_layout.addWidget(logo_label)

        # Sidebar Title (Styled with Rajdhani font)
        title_label = QLabel("LOOT RADAR")
        title_label.setObjectName("sidebar_title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Rajdhani", 20, QFont.Weight.Bold))
        sidebar_layout.addWidget(title_label)

        # Search Box (fixed at top, not scrollable)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText("Search giveaways...")
        self.search_input.textChanged.connect(self.apply_filters)
        sidebar_layout.addWidget(self.search_input)

        # Divider
        sep0 = QFrame()
        sep0.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        sidebar_layout.addWidget(sep0)

        # 1. SCROLLABLE FILTERS AREA
        filter_scroll = QScrollArea()
        filter_scroll.setObjectName("scroll_area")
        filter_scroll.setWidgetResizable(True)
        filter_scroll.setStyleSheet("background: transparent; border: none;")
        filter_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        scroll_container = QWidget()
        scroll_container.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_container)
        scroll_layout.setContentsMargins(0, 0, 5, 0)
        scroll_layout.setSpacing(12)

        # Platforms Header
        plat_header = QLabel("PLATFORMS")
        plat_header.setObjectName("sidebar_header")
        scroll_layout.addWidget(plat_header)

        # Platform Checkboxes
        self.steam_check = QCheckBox("Steam")
        self.epic_check = QCheckBox("Epic Games")
        self.gog_check = QCheckBox("GOG")
        self.ubisoft_check = QCheckBox("Ubisoft Connect")

        for cb in [self.steam_check, self.epic_check, self.gog_check, self.ubisoft_check]:
            cb.stateChanged.connect(self.apply_filters)
            scroll_layout.addWidget(cb)

        # Divider
        sep1 = QFrame()
        sep1.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        scroll_layout.addWidget(sep1)

        # Categories Header
        cat_header = QLabel("CATEGORIES")
        cat_header.setObjectName("sidebar_header")
        scroll_layout.addWidget(cat_header)

        # Category Checkboxes
        self.game_check = QCheckBox("Full Games")
        self.dlc_check = QCheckBox("DLC & Loot")
        self.early_check = QCheckBox("Early Access")
        self.other_check = QCheckBox("Others")

        for cb in [self.game_check, self.dlc_check, self.early_check, self.other_check]:
            cb.stateChanged.connect(self.apply_filters)
            scroll_layout.addWidget(cb)

        # Divider
        sep1_5 = QFrame()
        sep1_5.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        scroll_layout.addWidget(sep1_5)

        # Wishlist Filter Checkbox
        self.wishlist_only_check = QCheckBox()
        self.wishlist_only_check.setObjectName("wishlist_only_check")
        self.update_wishlist_checkbox_text()
        self.wishlist_only_check.stateChanged.connect(self.apply_filters)
        scroll_layout.addWidget(self.wishlist_only_check)

        scroll_layout.addStretch()
        filter_scroll.setWidget(scroll_container)
        sidebar_layout.addWidget(filter_scroll, 1)

        # 2. FIXED BOTTOM DOCKED BUTTONS & LABELS
        # Divider
        sep2 = QFrame()
        sep2.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        sidebar_layout.addWidget(sep2)

        # Clear filters button
        self.clear_btn = QPushButton("Clear Filters")
        self.clear_btn.setObjectName("clear_btn")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_filters)
        sidebar_layout.addWidget(self.clear_btn)

        # Refresh button
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setObjectName("refresh_btn")
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.fetch_data)
        sidebar_layout.addWidget(self.refresh_btn)

        # Divider
        sep3 = QFrame()
        sep3.setStyleSheet("background-color: #334155; max-height: 1px; border: none;")
        sidebar_layout.addWidget(sep3)

        # Settings, Total Count, and Network status bottom row
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(5)

        # Settings Button (Programmatically rendered original gear icon)
        self.settings_btn = QPushButton()
        self.settings_btn.setObjectName("settings_btn")
        self.settings_btn.setFixedWidth(32)
        self.settings_btn.setFixedHeight(32)
        self.settings_btn.setIcon(create_gear_icon(32, "#e2e8f0"))
        self.settings_btn.setIconSize(QSize(16, 16))
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setToolTip("Settings")
        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                border: 1px solid #475569;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #475569;
            }
        """)
        self.settings_btn.clicked.connect(self.open_settings)
        bottom_row.addWidget(self.settings_btn)
        
        self.total_label = QLabel("Total: 0")
        self.total_label.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: bold; margin-left: 5px;")
        bottom_row.addWidget(self.total_label)
        
        bottom_row.addStretch()
        
        self.status_indicator = QLabel()
        self.set_online_status(True)
        bottom_row.addWidget(self.status_indicator)
        
        sidebar_layout.addLayout(bottom_row)

        main_layout.addWidget(sidebar)

        # --- RIGHT MAIN AREA ---
        main_area = QWidget()
        main_area.setObjectName("main_content")
        main_area_layout = QVBoxLayout(main_area)
        main_area_layout.setContentsMargins(0, 0, 0, 0)
        main_area_layout.setSpacing(0)

        # Stacked layout for Loading Overlay vs Content
        self.stacked_widget = QStackedWidget()
        main_area_layout.addWidget(self.stacked_widget)

        # Page 1: Status Widget
        self.status_widget = StatusWidget()
        self.status_widget.retry_clicked.connect(self.fetch_data)
        self.stacked_widget.addWidget(self.status_widget)

        # Page 2: Scroll Area & Card Grid
        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("scroll_area")
        self.scroll_area.setWidgetResizable(True)

        self.grid_container = GridContentWidget(self)
        self.grid_container.setObjectName("grid_container")
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(20, 20, 20, 20)
        self.grid_layout.setSpacing(20)

        self.scroll_area.setWidget(self.grid_container)
        self.stacked_widget.addWidget(self.scroll_area)

        main_layout.addWidget(main_area)

    def setup_tray_icon(self):
        """Initializes the System Tray Integration using logo.png for notifications and settings."""
        self.tray_icon = QSystemTrayIcon(self)
        if os.path.exists(self.logo_path):
            self.tray_icon.setIcon(QIcon(self.logo_path))
        self.tray_icon.setToolTip("LootRadar")
        
        # Tray Context Menu
        tray_menu = QMenu()
        show_action = tray_menu.addAction("Show LootRadar")
        show_action.triggered.connect(self.showNormal)
        show_action.triggered.connect(self.activateWindow)
        
        quit_action = tray_menu.addAction("Exit App")
        quit_action.triggered.connect(self.exit_application)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.tray_icon.show()

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.showNormal()
                self.activateWindow()

    def check_network(self):
        """Silent background network check."""
        self.net_worker = NetworkCheckWorker()
        self.net_worker.status_checked.connect(self.set_online_status)
        self.net_worker.start()

    def set_online_status(self, is_online):
        """Updates the sidebar network connection indicator visual state."""
        if is_online:
            self.status_indicator.setText("● Online")
            self.status_indicator.setStyleSheet("color: #10b981; font-weight: bold; font-size: 11px;")
        else:
            self.status_indicator.setText("● Offline")
            self.status_indicator.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 11px;")

    def open_settings(self):
        """Opens settings dialog modal."""
        dialog = SettingsDialog(self)
        dialog.exec()

    def fetch_data(self):
        """Initiates background fetching of JSON data from the API."""
        self.status_widget.show_loading("Fetching giveaways from GamerPower API...")
        self.stacked_widget.setCurrentIndex(0)
        self.refresh_btn.setEnabled(False)

        self.fetch_worker = FetchDataWorker()
        self.fetch_worker.finished.connect(self.on_fetch_finished)
        self.fetch_worker.start()

    def on_fetch_finished(self, data, error):
        self.refresh_btn.setEnabled(True)
        if error:
            self.status_widget.show_error(error)
            self.set_online_status(False)
        else:
            self.all_items = data
            self.set_online_status(True)
            self.apply_filters()
            self.stacked_widget.setCurrentIndex(1)

    def fetch_data_background(self):
        """Silent periodic background monitor that detects new giveaways and shoots notifications."""
        self.bg_worker = FetchDataWorker()
        self.bg_worker.finished.connect(self.on_bg_fetch_finished)
        self.bg_worker.start()

    def on_bg_fetch_finished(self, data, error):
        print(f"[BG Check] Fetch completed. Data count: {len(data)}, Error: '{error}'")
        if error:
            print(f"[BG Check] Error fetching: {error}")
            self.set_online_status(False)
            return  # Fail silently in the background
            
        self.set_online_status(True)
        if not self.all_items:
            print("[BG Check] self.all_items is empty, skipping comparison.")
            return
            
        current_ids = {item.get("id") for item in self.all_items}
        new_items = [item for item in data if item.get("id") not in current_ids]
        print(f"[BG Check] Current IDs count: {len(current_ids)}, New items detected: {len(new_items)}")
        
        if new_items:
            # New giveaways detected! Shoot system tray balloon alert.
            if len(new_items) == 1:
                title = "New Giveaway Spotted!"
                message = f"'{new_items[0].get('title')}' is now FREE! (Worth {new_items[0].get('worth', 'N/A')})"
            else:
                title = f"{len(new_items)} New Giveaways Spotted!"
                message = f"New free games: {', '.join(x.get('title') for x in new_items[:2])}..."
                
            print(f"[BG Check] Firing tray notification. Title: '{title}', Message: '{message}'")
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 6000)
            
            # Merge and update UI list
            self.all_items = data
            self.apply_filters()
        else:
            print("[BG Check] No new items detected.")

    def apply_filters(self):
        """Filters the items based on search, platform check boxes, and category checkboxes."""
        # 1. Search Query
        search_query = self.search_input.text().lower().strip()

        # 2. Platforms Checklist
        selected_platforms = []
        if self.steam_check.isChecked():
            selected_platforms.append("steam")
        if self.epic_check.isChecked():
            selected_platforms.append("epic games")
        if self.gog_check.isChecked():
            selected_platforms.append("gog")
        if self.ubisoft_check.isChecked():
            selected_platforms.append("ubisoft connect")

        # 3. Categories Checklist
        selected_categories = []
        if self.game_check.isChecked():
            selected_categories.append("game")
        if self.dlc_check.isChecked():
            selected_categories.append("dlc")
        if self.early_check.isChecked():
            selected_categories.append("early access")
        if self.other_check.isChecked():
            selected_categories.append("other")

        self.filtered_items = []
        for item in self.all_items:
            item_id = item.get("id")
            
            # Wishlist Filter (AND criteria if checked)
            if self.wishlist_only_check.isChecked() and item_id not in self.wishlist_ids:
                continue

            # Match Search Query
            title = item.get("title", "").lower()
            desc = item.get("description", "").lower()
            if search_query and (search_query not in title and search_query not in desc):
                continue

            # Match Platforms (OR logic)
            plat_str = (item.get("platforms") or "").lower()
            if selected_platforms:
                platform_match = False
                for p in selected_platforms:
                    if p == "ubisoft connect":
                        if "ubisoft" in plat_str or "uplay" in plat_str:
                            platform_match = True
                            break
                    elif p in plat_str:
                        platform_match = True
                        break
                if not platform_match:
                    continue

            # Match Categories (OR logic)
            cat_str = (item.get("type") or "").lower()
            if selected_categories:
                category_match = False
                for c in selected_categories:
                    if c in cat_str:
                        category_match = True
                        break
                if not category_match:
                    continue

            self.filtered_items.append(item)

        self.total_label.setText(f"Total: {len(self.filtered_items)}")

        # Clear existing cards from grid
        self.clear_grid()

        # Build card widgets for the filtered items
        for item in self.filtered_items:
            card = GiveawayCard(
                item, 
                self.image_manager, 
                self.wishlist_ids, 
                self.toggle_wishlist
            )
            self.cards.append(card)

        # Force reflow calculation on grid layout
        self.current_cols = 0
        self.update_grid_layout()

    def clear_grid(self):
        """Cleans up and deletes all widgets currently inside the grid to prevent memory leaks."""
        for i in reversed(range(self.grid_layout.count())):
            item = self.grid_layout.takeAt(i)
            widget = item.widget()
            if widget:
                # Disconnect signals to avoid memory leaks
                try:
                    widget.image_manager.image_downloaded.disconnect(widget.on_image_downloaded)
                except (TypeError, RuntimeError):
                    pass
                widget.deleteLater()
        self.cards = []

    def toggle_wishlist(self, item_id):
        """Toggles the wishlist state of a giveaway ID, saves to settings, and updates UI."""
        if item_id in self.wishlist_ids:
            self.wishlist_ids.remove(item_id)
        else:
            self.wishlist_ids.add(item_id)

        # Save to QSettings
        self.settings.setValue("wishlist", list(self.wishlist_ids))
        self.update_wishlist_checkbox_text()

        # If we are currently showing wishlist only, refresh grid immediately
        if self.wishlist_only_check.isChecked():
            self.apply_filters()

    def update_wishlist_checkbox_text(self):
        """Updates the text of the wishlist checkbox to reflect the count in real-time."""
        count = len(self.wishlist_ids)
        self.wishlist_only_check.setText(f"Wishlist Only ❤️ ({count})")

    def update_grid_layout(self):
        """
        Calculates how many columns fit inside the scroll area viewport
        and dynamically arranges the card widgets accordingly.
        """
        if not self.cards:
            return

        width = self.scroll_area.viewport().width()
        available_width = max(300, width - 20)
        col_width = 280  # Card width (260) + margins & spacings
        cols = max(1, available_width // col_width)

        # Only reflow if column count has changed
        if cols == self.current_cols:
            return

        self.current_cols = cols

        # Temporarily pull widgets out of layout
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.takeAt(i)

        # Reset stretches
        for r in range(self.grid_layout.rowCount() + 2):
            self.grid_layout.setRowStretch(r, 0)
        for c in range(self.grid_layout.columnCount() + 2):
            self.grid_layout.setColumnStretch(c, 0)

        # Place card widgets into grid slots
        for index, card in enumerate(self.cards):
            row = index // cols
            col = index % cols
            self.grid_layout.addWidget(card, row, col, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        # Add expanding spacers at the right and bottom to keep cards nicely aligned top-left
        self.grid_layout.setColumnStretch(cols, 1)
        self.grid_layout.setRowStretch((len(self.cards) - 1) // cols + 1, 1)

    def on_content_resized(self):
        """Callback invoked whenever the scroll area container is resized."""
        self.update_grid_layout()

    def clear_filters(self):
        """Clears all checkboxes and the search bar input, resetting to all items."""
        self.search_input.clear()
        
        # Clear platforms checkboxes
        self.steam_check.setChecked(False)
        self.epic_check.setChecked(False)
        self.gog_check.setChecked(False)
        self.ubisoft_check.setChecked(False)
        
        # Clear categories checkboxes
        self.game_check.setChecked(False)
        self.dlc_check.setChecked(False)
        self.early_check.setChecked(False)
        self.other_check.setChecked(False)
        
        # Clear wishlist checkbox
        self.wishlist_only_check.setChecked(False)
        
        self.apply_filters()

    def exit_application(self):
        """Safely shuts down the background pool, hides tray and terminates app loop."""
        self.tray_icon.hide()
        QThreadPool.globalInstance().waitForDone(1000)
        QApplication.instance().quit()

    def closeEvent(self, event):
        """
        Intercepts window close events. If 'minimize to tray' is enabled,
        hides the window and runs the app silently in the background.
        """
        close_to_tray = self.settings.value("close_to_tray", True, type=bool)
        if close_to_tray and self.tray_icon.isVisible():
            self.hide()
            event.ignore()
        else:
            self.settings.setValue("geometry", self.saveGeometry()) # Save window geometry on true exit
            self.exit_application()

    def setup_trigger_watcher(self):
        """Initializes file-based trigger commands for simulating new giveaway notifications."""
        if getattr(sys, 'frozen', False):
            # When running as a packaged app, check inside _internal/trigger first, then fallback to root
            exec_dir = os.path.dirname(sys.executable)
            internal_trigger = os.path.join(exec_dir, "_internal", "trigger")
            if os.path.exists(internal_trigger):
                trigger_dir = internal_trigger
            else:
                trigger_dir = os.path.join(exec_dir, "trigger")
        else:
            # When running in development, it's relative to the package location
            root_dir = os.path.dirname(self.base_dir)
            trigger_dir = os.path.join(root_dir, "trigger")
            
        if not os.path.exists(trigger_dir):
            try:
                os.makedirs(trigger_dir)
            except Exception as e:
                print(f"Error creating trigger directory: {e}")
                return

        self.command_file = os.path.join(trigger_dir, "command.json")
        self.state_file = os.path.join(trigger_dir, "state.json")

        # Clean up any leftover command files from previous sessions
        if os.path.exists(self.command_file):
            try:
                os.remove(self.command_file)
            except Exception:
                pass

        self.trigger_watcher = QFileSystemWatcher(self)
        self.trigger_watcher.addPath(trigger_dir)
        self.trigger_watcher.directoryChanged.connect(self.on_trigger_directory_changed)

    def on_trigger_directory_changed(self, path):
        """Callback invoked when files are modified/created inside the trigger directory."""
        if os.path.exists(self.command_file):
            # A short delay to ensure the file is completely written (helps on some filesystems)
            QTimer.singleShot(100, self.process_trigger_command)

    def process_trigger_command(self):
        if not os.path.exists(self.command_file):
            return
        try:
            with open(self.command_file, "r") as f:
                data = json.load(f)
            
            # Immediately remove the command file to prevent infinite loops / multiple triggers
            try:
                os.remove(self.command_file)
            except Exception:
                pass
            
            action = data.get("action")
            if action == "take":
                self.trigger_take()
            elif action == "give":
                self.trigger_give()
        except Exception as e:
            print(f"Error reading or executing trigger command: {e}")

    def trigger_take(self):
        """Simulates removing the newest giveaway from current list."""
        if not self.all_items:
            print("Trigger Take: No items available to take.")
            return

        # Find newest item (highest id)
        newest_item = max(self.all_items, key=lambda x: x.get("id", 0))
        
        # Remove it from self.all_items
        self.all_items = [item for item in self.all_items if item.get("id") != newest_item.get("id")]
        
        # Write state to state.json for the trigger UI
        try:
            with open(self.state_file, "w") as f:
                json.dump({
                    "taken": True,
                    "item": newest_item
                }, f, indent=4)
        except Exception as e:
            print(f"Error writing trigger state: {e}")
            
        print(f"Trigger Take: Hidden giveaway '{newest_item.get('title')}' (ID: {newest_item.get('id')})")
        self.apply_filters()

    def trigger_give(self):
        """Simulates adding the newest giveaway back by calling background fetch."""
        print("Trigger Give: Running background fetch to restore hidden giveaway...")
        
        # Delete state.json file (or write taken: False)
        if os.path.exists(self.state_file):
            try:
                os.remove(self.state_file)
            except Exception:
                pass
                
        # Force run the background fetch check immediately
        self.fetch_data_background()
