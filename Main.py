import sys
import math
import os
import pymupdf
from pdf2docx import Converter
from docx2pdf import convert as docx_to_pdf
from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QLabel
from PyQt6.QtCore import Qt, QPoint, QRect, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve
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

        self.current_files = []
        self.source_folder = None
        self.radial_buttons = []
        self.animations = []
        self.drag_pos = QPoint()

        # Kotak drop (dark glass minimalis)
        self.drop_zone = QLabel("Drop file\nhere", self)
        self.drop_zone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_zone.setGeometry(100, 100, 100, 100)
        self.drop_zone.setStyleSheet("""
            QLabel {
                background-color: rgba(25, 25, 30, 220);
                color: rgba(255, 255, 255, 210);
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 50px;
                font-weight: 500;
                font-size: 13px;
            }
        """)

        # Tombol tutup (X) tipis & mepet kanan atas lingkaran
        self.close_btn = QPushButton("×", self)
        self.close_btn.setGeometry(182, 92, 22, 22)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(40, 40, 50, 180);
                color: rgba(255, 255, 255, 180);
                border: 1px solid rgba(255, 255, 255, 60);
                border-radius: 11px;
                font-size: 13px;
                font-weight: normal;
            }
            QPushButton:hover {
                background-color: rgba(200, 80, 80, 200);
                color: white;
            }
        """)
        self.close_btn.clicked.connect(self.close)

    # Buat nama unik (1), (2), dst. agar tidak menimpa file/folder yang sudah ada
    def get_unique_path(self, path):
        if not os.path.exists(path):
            return path
        base, ext = os.path.splitext(path)
        counter = 1
        while os.path.exists(f"{base} ({counter}){ext}"):
            counter += 1
        return f"{base} ({counter}){ext}"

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
                self.drop_zone.styleSheet().replace(
                    "rgba(255, 255, 255, 50)", "rgba(255, 255, 255, 180)"
                )
            )
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.drop_zone.setStyleSheet(
            self.drop_zone.styleSheet().replace(
                "rgba(255, 255, 255, 180)", "rgba(255, 255, 255, 50)"
            )
        )

    def dropEvent(self, event):
        raw_paths = [u.toLocalFile() for u in event.mimeData().urls()]
        if not raw_paths:
            return

        collected_files = []
        valid_img_exts = ('.png', '.jpg', '.jpeg', '.webp')
        self.source_folder = None

        for path in raw_paths:
            if os.path.isdir(path):
                self.source_folder = path
                # Jika yang di-drag adalah folder, ambil semua gambar di dalamnya
                for name in sorted(os.listdir(path)):
                    full_path = os.path.join(path, name)
                    if os.path.isfile(full_path) and name.lower().endswith(valid_img_exts):
                        collected_files.append(full_path)
            else:
                collected_files.append(path)

        if collected_files:
            self.current_files = collected_files
            ext = os.path.splitext(self.current_files[0])[1].lower()
            self.show_radial_menu(ext)
        else:
            self.drop_zone.setText("Folder\nKosong /\nTdk Didukung")

    # Menu melingkar dengan animasi pop
    def show_radial_menu(self, ext):
        for btn in self.radial_buttons:
            btn.deleteLater()
        self.radial_buttons.clear()
        self.animations.clear()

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

        if len(self.current_files) > 1:
            self.drop_zone.setText(f"{len(self.current_files)} file")
        else:
            self.drop_zone.setText(os.path.basename(self.current_files[0])[:8] + "..")

        # Hitung posisi melingkar dengan trigonometri
        center_x, center_y = 150, 150
        radius = 95
        angle_step = 360 / len(targets)

        anim_group = QParallelAnimationGroup(self)

        for i, fmt in enumerate(targets):
            angle_rad = math.radians(i * angle_step - 90)  # Mulai dari atas
            bx = int(center_x + radius * math.cos(angle_rad)) - 30
            by = int(center_y + radius * math.sin(angle_rad)) - 30

            btn = QPushButton(fmt, self)
            start_rect = QRect(bx + 30, by + 30, 0, 0)
            end_rect = QRect(bx, by, 60, 60)

            btn.setGeometry(start_rect)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(40, 40, 48, 230);
                    color: rgba(255, 255, 255, 220);
                    border: 1px solid rgba(255, 255, 255, 60);
                    border-radius: 30px;
                    font-weight: 500;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 220);
                    color: #18181b;
                }
            """)
            btn.clicked.connect(lambda checked, f=fmt: self.convert_file(f))
            btn.show()
            self.radial_buttons.append(btn)

            # Animasi pop (membesar dari titik tengahnya sendiri)
            anim = QPropertyAnimation(btn, b"geometry")
            anim.setDuration(220)
            anim.setStartValue(start_rect)
            anim.setEndValue(end_rect)
            anim.setEasingCurve(QEasingCurve.Type.OutBack)
            anim_group.addAnimation(anim)

        self.animations.append(anim_group)
        anim_group.start()

    # Logika konversi
    def convert_file(self, target_fmt):
        if not self.current_files:
            return

        first_file = self.current_files[0]
        base, ext = os.path.splitext(first_file)
        output_path = f"{base}_converted.{target_fmt.lower()}"

        try:
            # Banyak gambar -> gabung jadi 1 PDF
            if len(self.current_files) > 1 and target_fmt == 'PDF' and ext.lower() in ['.png', '.jpg', '.jpeg', '.webp']:
                images = []
                for f in self.current_files:
                    img = Image.open(f)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    images.append(img)

                if self.source_folder:
                    folder_path = os.path.normpath(self.source_folder)
                    output_path = f"{folder_path}.pdf"
                else:
                    output_path = f"{base}_merged.pdf"

                output_path = self.get_unique_path(output_path)
                images[0].save(
                    output_path,
                    save_all=True,
                    append_images=images[1:]
                )
                self.drop_zone.setText("Selesai!")

            # Gambar tunggal atau konversi massal ke format gambar lain
            elif ext.lower() in ['.png', '.jpg', '.jpeg', '.webp']:
                for f in self.current_files:
                    b, _ = os.path.splitext(f)
                    img = Image.open(f)
                    if target_fmt == 'CMYK':
                        out = self.get_unique_path(f"{b}_cmyk.jpg")
                        if img.mode in ('RGBA', 'LA', 'P'):
                            img = img.convert('RGB')
                        img = img.convert('CMYK')
                        img.save(out)
                    else:
                        out = self.get_unique_path(f"{b}_converted.{target_fmt.lower()}")
                        if target_fmt in ['JPG', 'PDF'] and img.mode in ('RGBA', 'P'):
                            img = img.convert('RGB')
                        img.save(out)
                self.drop_zone.setText("Selesai!")

            elif ext.lower() == '.pdf' and target_fmt == 'DOCX':
                output_path = self.get_unique_path(output_path)
                cv = Converter(first_file)
                cv.convert(output_path)
                cv.close()
                self.drop_zone.setText("Selesai!")

            elif ext.lower() == '.pdf' and target_fmt == 'PNG':
                doc = pymupdf.open(first_file)
                if len(doc) == 1:
                    page = doc.load_page(0)
                    pix = page.get_pixmap(dpi=150)
                    out_img = self.get_unique_path(f"{base}_converted.png")
                    pix.save(out_img)
                else:
                    output_folder = self.get_unique_path(base)
                    os.makedirs(output_folder, exist_ok=True)
                    nama_pdf = os.path.basename(base)
                    for i, page in enumerate(doc):
                        pix = page.get_pixmap(dpi=150)
                        out_img = os.path.join(output_folder, f"{nama_pdf}_page_{i + 1}.png")
                        pix.save(out_img)
                doc.close()
                self.drop_zone.setText("Selesai!")

            elif ext.lower() == '.docx' and target_fmt == 'PDF':
                output_path = self.get_unique_path(output_path)
                docx_to_pdf(first_file, output_path)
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