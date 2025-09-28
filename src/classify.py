from typing import List, Dict

KEYWORD_TO_TYPE = {
    "total": "total_bill",
    "final": "total_bill",
    "bill": "total_bill",
    "paid": "paid",
    "received": "paid",
    "due": "due",
    "balance": "due",
    "discount": "discount",
    "rebate": "discount"
}

def classify_tokens(provenance: List[Dict], normalized_amounts: List) -> Dict:
    amounts = []
    norm_map = {}
    if len(provenance) == len(normalized_amounts):
        for i, p in enumerate(provenance):
            norm_map[p['original']] = normalized_amounts[i]
    else:
        for val in normalized_amounts:
            norm_map[str(val)] = val

    for p in provenance:
        line = p['line_text']
        original = p['original']
        if original not in norm_map:
            continue
        value = norm_map.get(original, None)
        assigned_type = None
        low = line.lower()
        for kw, ttype in KEYWORD_TO_TYPE.items():
            if kw in low:
                assigned_type = ttype
                break
        if assigned_type:
            amounts.append({"type": assigned_type, "value": value, "source": f"text: '{line}'"})
    if not amounts:
        return {"status": "no_amounts_found", "reason": "document too noisy"}
    return {"amounts": amounts, "confidence": 0.9}