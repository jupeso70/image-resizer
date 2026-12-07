# Image Resizer v1.1.0 — User Guide

## Getting started

Run `python src/image_resizer.py` after installing the dependencies with `python -m pip install -r requirements.txt`, or build locally using `build_exe.bat`.

## Resize images

1. Select the source folder and a different destination folder. Browsing for a source suggests a `Resized` subfolder.
2. Choose percentage, target width, target height or maximum width and height. Aspect ratio is preserved.
3. Set JPEG/WebP quality and optional enlargement prevention, recursive processing and EXIF preservation.
4. Click **Resize Images**. The progress bar, elapsed time, ETA and current filename show progress.
5. To stop, click **Cancel**. The current image finishes before processing stops; completed images remain available.
6. Review the summary of resized, skipped, failed and unprocessed images, storage savings and elapsed time.

Existing destination files are skipped. Original images remain unchanged. Supported formats are JPEG, PNG, BMP, TIFF and WebP; multi-frame images are not supported.

## Settings and help

Settings and window geometry are saved when the application closes normally. **Settings → Restore default settings** resets resize options but retains folder paths. **Help** provides the user guide, GitHub repository, license and About dialog.

## License

GPL-3.0-only. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
