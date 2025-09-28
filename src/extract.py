import re
from typing import List, Dict

FINANCIAL_KEYWORDS = ["total", "paid", "due", "discount", "final", "amount", "balance", "bill", "rebate"]

AMOUNT_RE = re.compile(
    r"(?:₹|Rs\.?|INR)?\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?%?)",
    flags=re.IGNORECASE
)

def _line_has_financial_hint(line: str) -> bool:
    low = line.lower()
    has_keyword = any(k in low for k in FINANCIAL_KEYWORDS)
    has_currency = any(c in line for c in ("₹", "Rs", "INR"))
    has_percent = "%" in line
    return has_keyword or has_currency or has_percent

def extract_from_lines(lines: List[str]) -> Dict:
    tokens = []
    seen = set()
    combined_text = " ".join(lines).lower()

    for line in lines:
        if not line.strip():
            continue
        if not _line_has_financial_hint(line):
            continue
        for m in AMOUNT_RE.finditer(line):
            amt = m.group(1).strip()
            if not amt or all(ch in ",." for ch in amt):
                continue
          
            amt = amt.replace(',', '') 
            if amt not in seen:
                tokens.append({'original': amt, 'line_text': line})
                seen.add(amt)

    if not tokens:
        return {"status": "no_amounts_found", "reason": "document too noisy"}

    currency = "INR" if any(c in combined_text for c in ("inr", "rs", "₹")) else "unknown"

    return {
        "raw_tokens": [t['original'] for t in tokens],
        "currency_hint": currency,
        "provenance": tokens
    }