# Copyright (C) 2026 isostra (Meguustudio)
# SPDX-License-Identifier: GPL-3.0-or-later

import math
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPixmap, QColor, QPainter, QPainterPath, QFont, QIcon

# Global QSS Stylesheet for modern, premium appearance
GLOBAL_QSS = """
QMainWindow {
    background-color: #f8fafc;
}

/* Sidebar Styles */
#sidebar {
    background-color: #1e293b;
    border-right: 1px solid #334155;
    min-width: 200px;
    max-width: 200px;
}

#sidebar_title {
    color: #f8fafc;
    font-size: 20px;
    font-weight: bold;
    margin-bottom: 25px;
    letter-spacing: 1px;
}

#sidebar_header {
    color: #94a3b8;
    font-size: 11px;
    font-weight: bold;
    margin-top: 20px;
    margin-bottom: 10px;
}

QCheckBox {
    color: #cbd5e1;
    spacing: 10px;
    font-size: 13px;
    padding: 6px 0px;
}

QCheckBox:hover {
    color: #f8fafc;
}

QCheckBox:checked {
    color: #38bdf8;
    font-weight: bold;
}

QPushButton#refresh_btn {
    background-color: #3b82f6;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 10px 16px;
    font-size: 13px;
    font-weight: bold;
}

QPushButton#refresh_btn:hover {
    background-color: #2563eb;
}

QPushButton#refresh_btn:pressed {
    background-color: #1d4ed8;
}

QPushButton#refresh_btn:disabled {
    background-color: #475569;
    color: #94a3b8;
}

QPushButton#clear_btn {
    background-color: transparent;
    color: #94a3b8;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}

QPushButton#clear_btn:hover {
    color: #f8fafc;
    border-color: #64748b;
    background-color: #334155;
}

QLineEdit#search_input {
    background-color: #334155;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    margin-bottom: 5px;
}
QLineEdit#search_input:focus {
    border-color: #38bdf8;
    background-color: #1e293b;
}
QLineEdit#search_input::placeholder {
    color: #94a3b8;
}

/* Main Area Styles */
#main_content {
    background-color: #f1f5f9;
}

#header_bar {
    background-color: #ffffff;
    border-bottom: 1px solid #e2e8f0;
    min-height: 60px;
    max-height: 60px;
}

#header_title {
    color: #0f172a;
    font-size: 18px;
    font-weight: bold;
}

#scroll_area {
    border: none;
    background-color: transparent;
}

#grid_container {
    background-color: transparent;
}

/* Card Styles */
#card {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}

#card_title {
    color: #1e293b;
    font-size: 13px;
    font-weight: bold;
}

#card_ends {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
}

#card_ends_label {
    color: #64748b;
    font-size: 9px;
    font-weight: bold;
}

#card_ends_val {
    color: #334155;
    font-size: 11px;
}

#claim_btn {
    background-color: #0ea5e9;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 10px;
    font-size: 13px;
    font-weight: bold;
}

#claim_btn:hover {
    background-color: #0284c7;
}

#claim_btn:pressed {
    background-color: #0369a1;
}

QPushButton#share_btn {
    background-color: #f1f5f9;
    color: #475569;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px;
    font-size: 13px;
    font-weight: bold;
}

QPushButton#share_btn:hover {
    background-color: #e2e8f0;
    color: #1e293b;
    border-color: #cbd5e1;
}

QPushButton#share_btn:pressed {
    background-color: #cbd5e1;
}

QPushButton#wish_btn {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 15px;
    font-size: 14px;
    padding: 0px;
    line-height: 30px;
    text-align: center;
}

QPushButton#wish_btn:hover {
    background-color: #f8fafc;
    border-color: #cbd5e1;
}

QPushButton#wish_btn:pressed {
    background-color: #cbd5e1;
}

/* ScrollBar Styles */
QScrollBar:vertical {
    border: none;
    background: #f1f5f9;
    width: 8px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    min-height: 20px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    border: none;
    background: none;
}

/* Sidebar ScrollBar Styles (Thinner and Darker) */
#sidebar QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 4px;
    margin: 0px;
}
#sidebar QScrollBar::handle:vertical {
    background: #475569;
    min-height: 20px;
    border-radius: 2px;
}
#sidebar QScrollBar::handle:vertical:hover {
    background: #64748b;
}
#sidebar QScrollBar::add-line:vertical, #sidebar QScrollBar::sub-line:vertical {
    border: none;
    background: none;
}
"""

def create_tray_icon_image():
    """Generates a high-quality temporary tray icon programmatically."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    
    # Draw blue circular background
    painter.setBrush(QColor("#3b82f6"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(2, 2, 28, 28)
    
    # Draw text 'LR' in white
    painter.setPen(QColor("#ffffff"))
    font = QFont("Segoe UI", 12, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "LR")
    painter.end()
    
    return QIcon(pixmap)


def create_gear_icon(size=32, color="#e2e8f0"):
    """Generates an original vector gear icon programmatically using QPainter."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    cx = size / 2.0
    cy = size / 2.0
    outer_r = size * 0.44
    inner_r = size * 0.32
    hole_r = size * 0.14
    teeth = 8

    gear_path = QPainterPath()
    gear_path.setFillRule(Qt.FillRule.OddEvenFill)

    points = []
    step = (2.0 * math.pi) / teeth
    for i in range(teeth):
        base = i * step
        # Trapezoidal tooth profile with smooth spacing
        angles_radii = [
            (base + step * 0.08, inner_r),
            (base + step * 0.22, outer_r),
            (base + step * 0.48, outer_r),
            (base + step * 0.62, inner_r),
        ]
        for angle, radius in angles_radii:
            points.append(QPointF(cx + radius * math.cos(angle), cy + radius * math.sin(angle)))

    gear_path.moveTo(points[0])
    for pt in points[1:]:
        gear_path.lineTo(pt)
    gear_path.closeSubpath()

    # Cut out center circle
    gear_path.addEllipse(QPointF(cx, cy), hole_r, hole_r)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color))
    painter.drawPath(gear_path)
    painter.end()

    return QIcon(pixmap)
