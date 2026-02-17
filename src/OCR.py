"""Cleaned and refactored OCR helpers for plate detection.

Goals:
- Add type hints and small helpers
- Avoid silent bare-excepts (log instead)
- Keep external behaviour the same (CLI compatibility)
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path
from typing import Optional, Union

import cv2
import numpy as np
import pytesseract
from PIL import Image


logger = logging.getLogger(__name__)


def _open_image(image: Union[str, Path, np.ndarray]) -> Optional[Image.Image]:
    """Return a PIL Image or None for unsupported/unreadable input."""
    try:
        if isinstance(image, (str, Path)):
            return Image.open(str(image))
        if isinstance(image, np.ndarray):
            return Image.fromarray(image)
    except Exception:
        logger.debug("_open_image: unable to open image (type=%s)", type(image), exc_info=True)
    return None


def _ocr_image(img: Image.Image, whitelist: str, psm: int = 7) -> str:
    cfg = f"--psm {psm} -c tessedit_char_whitelist={whitelist}"
    return pytesseract.image_to_string(img, config=cfg) or ""


def _alnum_only(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", text or "")


def read_plate(image: Union[str, Path, np.ndarray]) -> Optional[str]:
    """OCR the image and return a `LLLNNN` string (uppercase) or None.

    Strategy (preserved):
      1) alphanumeric pass looking for contiguous `LLLNNN`.
      2) separate letter-only and digit-only passes and combine.
      3) last-resort: collect any 3 letters and any 3 digits from outputs.
    """
    img = _open_image(image)
    if img is None:
        return None

    try:
        alnum_whitelist = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        txt_alnum = _ocr_image(img, alnum_whitelist)

        # contiguous LLLNNN in the raw OCR
        m = re.search(r"([A-Za-z]{3}\d{3})", txt_alnum)
        if m:
            return m.group(1).upper()

        # try after removing non-alphanumerics
        cleaned = _alnum_only(txt_alnum)
        m = re.search(r"([A-Za-z]{3}\d{3})", cleaned)
        if m:
            return m.group(1).upper()

        # separate passes for letters and digits
        letters_txt = _ocr_image(img, "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
        digits_txt = _ocr_image(img, "0123456789")

        let_match = re.search(r"[A-Za-z]{3,}", letters_txt)
        dig_match = re.search(r"\d{3,}", digits_txt)
        if let_match and dig_match:
            return (let_match.group(0)[:3] + dig_match.group(0)[:3]).upper()

        # last-resort: pick any 3 letters and any 3 digits from combined outputs
        letters_all = re.findall(r"[A-Za-z]", txt_alnum + letters_txt)
        digits_all = re.findall(r"\d", txt_alnum + digits_txt)
        if len(letters_all) >= 3 and len(digits_all) >= 3:
            return ("".join(letters_all)[:3] + "".join(digits_all)[:3]).upper()

        return None
    except Exception:
        logger.exception("read_plate: unexpected error during OCR")
        return None


def format_plate(plate_str: Optional[str]) -> Optional[str]:
    """Normalize a plate string and return in `LLL-NNN` form or None if invalid."""
    if not plate_str:
        return None

    plate_str = plate_str.strip()
    m = re.search(r"([A-Za-z]{3}\d{3})", plate_str)
    if not m:
        cleaned = _alnum_only(plate_str)
        m = re.search(r"([A-Za-z]{3}\d{3})", cleaned)
        if not m:
            return None

    s = m.group(1).upper()
    return f"{s[:3]}-{s[3:]}"


def process_detections(json_file: Union[str, Path], save: bool = False) -> Optional[str]:
    """OCR detections in the JSON and return the first formatted plate (LLL-NNN).

    If `save` is True, write the formatted plate back into the matched detection under key `plate`.
    """
    path = Path(json_file)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        logger.exception("process_detections: failed to read/parse %s", path)
        return None

    image_path = data.get("image_path", "")
    image = cv2.imread(str(image_path))
    if image is None:
        logger.debug("process_detections: image not found or unreadable (%s)", image_path)
        return None

    h, w = image.shape[:2]
    for det in data.get("detections", []):
        bbox = det.get("bbox", {})
        x0, y0 = int(bbox.get("x_min", 0)), int(bbox.get("y_min", 0))
        x1, y1 = int(bbox.get("x_max", w)), int(bbox.get("y_max", h))

        for pad in (10, 20, 40):
            x_min, y_min = max(0, x0 - pad), max(0, y0 - pad)
            x_max, y_max = min(w, x1 + pad), min(h, y1 + pad)
            if x_min >= x_max or y_min >= y_max:
                continue

            crop = image[y_min:y_max, x_min:x_max]
            raw = read_plate(crop)
            plate = format_plate(raw)
            if plate:
                det["plate"] = plate
                if save:
                    try:
                        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                    except Exception:
                        logger.exception("process_detections: failed to write updated JSON")
                return plate

    return None


def _cli(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="OCR plates from a detections JSON file")
    parser.add_argument("json_file", nargs="?", default="detecciones.json")
    parser.add_argument("--no-save", dest="save", action="store_false", help="do not write detected plate back to JSON")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO)
    plate = process_detections(args.json_file, save=args.save)
    print(plate or "NO-PLATE")
    return 0


if __name__ == "__main__":
    sys.exit(_cli())