import sys
import math
import os
from pdf2docx import Converter
from docx2pdf import convert as docx_to_pdf
from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QLabel
from PyQt6.QtCore import Qt, QPoint
from PIL import Image


class RadialConverterApp(QWidget):
    def __init__(self):
        super().__init__()
        # Konfigurasi windows
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAcceptDrops(True)
        self.resize(300, 300)

        self.current_file = None
        self.radial_buttons = []
        self.drag_pos = QPoint()

        # Kotak drop
        self.drop_zone = QLabel("Drop file\nhere", self)
        self.drop_zone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_zone.setGeometry(100, 100, 100, 100)
        self.drop_zone.setStyleSheet("""
            QLabel {
                background-color: rgba(30, 30, 40, 220);
                color: rgba(255, 255, 255, 210);
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 50px;
                font-weight: 500;
                font-size: 13px;
            }
        """)

        # Tombol tutup (X) di kanan atas
        self.close_btn = QPushButton("×", self)
        self.close_btn.setGeometry(182, 92, 22, 22)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(40, 40, 50, 180);
                color: rgba(255, 255, 255, 180);
                border: none;
                border-radius: 11px;
                font-size: 13px;
                font-weight: normal;
            }
            QPushButton:hover {
                background-color: rgba(200, 80, 80, 200);
            }
        """)
        self.close_btn.clicked.connect(self.close)

    # Fitur geser pop up dengan mouse
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    # Fitur drag n drop
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
            self.drop_zone.setStyleSheet(
                self.drop_zone.styleSheet().replace("#4facfe", "#00f2fe")
            )
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.drop_zone.setStyleSheet(
            self.drop_zone.styleSheet().replace("#00f2fe", "#4facfe")
        )

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            self.current_file = files[0]
            ext = os.path.splitext(self.current_file)[1].lower()
            self.show_radial_menu(ext)

    # Menu melingkar
    def show_radial_menu(self, ext):
        for btn in self.radial_buttons:
            btn.deleteLater()
        self.radial_buttons.clear()

        # Tentukan pilihan target konversi
        if ext in ['.png', '.jpg', '.jpeg', '.webp']:
            targets = ['PNG', 'JPG', 'WEBP', 'PDF', 'CMYK']
        elif ext == '.pdf':
            targets = ['DOCX', 'PNG']
        elif ext == '.docx':
            targets = ['PDF']
        else:
            self.drop_zone.setText("Format\nBelum\nDidukung")
            return

        self.drop_zone.setText(os.path.basename(self.current_file)[:8] + "..")

        # Hitung posisi melingkar dengan trigonometri
        center_x, center_y = 150, 150
        radius = 95
        angle_step = 360 / len(targets)

        for i, fmt in enumerate(targets):
            angle_rad = math.radians(i * angle_step - 90)  # Mulai dari atas
            bx = int(center_x + radius * math.cos(angle_rad)) - 30
            by = int(center_y + radius * math.sin(angle_rad)) - 30

            btn = QPushButton(fmt, self)
            btn.setGeometry(bx, by, 60, 60)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #4facfe;
                    color: #111;
                    border-radius: 30px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #00f2fe;
                }
            """)
            btn.clicked.connect(lambda checked, f=fmt: self.convert_file(f))
            btn.show()
            self.radial_buttons.append(btn)

    # Logika konversi
    def convert_file(self, target_fmt):
        if not self.current_file:
            return

        base, ext = os.path.splitext(self.current_file)
        output_path = f"{base}_converted.{target_fmt.lower()}"

        try:
            if ext.lower() in ['.png', '.jpg', '.jpeg', '.webp']:
                img = Image.open(self.current_file)
                if target_fmt == 'CMYK':
                    output_path = f"{base}_cmyk.jpg"  
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    img = img.convert('CMYK')
                    img.save(output_path)
                else:
                    if target_fmt in ['JPG', 'PDF'] and img.mode in ('RGBA', 'P'):
                        img = img.convert('RGB')
                    img.save(output_path)
                self.drop_zone.setText("Selesai!")

            elif ext.lower() == '.pdf' and target_fmt == 'DOCX':
                cv = Converter(self.current_file)
                cv.convert(output_path)
                cv.close()
                self.drop_zone.setText("Selesai!")

            elif ext.lower() == '.docx' and target_fmt == 'PDF':
                docx_to_pdf(self.current_file, output_path)
                self.drop_zone.setText("Selesai!")

            else:
                self.drop_zone.setText(f"To {target_fmt}\n(Belum ada)")

        except Exception as e:
            print("Error:", e)
            self.drop_zone.setText("Gagal!")

        # Sembunyikan menu melingkar setelah klik
        for btn in self.radial_buttons:
            btn.deleteLater()
        self.radial_buttons.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RadialConverterApp()
    window.show()
    sys.exit(app.exec())