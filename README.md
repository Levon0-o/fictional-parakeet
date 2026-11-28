# GeoHelper

GeoHelper is a Windows desktop app for **post-round review of GeoGuessr screenshots**.
It ranks broad country candidates with a local StreetCLIP model and can estimate
a broad directional region for the leading country. OCR can extract visible text
from signs for manual verification.

## What it does

- Opens PNG, JPG, JPEG, WEBP and BMP screenshots.
- **Quick:** ranks five likely country candidates.
- **Region:** ranks countries and estimates north / south / east / west / central
  within the leading country.
- **Clues:** extracts visible text with Tesseract OCR.
- **Deep:** combines country ranking, broad region estimate, OCR and image checks.
- Runs the AI model locally after its first download. Your screenshot is not
  uploaded to an inference API by this app.

## Important limitations

- StreetCLIP is a general open-domain geolocation model, not a GeoGuessr-specific
  guarantee. Results can be wrong, especially for unusual camera views, rural
  scenes, poor weather, blurry images or countries underrepresented in training.
- Scores are relative comparisons among the candidates shown. They are **not**
  calibrated probabilities or a promise that the first result is correct.
- Directional-region results are experimental and should be treated as a clue,
  not a confirmed answer.
- The model's training coverage is not uniform; its model card notes that the
  training set is biased toward western countries and excludes India and China.
- Use only for post-round review and geography learning. No live-game traffic,
  opponent tracking, exact coordinates or exact-pin output is included.

## Requirements

- Windows 10/11, 64-bit.
- Python 3.10–3.12 recommended.
- At least 8 GB RAM; 16 GB or more recommended.
- At least 6 GB of free disk space for packages, temporary downloads and the model cache.
- Internet connection for the one-time model download.
- CPU works. A compatible NVIDIA GPU can accelerate inference.

## Install on Windows

1. Install 64-bit Python 3.11 from https://www.python.org/downloads/.
   During setup, enable **Add Python to PATH**.
2. Download this repository as a ZIP and extract it, or clone it with Git.
3. Open Command Prompt in the extracted folder.
4. Create and activate a virtual environment:

   ```bat
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```

5. Install the app and AI dependencies:

   ```bat
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Optional OCR setup: install the Tesseract OCR application for Windows and
   ensure `tesseract.exe` is available on PATH. The AI scan works without OCR.
7. Launch:

   ```bat
   python app.py
   ```

The first Quick, Region or Deep scan downloads the StreetCLIP model (roughly
1.7 GB). Later scans reuse the cached model. The first run may take several
minutes depending on your internet connection and hardware.

## Run the offline tests

From the project folder with the virtual environment active:

```bat
python -m unittest discover -s tests -v
```

These tests cover local image loading and image-stat calculations. They do not
benchmark or certify the model's geographic accuracy.

## Build a Windows executable

After the app works from Python:

1. Run `build_exe.bat`.
2. The executable will be created under `dist\GeoHelper\GeoHelper.exe`.

The model weights are not bundled into the executable; they are downloaded
on first AI use and cached separately. The target PC still needs internet for
that first model download. Test the packaged build on the target Windows PC.

## Model and license

GeoHelper uses [StreetCLIP](https://huggingface.co/geolocal/StreetCLIP), whose
model card lists a Creative Commons Attribution-NonCommercial 4.0 license.
Review that license before any commercial distribution. GeoHelper is an
independent community project and is not affiliated with GeoGuessr or the
StreetCLIP authors.

## Project files

- `app.py` — desktop interface and background scan worker
- `scanner.py` — image preparation, OCR and StreetCLIP inference
- `requirements.txt` — Python dependencies
- `build_exe.bat` — PyInstaller packaging helper
- `run.bat` — Windows launcher
