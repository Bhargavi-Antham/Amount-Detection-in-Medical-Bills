# final.py
def assemble_final(classify_res: dict, currency_hint: str):
    if 'status' in classify_res and classify_res['status'] == 'no_amounts_found':
        return classify_res
    amounts = []
    seen = set()
    for a in classify_res.get('amounts', []):
        key = (a['type'], a['value'])
        if key in seen:
            continue
        seen.add(key)
        amounts.append({
            "type": a['type'],
            "value": a['value'],
            "source": a.get('source'),
            "confidence": round(classify_res.get("confidence", 0.9), 2)
        })
    if not amounts:
        return {"status": "no_amounts_found", "reason": "document too noisy"}
    return {"currency": currency_hint, "amounts": amounts, "status": "ok"}