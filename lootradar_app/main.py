import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QFontDatabase
from lootradar_app.managers import ImageManager
from lootradar_app.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Resolve assets paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    rajdhani_path = os.path.join(base_dir, "assets", "fonts", "Rajdhani-Bold.ttf")
    inter_path = os.path.join(base_dir, "assets", "fonts", "Inter_24pt-Regular.ttf")
    
    # 1. Load Inter font (and set as the default application font)
    if os.path.exists(inter_path):
        inter_id = QFontDatabase.addApplicationFont(inter_path)
        if inter_id != -1:
            inter_families = QFontDatabase.applicationFontFamilies(inter_id)
            if inter_families:
                app.setFont(QFont(inter_families[0], 9))
    else:
        # System font fallback if asset is missing
        app.setFont(QFont("Segoe UI", 9))
            
    # 2. Load Rajdhani font (registered globally, to be used for titles)
    if os.path.exists(rajdhani_path):
        QFontDatabase.addApplicationFont(rajdhani_path)
    
    # Initialize the shared image cache/downloader manager
    image_manager = ImageManager()
    
    window = MainWindow(image_manager)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
