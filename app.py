# app.py
from fastapi import FastAPI, UploadFile, HTTPException
from typing import Optional, List
from src.ocr_utils import ocr_from_image_bytes
from src.extract import extract_from_lines
from src.normalize import normalize_tokens
from src.classify import classify_tokens
from src.final import assemble_final


app = FastAPI(title="Amount Detection API")


async def get_lines(text: Optional[str] = None, file: Optional[UploadFile] = None) -> List[str]:
    """
    Reads input lines from either a text string or an image file.
    Splits text on newlines and pipe '|' characters.
    """
    if file is not None:
        contents = await file.read()
        ocr_lines = ocr_from_image_bytes(contents)
        lines = [r.get("text") or r.get("line_text") for r in ocr_lines if r.get("text") or r.get("line_text")]
        return lines

    if text is not None:
        lines = []
        for ln in text.splitlines():
            parts = [p.strip() for p in ln.split('|') if p.strip()]
            lines.extend(parts)
        return lines

    raise HTTPException(status_code=400, detail="Provide either text or file")

# extract
@app.post("/extract")
async def extract_endpoint(text: Optional[str] = None, file: Optional[UploadFile] = None):
    lines = await get_lines(text, file)
    extract_res = extract_from_lines(lines)
    # Only return raw tokens & currency + confidence, remove provenance if not needed
    if "raw_tokens" in extract_res:
        return {
            "raw_tokens": extract_res["raw_tokens"],
            "currency_hint": extract_res["currency_hint"],
            "confidence": 0.95  # fixed confidence for simplicity
        }
    return extract_res

# normalize
@app.post("/normalize")
async def normalize_endpoint(text: Optional[str] = None, file: Optional[UploadFile] = None):
    lines = await get_lines(text, file)
    extract_res = extract_from_lines(lines)
    if "raw_tokens" not in extract_res:
        return extract_res
    return normalize_tokens(extract_res["raw_tokens"])

# classify
@app.post("/classify")
async def classify_endpoint(text: Optional[str] = None, file: Optional[UploadFile] = None):
    lines = await get_lines(text, file)
    extract_res = extract_from_lines(lines)
    if "raw_tokens" not in extract_res:
        return extract_res

    provenance = extract_res.get("provenance") or [
        {"original": t, "line_text": next((ln for ln in lines if t in ln), "")}
        for t in extract_res["raw_tokens"]
    ]

    norm_res = normalize_tokens(extract_res["raw_tokens"])
    if "normalized_amounts" not in norm_res:
        return norm_res

    classify_res = classify_tokens(provenance, norm_res["normalized_amounts"])
    if "amounts" in classify_res:
        for amt in classify_res["amounts"]:
            amt.pop("source", None)
    return classify_res

# final
@app.post("/final")
async def final_endpoint(text: Optional[str] = None, file: Optional[UploadFile] = None):
    lines = await get_lines(text, file)
    extract_res = extract_from_lines(lines)
    if "raw_tokens" not in extract_res:
        return extract_res

    norm_res = normalize_tokens(extract_res["raw_tokens"])
    if "normalized_amounts" not in norm_res:
        return norm_res

    provenance = extract_res.get("provenance") or [
        {"original": t, "line_text": next((ln for ln in lines if t in ln), "")}
        for t in extract_res["raw_tokens"]
    ]

    classify_res = classify_tokens(provenance, norm_res["normalized_amounts"])
    return assemble_final(classify_res, extract_res.get("currency_hint", "unknown"))