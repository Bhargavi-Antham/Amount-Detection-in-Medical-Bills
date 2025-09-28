# src/ocr_utils.py
import cv2
import numpy as np
import pytesseract
import easyocr
from typing import List, Dict


reader = easyocr.Reader(['en'], gpu=False)

def ocr_from_image_bytes(image_bytes: bytes) -> List[Dict]:
    """
    Return list of lines: [{'text': line_text, 'engine': 'tesseract'/'easyocr', 'bbox':...}, ...]
    Dedupes while preserving order.
    """
    arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return []

    lines = []
    seen = set()

    # Tesseract multi-line output
    try:
        tess_text = pytesseract.image_to_string(img)
        for raw_line in tess_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line not in seen:
                lines.append({'text': line, 'engine': 'tesseract'})
                seen.add(line)
    except Exception:
        pass

    # EasyOCR: returns (bbox, text, conf)
    try:
        easy_results = reader.readtext(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        for bbox, text, conf in easy_results:
            line = text.strip()
            if not line:
                continue
            if line not in seen:
                lines.append({'text': line, 'engine': 'easyocr', 'bbox': [[int(p[0]), int(p[1])] for p in bbox], 'conf': float(conf)})
                seen.add(line)
    except Exception:
        pass

    return lines