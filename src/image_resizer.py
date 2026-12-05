# Image Resizer v1.0.0
# Copyright (C) 2026 jupeso70
# SPDX-License-Identifier: GPL-3.0-only

import sys
import os
from PyQt5.QtGui import QIcon
from pathlib import Path
from PIL import Image, ImageOps
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QSpinBox, QProgressBar,
    QMessageBox, QCheckBox, QComboBox)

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
        self.setWindowTitle("Image Resizer v1.0.0")
        self.setWindowIcon(QIcon(str(Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "pics" / "icon.ico")))
        self.resize(620, 470)
        layout = QVBoxLayout(self)
        self.source = QLineEdit()
        self.target = QLineEdit()
        for label, field in [("Source folder", self.source), ("Destination folder", self.target)]:
            layout.addWidget(QLabel(label))
            row = QHBoxLayout()
            row.addWidget(field)
            button = QPushButton("Browse...")
            button.clicked.connect(lambda _, f=field: self.browse(f))
            row.addWidget(button)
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
        self.progress = QProgressBar()
        layout.addWidget(self.progress)
        self.start = QPushButton("Resize Images")
        self.start.clicked.connect(self.resize_images)
        layout.addWidget(self.start)
        self.status = QLabel("Ready")
        layout.addWidget(self.status)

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

    def resize_images(self):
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
        self.setEnabled(False)
        done = skipped = 0
        errors = []
        before = after = 0
        try:
            for i, f in enumerate(files, 1):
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
                self.progress.setValue(i)
                self.status.setText(f"{i}/{len(files)}: {f.name}")
                QApplication.processEvents()
        finally:
            self.setEnabled(True)
            self.start.setEnabled(True)
        summary = (f"Resized: {done}\nSkipped (already exists): {skipped}\n"
                   f"Errors: {len(errors)}\n"
                   f"Original size: {before/1e6:.2f} MB\n"
                   f"New size: {after/1e6:.2f} MB\n"
                   f"Space saved: {(before-after)/1e6:.2f} MB "
                   f"({100*(before-after)/before if before else 0:.2f} %)")
        self.status.setText(f"Finished: {done} resized, {skipped} skipped, {len(errors)} errors")
        msg = QMessageBox(self)
        msg.setWindowTitle("Finished")
        msg.setText(summary)
        if errors:
            msg.setDetailedText("\n".join(errors))
        msg.exec_()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageResizer()
    window.show()
    sys.exit(app.exec_())
