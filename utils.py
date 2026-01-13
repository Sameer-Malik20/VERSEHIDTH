# utils.py
# small helpers (currently not strictly required, but included for clarity)
import re, html

def clean_text(s: str) -> str:
    if not s:
        return ""
    # unescape HTML entities
    s = html.unescape(s)
    # remove extra whitespace
    s = re.sub(r"\s+", " ", s).strip()
    return s
