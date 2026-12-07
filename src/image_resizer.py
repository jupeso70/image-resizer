# Image Resizer v1.1.0
# Copyright (C) 2026 jupeso70
# SPDX-License-Identifier: GPL-3.0-only

import sys
import os
import time
from PyQt5.QtGui import QIcon, QPixmap, QDesktopServices
from PyQt5.QtCore import Qt, QSettings, QUrl
from pathlib import Path
from PIL import Image, ImageOps
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QSpinBox, QProgressBar,
    QMessageBox, QCheckBox, QComboBox, QMenuBar, QDialog)

VERSION = "1.1.0"
PROJECT_URL = "https://github.com/jupeso70/image-resizer"

def asset(name):
    return str(Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "pics" / name)

STYLE = """
QWidget { background: #EAF5F0; color: #29483C; font-size: 13px; }
QLineEdit, QSpinBox, QComboBox { background: #F5FAF7; border: 1px solid #B6D4C4; border-radius: 4px; padding: 5px; }
QPushButton { background: #CDE5D8; border: 1px solid #9ABFAC; border-radius: 5px; padding: 7px 12px; }
QPushButton:hover { background: #B9DCC9; }
QPushButton:disabled { color: #82988D; }
QProgressBar { background: #D4E5DC; border: 1px solid #B6D4C4; border-radius: 4px; text-align: center; }
QProgressBar::chunk { background: #70AA8C; border-radius: 3px; }
QMenuBar, QMenu { background: #DCEDE4; }
QMenu::item:selected, QMenuBar::item:selected { background: #B9DCC9; }
"""

def resized_size(width, height, mode, percent, target_width, target_height, no_upscale=True):
    if mode == 0:
        ratio = percent / 100
    elif mode == 1:
        ratio = target_width / width
    elif mode == 2:
        ratio = target_height / height
    elif mode == 3:
        ratio = min(target_width / width, target_height / height)
    else:
        raise ValueError("Unknown resize mode")
    if no_upscale:
        ratio = min(1, ratio)
    return max(1, round(width * ratio)), max(1, round(height * ratio))

