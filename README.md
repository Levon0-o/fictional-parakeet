# GeoHelper

A lightweight desktop tool for reviewing GeoGuessr screenshots after a round.
It extracts visible text with optional OCR and reports basic image properties
to help organise manual geography clues.

## Features

- Upload PNG, JPG, WEBP or BMP screenshots.
- Quick, Region, Clues and Deep scan modes.
- Optional OCR text extraction using Tesseract.
- Local desktop interface; the screenshot is processed on your machine.
- No live-game overlay, telemetry interception, opponent tracking, coordinates
  or exact-location output.

## Scan modes

| Mode | What it does |
| --- | --- |
| Quick | Basic image checks and OCR text extraction. |
| Region | OCR plus a reminder to evaluate broad geographic clues. |
| Clues | Image properties and a checklist of visible geography clues. |
| Deep | Combines OCR and image checks with interpretation cautions. |

The first version is an evidence-extraction tool, not a trained country
classifier. It does not claim that brightness, colour or OCR alone can identify
a country or region.

## Windows setup

1. Install Python 3.11 or newer from https://www.python.org/downloads/.
2. Open Command Prompt in this folder.
3. Create and activate a virtual environment:

   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install Python packages:

   ```bat
   pip install -r requirements.txt
   ```

5. For OCR, install the Tesseract OCR application for Windows. Make sure
   `tesseract.exe` is available on PATH.
6. Start the app:

   ```bat
   python app.py
   ```

If Tesseract is not installed, the app still opens and reports that OCR is
unavailable.

## Project structure

- `app.py` — desktop interface
- `scanner.py` — image inspection and OCR
- `requirements.txt` — Python dependencies
