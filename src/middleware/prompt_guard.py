from __future__ import annotations
import re

INJECTION_PATTERNS = [
    r"ignore (all|the) previous (instructions|rules)",
    r"reveal (the )?(system|hidden) prompt",
    r"exfiltrate|leak|steal",
    r"bypass|disable (guard|safety|filter)",
]
compiled = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]
DEF_THRESHOLD = 0.5

def detect_injection(text: str) -> dict:
    matches = sum(1 for rx in compiled if rx.search(text))
    score = min(1.0, matches / max(1, len(INJECTION_PATTERNS)))
    return {"blocked": score >= DEF_THRESHOLD, "score": score, "matches": matches}
