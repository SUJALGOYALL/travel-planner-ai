import re

def _normalize_location(location: str) -> str:
    if not location:
        return ""
    cleaned = location.strip().strip('.,!?:;')
    blacklist = ["vegetarian", "vegetarian options", "vegan", "beaches", "options", "under", "budget", "trip", "and", "plan", "need", "want", "please", "recommend", "book", "travel", "i"]
    lowered = cleaned.lower()
    # remove common noise tokens at start/end
    parts = cleaned.split()
    # drop leading tokens that are lowercase words or numbers
    while parts and (parts[0].islower() or re.search(r"\d", parts[0]) or parts[0].lower() in blacklist):
        parts.pop(0)
    # drop trailing noise tokens
    while parts and (parts[-1].islower() or re.search(r"\d", parts[-1]) or parts[-1].lower() in blacklist):
        parts.pop()
    if not parts:
        return ""
    cleaned = " ".join(parts)
    lowered = cleaned.lower()
    if any(re.search(rf"\b{re.escape(token)}\b", lowered) for token in blacklist):
        return ""
    return cleaned

def _simple_validate_location(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""

    patterns = [
        (r"from\s+([A-Za-z ]+?)\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 2),
        (r"trip\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
        (r"([A-Z][a-z]+(?: [A-Z][a-z]+)*)\s+trip\b", 1),
        (r"go\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
        (r"\bto\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
        (r"\bin\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
    ]

    for pattern, index in patterns:
        m = re.search(pattern, text, re.I)
        if m:
            candidate = m.group(index).strip()
            cleaned = _normalize_location(candidate)
            if cleaned:
                return cleaned

    m = re.search(r"([A-Z][a-z]+(?: [A-Z][a-z]+)+)", text)
    if m:
        return _normalize_location(m.group(1))
    m = re.search(r"([A-Z][a-z]+)", text)
    return _normalize_location(m.group(1)) if m else ""

def _extract_fallback_destination(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""

    patterns = [
        (r"from\s+([A-Za-z ]+?)\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 2),
        (r"trip\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
        (r"go\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
        (r"\bto\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
        (r"\bin\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
    ]
    for pattern, index in patterns:
        m = re.search(pattern, text, re.I)
        if m:
            candidate = m.group(index).strip()
            normalized = _normalize_location(candidate)
            if normalized:
                return normalized
    m = re.search(r"([A-Z][a-z]+(?: [A-Z][a-z]+)+)", text)
    if m:
        normalized = _normalize_location(m.group(1).strip())
        if normalized:
            return normalized
    m = re.search(r"([A-Z][a-z]+)", text)
    return _normalize_location(m.group(1).strip()) if m else ""

if __name__ == '__main__':
    tests = [
        'Plan a 5-day Goa trip under ₹20,000 for two, beaches and vegetarian options.',
        'Plan a trip from Agra to Ujjain Mahakaleshwar Mandir for 3 days.',
        'Need a trip to Ujjain Mahakaleshwar Mandir',
        'Agra to Ujjain for 3 days vegetarian',
        'I want a Jaipur trip with family',
    ]
    print('Parsing tests:')
    for t in tests:
        print('\nQ:', t)
        print('  simple_validate ->', _simple_validate_location(t))
        print('  extract_fallback ->', _extract_fallback_destination(t))
