"""Offline screenshot clue extraction for GeoHelper.

This module deliberately reports observable clues rather than pretending to
identify an exact location. OCR requires the separate Tesseract executable.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from PIL import Image, ImageStat


@dataclass
class ScanResult:
    image_size: tuple[int, int]
    image_mode: str
    brightness: float
    saturation: float
    ocr_text: str
    notes: list[str]


def _image_stats(image: Image.Image) -> tuple[float, float]:
    rgb = image.convert("RGB").resize((160, 90))
    stats = ImageStat.Stat(rgb)
    brightness = sum(stats.mean) / 3

    hsv = rgb.convert("HSV")
    saturation = ImageStat.Stat(hsv).mean[1]
    return round(brightness, 1), round(saturation, 1)


def _read_text(image: Image.Image) -> tuple[str, Optional[str]]:
    try:
        import pytesseract
    except ImportError:
        return "", "OCR package is not installed. Run: pip install -r requirements.txt"

    try:
        text = pytesseract.image_to_string(image)
        return text.strip(), None
    except Exception as exc:
        return "", (
            "Tesseract OCR could not run. Install the Tesseract application "
            "for Windows, then make sure tesseract.exe is on PATH. "
            f"Details: {exc}"
        )


def scan_image(path: str | Path, mode: str = "deep") -> ScanResult:
    image = Image.open(path)
    image.load()
    brightness, saturation = _image_stats(image)

    notes = [
        f"Image dimensions: {image.width} × {image.height}",
        f"Average brightness: {brightness}/255",
        f"Average colour saturation: {saturation}/255",
    ]

    if mode in {"clues", "deep"}:
        notes.append(
            "Visual review: check road markings, sign shapes, language, "
            "driving side, utility poles, vegetation and building style."
        )

    text, error = ("", None)
    if mode in {"quick", "region", "deep"}:
        text, error = _read_text(image)
        if error:
            notes.append(error)
        elif text:
            notes.append("OCR found text in the screenshot. Treat it as a clue, not proof.")
        else:
            notes.append("OCR did not find readable text.")

    if mode == "quick":
        notes = notes[:2] + notes[-1:]
    elif mode == "region":
        notes.append(
            "A broad region cannot be inferred reliably from OCR alone. "
            "Use the visible landscape and infrastructure clues as well."
        )
    elif mode == "deep":
        notes.append(
            "No exact pin, coordinates or live-game data are produced. "
            "Compare several independent clues before choosing a country."
        )

    return ScanResult(
        image_size=(image.width, image.height),
        image_mode=image.mode,
        brightness=brightness,
        saturation=saturation,
        ocr_text=text,
        notes=notes,
    )
