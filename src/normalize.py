# normalize.py
import re

OCR_CORRECTIONS = {
    'O': '0', 'o': '0',
    'l': '1', 'I': '1', '|': '1',
    'S': '5', 's': '5',
    'B': '8'
}

def correct_ocr(token: str) -> str:
    return "".join(OCR_CORRECTIONS.get(ch, ch) for ch in token)

def parse_amount(token: str):
    cleaned = token.strip()
    cleaned = correct_ocr(cleaned)
    cleaned = re.sub(r'^(₹|rs\.?|inr)\s*', '', cleaned, flags=re.IGNORECASE)
    is_percent = cleaned.endswith('%')
    if is_percent:
        cleaned = cleaned[:-1]
    cleaned = cleaned.replace(',', '')
    if cleaned.strip() == '':
        return None, False
    try:
        val = float(cleaned)
        if val.is_integer():
            val = int(val)
        return val, is_percent
    except Exception:
        return None, False

def normalize_tokens(raw_tokens):
    normalized = []
    confidences = []
    for t in raw_tokens:
        val, is_percent = parse_amount(t)
        if val is None:
            continue
        normalized.append(val)
        confidences.append(0.95)
    if not normalized:
        return {"status": "no_amounts_found", "reason": "document too noisy"}
    avg_conf = round(sum(confidences)/len(confidences), 2)
    return {"normalized_amounts": normalized, "normalization_confidence": avg_conf}