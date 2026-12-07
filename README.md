# Image Resizer

![Version](https://img.shields.io/badge/version-1.1.0-blue)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![GUI](https://img.shields.io/badge/GUI-PyQt5-green)
[![License](https://img.shields.io/badge/license-GPL--3.0-orange)](LICENSE)
[![Release](https://img.shields.io/github/v/release/jupeso70/image-resizer?color=brightgreen)](https://github.com/jupeso70/image-resizer/releases/latest)

Image Resizer is a lightweight desktop application for batch resizing images while preserving their original aspect ratio. It provides a graphical user interface built with PyQt5 and uses Pillow for image processing.

The application is designed for reducing the resolution and storage requirements of photos without modifying the original files.

<p align="left">
  <img src="pics/screenshot_main_gui.png"
       alt="Image Resizer main interface"
       width="500">
</p>

Screenshots show the updated v1.1.0 interface.

## Features

- Batch resize images from a selected source folder.
- Four resize modes: percentage, target width, target height, and maximum width and height.
- Automatic aspect ratio preservation without cropping or stretching.
- Optional prevention of image enlargement (enabled by default).
- Adjustable JPEG and WebP quality (1–100).
- Optional recursive processing with folder structure preservation.
- Optional EXIF metadata preservation for supported formats.
- High-quality LANCZOS resampling.
- Progress bar, processing status, elapsed time and estimated time remaining (ETA).
- Cancel batch processing while retaining completed images.
- Automatic restoration of folder paths, resize settings and window geometry.
- Summary of processed, skipped and failed images, including storage savings in MB and percent.
- Original files remain unchanged; existing destination files are skipped.
- Custom application icon and Windows executable build script.

## Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <b>Resize options</b>
    </td>
    <td align="center" width="50%">
      <b>Batch resizing results</b>
    </td>
  </tr>
  <tr>
    <td>
      <img src="pics/screenshot_processing_resize_options.png"
           alt="Resize options" width="100%">
    </td>
    <td>
      <img src="pics/screenshot_results.png"
           alt="Batch resizing results" width="100%">
    </td>
  </tr>
</table>

## New in v1.1.0

- Mint-green interface, two-tone Segoe UI heading and graphical banner.
- Help and Settings menus, About dialog and saved settings.
- Restore default resize settings while retaining folder paths.
- Cancel processing, elapsed time, ETA and cancellation summary.

## Supported image formats

| Format | Extensions |
| --- | --- |
| JPEG | `.jpg`, `.jpeg` |
| PNG | `.png` |
| BMP | `.bmp` |
| TIFF | `.tif`, `.tiff` |
| WebP | `.webp` |

Multi-frame images, including animated WebP and multi-page TIFF files, are not supported.

## Requirements

- Windows 10/11 (target platform)
- Python 3.9 or newer for running from source (a version compatible with the installed dependencies)
- PyQt5
- Pillow
- PyInstaller (only required for building the executable)

## Installation

Open a terminal in the project directory and install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the application:

```powershell
python src/image_resizer.py
```

## Usage

1. Select the **Source folder** containing the original images.
2. Select the **Destination folder**. By default, selecting a source folder suggests a `Resized` subfolder.
3. Choose the **Resize mode** and enter the desired percentage or pixel dimensions.
4. Adjust JPEG / WebP quality if needed.
5. Select optional settings for upscaling, subfolders and EXIF metadata.
6. Click **Resize Images**.
7. Optionally click **Cancel** to stop after the current image.
8. Review the processing summary, including unprocessed images if cancelled.

The source and destination must be different folders. Existing destination files are not overwritten. Use a new or empty destination folder when repeating a resize with different settings.

### Resize modes

Example for an original image of 6000 × 4000 pixels:

| Mode | Setting | Result |
| --- | --- | --- |
| Percentage | 80% | 4800 × 3200 px |
| Target width | 1920 px | 1920 × 1280 px |
| Target height | 1080 px | 1620 × 1080 px |
| Maximum width and height | 1920 × 1080 px | 1620 × 1080 px |

Maximum width and height defines a bounding box, not an exact output resolution. The image is fitted inside the box while preserving its aspect ratio, subject to integer pixel rounding.

### Default settings

| Setting | Default |
| --- | --- |
| Resize mode | Percentage |
| Image size | 80% |
| Target width | 1920 px |
| Target height | 1080 px |
| JPEG / WebP quality | 90 |
| Prevent enlargement | Enabled |
| Include subfolders | Disabled |
| Preserve EXIF metadata | Enabled |

### Image quality and metadata

The percentage setting controls image dimensions, not the file size. For example, resizing to 80% of the original width and height reduces the pixel count to approximately 64% of the original. Actual file size depends on image content, format and compression settings.

The quality setting applies to JPEG and WebP output. A value of 90 is a useful starting point for balancing quality and storage requirements.

EXIF preservation is supported for JPEG, PNG and WebP where metadata is available. EXIF may include capture dates, camera information and GPS coordinates. Disabling the option is not a guarantee that every type of metadata has been removed. ICC color profiles are retained where available.

## Build a standalone Windows executable

Run the included script from the project directory:

```powershell
.\build_exe.bat
```

Alternatively, build manually:

```powershell
python -m pip install -r requirements.txt
python -m PyInstaller --version-file version_info.txt --onefile --noconsole --name ImageResizer --icon=pics/icon.ico --add-data "pics/icon.ico;pics" --add-data "pics/image_resizer.png;pics" --add-data "pics/resizer_banner.png;pics" --add-data "USER_GUIDE.md;." --add-data "LICENSE;." src/image_resizer.py
```

The executable is created at:

```text
dist/ImageResizer.exe
```

The executable can run on a compatible Windows computer without a separate Python installation. Before distributing binaries, complete the checks in [Third-party notices](THIRD_PARTY_NOTICES.md) and test on a clean Windows system.

## Project structure

```text
Image_resizer/
├── src/
│   └── image_resizer.py
├── pics/
│   ├── icon.ico
│   ├── image_resizer.png
│   ├── resizer_banner.png
│   └── screenshot_*.png
├── build_exe.bat
├── requirements.txt
├── README.md
├── USER_GUIDE.md
├── version_info.txt
├── LICENSE
├── .gitignore
├── CHANGELOG.md
└── THIRD_PARTY_NOTICES.md
```

## Technologies

- **Python** — application logic
- **PyQt5** — graphical user interface
- **Pillow** — image processing and resampling
- **PyInstaller** — standalone executable packaging

## Version history

### v1.1.0 — GUI and usability improvements

- Updated graphical interface and About dialog.
- Persistent settings and folder paths.
- Batch cancellation, elapsed time and ETA.

### v1.0.0 — Initial public release

- Batch image resizing with percentage and pixel-based modes.
- Adjustable compression quality and optional upscaling prevention.
- Recursive folder processing and optional EXIF preservation.
- Processing progress, error reporting and storage savings summary.
- Windows executable build support.

## Feedback

Bug reports and feature suggestions are welcome through [GitHub Issues](https://github.com/jupeso70/image-resizer/issues).

See the [User Guide](USER_GUIDE.md) and [Changelog](CHANGELOG.md) for more information.

## License

Image Resizer is free and open-source software licensed under GPL-3.0-only. You are free to download, use, study, modify, build and redistribute it under the terms of the license. See [LICENSE](LICENSE). The software is provided without warranty.

Copyright (C) 2026 [jupeso70](https://github.com/jupeso70).

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before distributing binaries.

### About Image Resizer

<p align="left">
  <img src="pics/screenshot_about.png" alt="About Image Resizer v1.1.0" width="420">
</p>
