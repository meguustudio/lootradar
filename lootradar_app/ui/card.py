# Copyright (C) 2026 isostra (Meguustudio)
# SPDX-License-Identifier: GPL-3.0-or-later

import webbrowser
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton, QGraphicsDropShadowEffect, QApplication
)
from PyQt6.QtGui import QPixmap, QColor, QPainter, QPainterPath

class GridContentWidget(QWidget):
    """
    Custom content widget for the QScrollArea that forwards resizeEvents
    so the layout can be dynamically reflowed like a wrap layout.
    """
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.main_window.on_content_resized()


class GiveawayCard(QFrame):
    """
    Card widget representing a single giveaway.
    Includes a rounded thumbnail image, description, platforms, and a claim button.
    """
    def __init__(self, item, image_manager, wishlist_ids, on_wishlist_toggle, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFixedSize(260, 370)

        self.item = item
        self.image_manager = image_manager
        self.wishlist_ids = wishlist_ids
        self.on_wishlist_toggle = on_wishlist_toggle
        self.url = item.get("thumbnail", "")

        # Apply a premium drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # Thumbnail Label
        self.image_label = QLabel()
        self.image_label.setFixedSize(240, 135)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setObjectName("card_image")
        self.image_label.setStyleSheet("background-color: #cbd5e1; border-radius: 6px; color: #64748b;")
        layout.addWidget(self.image_label)

        # Floating Wishlist Heart Button (positioned absolutely on the top-right of the image)
        self.wish_btn = QPushButton(self)
        self.wish_btn.setObjectName("wish_btn")
        self.wish_btn.setGeometry(215, 15, 30, 30)
        self.wish_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.wish_btn.clicked.connect(self.toggle_wish)

        # Apply a soft drop shadow specifically to the floating heart button
        wish_shadow = QGraphicsDropShadowEffect(self.wish_btn)
        wish_shadow.setBlurRadius(8)
        wish_shadow.setXOffset(0)
        wish_shadow.setYOffset(2)
        wish_shadow.setColor(QColor(0, 0, 0, 30))
        self.wish_btn.setGraphicsEffect(wish_shadow)

        self.update_wish_icon()

        # Title Label
        self.title_label = QLabel(item.get("title", "Unknown Giveaway"))
        self.title_label.setObjectName("card_title")
        self.title_label.setWordWrap(True)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.title_label.setFixedHeight(40)
        layout.addWidget(self.title_label)

        # Row for worth and platforms
        meta_layout = QHBoxLayout()
        
        # Worth badge (Green pill)
        worth_str = item.get("worth", "N/A")
        self.worth_badge = QLabel(worth_str)
        self.worth_badge.setObjectName("card_worth")
        self.worth_badge.setStyleSheet("""
            background-color: #dcfce7;
            color: #15803d;
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 11px;
            font-weight: bold;
        """)
        meta_layout.addWidget(self.worth_badge)
        
        # Platforms text (Gray right-aligned)
        platforms_str = item.get("platforms", "N/A")
        self.platforms_label = QLabel(platforms_str)
        self.platforms_label.setObjectName("card_platforms")
        self.platforms_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.platforms_label.setStyleSheet("color: #64748b; font-size: 11px;")
        meta_layout.addWidget(self.platforms_label, 1)
        
        layout.addLayout(meta_layout)

        # Ends Date / Countdown Box
        self.ends_box = QFrame()
        self.ends_box.setObjectName("card_ends")
        ends_layout = QVBoxLayout(self.ends_box)
        ends_layout.setContentsMargins(8, 6, 8, 6)
        ends_layout.setSpacing(2)

        ends_title = QLabel("ENDS IN:")
        ends_title.setObjectName("card_ends_label")
        
        self.ends_val = QLabel("Calculating...")
        self.ends_val.setObjectName("card_ends_val")
        self.ends_val.setWordWrap(True)

        ends_layout.addWidget(ends_title)
        ends_layout.addWidget(self.ends_val)
        layout.addWidget(self.ends_box)

        # Buttons (Claim Now and Share)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.claim_btn = QPushButton("Claim Now")
        self.claim_btn.setObjectName("claim_btn")
        self.claim_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.claim_btn.clicked.connect(self.open_url)
        btn_layout.addWidget(self.claim_btn, 1)

        self.share_btn = QPushButton("Share 🔗")
        self.share_btn.setObjectName("share_btn")
        self.share_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.share_btn.clicked.connect(self.share_giveaway)
        btn_layout.addWidget(self.share_btn)

        layout.addLayout(btn_layout)

        # Set up real-time countdown timer
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self.update_countdown)
        self.countdown_timer.start(1000)
        self.update_countdown()

        # Connect image update signal and load thumbnail
        self.image_manager.image_downloaded.connect(self.on_image_downloaded)
        self.load_thumbnail()

    def toggle_wish(self):
        """Toggles the wishlist state and fires the callback function."""
        item_id = self.item.get("id")
        if item_id:
            self.on_wishlist_toggle(item_id)
            self.update_wish_icon()

    def update_wish_icon(self):
        """Sets the heart icon text depending on whether the item is in the wishlist."""
        item_id = self.item.get("id")
        if item_id in self.wishlist_ids:
            self.wish_btn.setText("❤️")
        else:
            self.wish_btn.setText("🤍")

    def update_countdown(self):
        """Calculates the remaining time and updates the countdown display dynamically."""
        end_date_str = self.item.get("end_date", "")
        if not end_date_str or end_date_str == "N/A":
            self.ends_val.setText("N/A")
            self.countdown_timer.stop()
            return
            
        try:
            # Parse GamerPower API date format: YYYY-MM-DD HH:MM:SS
            end_dt = datetime.strptime(end_date_str, "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            
            if now >= end_dt:
                self.ends_val.setText("Ended")
                self.ends_val.setStyleSheet("color: #ef4444; font-weight: bold;")
                self.countdown_timer.stop()
                return
                
            diff = end_dt - now
            days = diff.days
            hours, remainder = divmod(diff.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            if days > 0:
                time_str = f"{days}d {hours}h {minutes}m {seconds}s"
            elif hours > 0:
                time_str = f"{hours}h {minutes}m {seconds}s"
            else:
                time_str = f"{minutes}m {seconds}s"
                
            self.ends_val.setText(time_str)
            
            # Highlight with orange/red if less than 24 hours remain
            if days == 0:
                self.ends_val.setStyleSheet("color: #ea580c; font-weight: bold;")
            else:
                self.ends_val.setStyleSheet("color: #334155; font-weight: normal;")
        except Exception:
            # Fallback to static date text
            self.ends_val.setText(end_date_str)
            self.countdown_timer.stop()

    def load_thumbnail(self):
        pixmap = self.image_manager.get_image(self.url)
        if pixmap:
            self.set_thumbnail_pixmap(pixmap)
        else:
            self.image_label.setText("Loading Image...")

    def on_image_downloaded(self, url):
        if url == self.url:
            pixmap = self.image_manager.get_image(url)
            if pixmap:
                self.set_thumbnail_pixmap(pixmap)

    def set_thumbnail_pixmap(self, pixmap):
        # Scale to match standard thumbnail sizes with smooth transforms
        scaled = pixmap.scaled(240, 135, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
        rounded = self.get_rounded_pixmap(scaled, 6)
        self.image_label.setPixmap(rounded)
        self.image_label.setText("")

    def get_rounded_pixmap(self, pixmap, radius):
        """Returns a copy of the pixmap clipped to a rounded rectangle."""
        target = QPixmap(pixmap.size())
        target.fill(Qt.GlobalColor.transparent)

        painter = QPainter(target)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), radius, radius)
        painter.setClipPath(path)

        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        return target

    def open_url(self):
        url = self.item.get("open_giveaway_url", "")
        if url:
            webbrowser.open(url)

    def share_giveaway(self):
        """Copies a pre-formatted sharing string to the system clipboard with instant button feedback."""
        title = self.item.get("title", "Game Giveaway")
        worth = self.item.get("worth", "Free")
        url = self.item.get("open_giveaway_url", "")
        
        share_text = f"Hey! Check out this free game giveaway: {title} (Worth: {worth})! Claim it here: {url}"
        
        # Copy to Clipboard
        clipboard = QApplication.clipboard()
        clipboard.setText(share_text)
        
        # Show visual feedback
        self.share_btn.setText("Copied! ✓")
        self.share_btn.setStyleSheet("background-color: #dcfce7; color: #15803d; border-color: #bbf7d0;")
        
        # Revert button label after 2 seconds
        QTimer.singleShot(2000, self.reset_share_btn)

    def reset_share_btn(self):
        self.share_btn.setText("Share 🔗")
        self.share_btn.setStyleSheet("")  # Resets to global QSS styling