class ImageResizer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Image Resizer v{VERSION}")
        self.setWindowIcon(QIcon(str(Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "pics" / "icon.ico")))
        self.resize(720, 680)
        self.settings = QSettings("jupeso70", "ImageResizer")
        self.busy = False
        self.cancel_requested = False
        self.input_controls = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 14)
        layout.setSpacing(7)
        menu = QMenuBar(self)
        self.input_controls.append(menu)
        layout.setMenuBar(menu)
        menu.addMenu("File").addAction("Exit", self.close)
        menu.addMenu("Settings").addAction("Restore default settings", self.restore_defaults)
        help_menu = menu.addMenu("Help")
        help_menu.addAction("User Guide", self.open_user_guide)
        help_menu.addAction("GitHub Repository", lambda: QDesktopServices.openUrl(QUrl(PROJECT_URL)))
        help_menu.addAction("License", lambda: QDesktopServices.openUrl(QUrl("https://www.gnu.org/licenses/gpl-3.0.html")))
        help_menu.addAction("About Image Resizer", self.show_about)
        header = QHBoxLayout()
        heading = QLabel(
            '<div style="font-family: Segoe UI; font-size: 28pt; font-weight: 600;">'
            '<span style="color: #234E42;">Image</span> '
            '<span style="color: #419B83;">Resizer</span></div>'
            '<p style="font-family: Segoe UI; font-size: 12pt; '
            'font-weight: 400; color: #527568; margin-top: 6px;">'
            'Batch Image Processing</p>'
        )
        heading.setStyleSheet("background: transparent;")
        header.addWidget(heading, 1)
        banner = QLabel()
        banner.setPixmap(QPixmap(asset("resizer_banner.png")).scaled(420, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        header.addWidget(banner)
        layout.addLayout(header)
        self.source = QLineEdit()
        self.target = QLineEdit()
        for label, field in [("Source folder", self.source), ("Destination folder", self.target)]:
            layout.addWidget(QLabel(label))
            row = QHBoxLayout()
            row.addWidget(field)
            button = QPushButton("Browse...")
            button.clicked.connect(lambda _, f=field: self.browse(f))
            row.addWidget(button)
            self.input_controls.append(button)
            layout.addLayout(row)
        layout.addWidget(QLabel("Resize mode"))
        self.mode = QComboBox()
        self.mode.addItems(["Percentage (%)", "Target width (px)",
                            "Target height (px)", "Maximum width and height (px)"])
        layout.addWidget(self.mode)
        self.scale = QSpinBox()
        self.scale.setRange(1, 100)
        self.scale.setValue(80)
        self.scale.setSuffix(" %")
        self.width_px = QSpinBox()
        self.height_px = QSpinBox()
        for field, value in [(self.width_px, 1920), (self.height_px, 1080)]:
            field.setRange(1, 100000)
            field.setValue(value)
            field.setSuffix(" px")
        self.size_rows = []
        for label, field in [("New image size", self.scale), ("Width", self.width_px),
                             ("Height", self.height_px)]:
            row_widget = QWidget()
            row = QHBoxLayout(row_widget)
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(QLabel(label))
            row.addWidget(field)
            layout.addWidget(row_widget)
            self.size_rows.append(row_widget)
            field.valueChanged.connect(self.update_preview)
        self.no_upscale = QCheckBox("Do not enlarge smaller images")
        self.no_upscale.setChecked(True)
        layout.addWidget(self.no_upscale)
        layout.addWidget(QLabel("Aspect ratio is always preserved."))
        self.preview = QLabel()
        layout.addWidget(self.preview)
        self.mode.currentIndexChanged.connect(self.update_preview)
        self.no_upscale.toggled.connect(self.update_preview)
        self.update_preview()
        layout.addWidget(QLabel("JPEG / WebP quality"))
        self.quality = QSpinBox()
        self.quality.setRange(1, 100)
        self.quality.setValue(90)
        layout.addWidget(self.quality)
        self.recursive = QCheckBox("Include subfolders (preserve folder structure)")
        layout.addWidget(self.recursive)
        self.exif = QCheckBox("Preserve EXIF metadata (where supported)")
        self.exif.setChecked(True)
        layout.addWidget(self.exif)
        self.input_controls.extend([self.source, self.target, self.mode, self.scale,
                                    self.width_px, self.height_px, self.no_upscale,
                                    self.quality, self.recursive, self.exif])
        self.progress = QProgressBar()
        layout.addWidget(self.progress)
        self.start = QPushButton("Resize Images")
        self.start.clicked.connect(self.resize_images)
        self.timing = QLabel("Elapsed: 00:00:00 | ETA: --:--:--")
        layout.addWidget(self.timing)
        buttons = QHBoxLayout()
        buttons.addWidget(self.start)
        self.cancel = QPushButton("Cancel")
        self.cancel.setStyleSheet("QPushButton:enabled { background: #F2D8C0; color: #805333; border: 1px solid #C8AA8E; } QPushButton:enabled:hover { background: #EBC6A5; }")
        self.cancel.setEnabled(False)
        self.cancel.clicked.connect(self.request_cancel)
        buttons.addWidget(self.cancel)
        layout.addLayout(buttons)
        self.status = QLabel("Ready")
        layout.addWidget(self.status)
        self.restore_settings()

    def restore_settings(self):
        for key, field, default in [("source", self.source, ""), ("target", self.target, "")]:
            field.setText(self.settings.value(key, default, type=str))
        for key, field, default in [("scale", self.scale, 80), ("width", self.width_px, 1920), ("height", self.height_px, 1080), ("quality", self.quality, 90)]:
            field.setValue(self.settings.value(key, default, type=int))
        for key, field, default in [("no_upscale", self.no_upscale, True), ("recursive", self.recursive, False), ("exif", self.exif, True)]:
            field.setChecked(self.settings.value(key, default, type=bool))
        self.mode.setCurrentIndex(max(0, min(3, self.settings.value("mode", 0, type=int))))
        geometry = self.settings.value("geometry")
        if geometry is not None:
            self.restoreGeometry(geometry)
        self.update_preview()

    def restore_defaults(self):
        if QMessageBox.question(self, "Restore default settings", "Restore default resize settings?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self.mode.setCurrentIndex(0)
        self.scale.setValue(80)
        self.width_px.setValue(1920)
        self.height_px.setValue(1080)
        self.quality.setValue(90)
        self.no_upscale.setChecked(True)
        self.recursive.setChecked(False)
        self.exif.setChecked(True)
        self.update_preview()

    def closeEvent(self, event):
        if self.busy:
            event.ignore()
            return
        for key, value in {"source": self.source.text(), "target": self.target.text(), "mode": self.mode.currentIndex(), "scale": self.scale.value(), "width": self.width_px.value(), "height": self.height_px.value(), "quality": self.quality.value(), "no_upscale": self.no_upscale.isChecked(), "recursive": self.recursive.isChecked(), "exif": self.exif.isChecked(), "geometry": self.saveGeometry()}.items():
            self.settings.setValue(key, value)
        self.settings.sync()
        super().closeEvent(event)

    def open_user_guide(self):
        guide = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "USER_GUIDE.md"
        if guide.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(guide)))
        else:
            QDesktopServices.openUrl(QUrl(PROJECT_URL + "/blob/main/USER_GUIDE.md"))

    def show_about(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("About Image Resizer")
        dialog.setMinimumWidth(480)
        layout = QVBoxLayout(dialog)
        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)
        logo.setPixmap(QPixmap(asset("image_resizer.png")).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(logo)
        info = QLabel(f'<h2>Image Resizer v{VERSION}</h2><p>Batch Image Processing</p><p>Copyright © 2026 jupeso70</p><p><b>Free and Open-Source Software</b></p><p>Licensed under the GNU General Public License v3.0 (GPL-3.0-only).</p><p>Free to download, use, study, modify and redistribute under the terms of the GPL-3.0 license.</p><p>This software is provided without warranty.</p><p><a href="{PROJECT_URL}">GitHub Repository</a> | <a href="https://www.gnu.org/licenses/gpl-3.0.html">GPL-3.0 License</a></p>')
        info.setAlignment(Qt.AlignCenter)
        info.setWordWrap(True)
        info.setOpenExternalLinks(True)
        layout.addWidget(info)
        button = QPushButton("Close")
        button.clicked.connect(dialog.accept)
        layout.addWidget(button)
        dialog.exec_()

    def resize_settings(self):
        return (self.mode.currentIndex(), self.scale.value(), self.width_px.value(),
                self.height_px.value(), self.no_upscale.isChecked())

    def update_preview(self):
        mode = self.mode.currentIndex()
        for row, visible in zip(self.size_rows, [mode == 0, mode in (1, 3), mode in (2, 3)]):
            row.setVisible(visible)
        w, h = resized_size(6000, 4000, *self.resize_settings())
        self.preview.setText(f"Example: 6000 x 4000 -> {w} x {h} px")

    def browse(self, field):
        folder = QFileDialog.getExistingDirectory(self, "Select folder")
        if folder:
            field.setText(folder)
            if field is self.source:
                self.target.setText(str(Path(folder) / "Resized"))

    @staticmethod
    def format_time(seconds):
        hours, remainder = divmod(max(0, int(seconds)), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def request_cancel(self):
        if self.busy:
            self.cancel_requested = True
            self.cancel.setEnabled(False)
            self.status.setText("Cancelling after current image...")

    def resize_images(self):
        if self.busy:
            return
        if not self.source.text().strip() or not self.target.text().strip():
            QMessageBox.warning(self, "Error", "Select both folders.")
            return
        src = Path(self.source.text()).resolve()
        dst = Path(self.target.text()).resolve()
        if not src.is_dir() or src == dst or src.is_relative_to(dst):
            QMessageBox.warning(self, "Error", "Select a valid source and a different destination.")
            return
        try:
            files = []
            for root, dirs, names in os.walk(src):
                root = Path(root)
                dirs[:] = [d for d in dirs if not (root / d).is_symlink()
                           and (root / d).resolve() != dst]
                for name in names:
                    f = root / name
                    if not f.is_symlink() and f.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}:
                        files.append(f)
                if not self.recursive.isChecked():
                    break
            files.sort()
            dst.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            QMessageBox.warning(self, "Error", str(e))
            return
        if not files:
            QMessageBox.information(self, "Image Resizer", "No supported images found.")
            return
        settings = self.resize_settings()
        self.progress.setRange(0, len(files))
        self.progress.setValue(0)
        self.start.setEnabled(False)
        self.busy = True
        self.cancel_requested = False
        self.cancel.setEnabled(True)
        for control in self.input_controls:
            control.setEnabled(False)
        started = time.monotonic()
        processed = 0
        self.timing.setText("Elapsed: 00:00:00 | ETA: --:--:--")
        self.status.setText("Starting...")
        done = skipped = 0
        errors = []
        before = after = 0
        try:
            for i, f in enumerate(files, 1):
                QApplication.processEvents()
                if self.cancel_requested:
                    break
                out = dst / f.relative_to(src)
                try:
                    if out.exists():
                        skipped += 1
                    else:
                        out.parent.mkdir(parents=True, exist_ok=True)
                        if not out.resolve().is_relative_to(dst):
                            raise ValueError("Unsafe output path")
                        with Image.open(f) as original:
                            if getattr(original, "n_frames", 1) > 1:
                                raise ValueError("Multi-frame image not supported")
                            img = ImageOps.exif_transpose(original)
                            size = resized_size(*img.size, *settings)
                            if img.mode == "P":
                                img = img.convert("RGBA" if "transparency" in img.info else "RGB")
                            result = img.resize(size, Image.Resampling.LANCZOS)
                            opts = {}
                            if img.info.get("icc_profile"):
                                opts["icc_profile"] = img.info["icc_profile"]
                            if f.suffix.lower() in {".jpg", ".jpeg", ".webp"}:
                                opts["quality"] = self.quality.value()
                            if f.suffix.lower() in {".jpg", ".jpeg", ".webp", ".png"}:
                                exif = img.getexif()
                                if exif and self.exif.isChecked():
                                    exif.pop(40962, None)
                                    exif.pop(40963, None)
                                    opts["exif"] = exif.tobytes()
                            if not self.exif.isChecked():
                                result.info.pop("exif", None)
                                result.info.pop("Raw profile type exif", None)
                                if original.format in {"JPEG", "PNG", "WEBP"}:
                                    opts["exif"] = b""
                            with out.open("xb") as stream:
                                try:
                                    result.save(stream, format=original.format, **opts)
                                except Exception:
                                    stream.close()
                                    out.unlink(missing_ok=True)
                                    raise
                        before += f.stat().st_size
                        after += out.stat().st_size
                        done += 1
                except Exception as e:
                    errors.append(f"{f.name}: {e}")
                processed = i
                elapsed = time.monotonic() - started
                eta = elapsed / i * (len(files) - i)
                self.timing.setText(f"Elapsed: {self.format_time(elapsed)} | ETA: {self.format_time(eta)}")
                self.progress.setValue(i)
                self.status.setText(f"{i}/{len(files)}: {f.name}")
                QApplication.processEvents()
        finally:
            self.busy = False
            for control in self.input_controls:
                control.setEnabled(True)
            self.cancel.setEnabled(False)
            self.start.setEnabled(True)
        cancelled = processed < len(files) and self.cancel_requested
        elapsed_text = self.format_time(time.monotonic() - started)
        self.timing.setText(f"Elapsed: {elapsed_text} | ETA: {'--:--:--' if cancelled else '00:00:00'}")
        summary = (f"Resized: {done}\nSkipped (already exists): {skipped}\n"
                   f"Errors: {len(errors)}\n"
                   f"Original size: {before/1e6:.2f} MB\n"
                   f"New size: {after/1e6:.2f} MB\n"
                   f"Space saved: {(before-after)/1e6:.2f} MB "
                   f"({100*(before-after)/before if before else 0:.2f} %)")
        outcome = "Cancelled" if cancelled else "Finished"
        summary += f"\nElapsed time: {elapsed_text}\nNot processed: {len(files) - processed}"
        self.status.setText(f"{outcome}: {done} resized, {skipped} skipped, {len(errors)} errors")
        msg = QMessageBox(self)
        msg.setWindowTitle(outcome)
        msg.setText(summary)
        if errors:
            msg.setDetailedText("\n".join(errors))
        msg.exec_()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = ImageResizer()
    window.show()
    sys.exit(app.exec_())
