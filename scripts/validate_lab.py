#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ALLOWED_NS = {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"}

def validate_html(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors = []

    if 'dir="rtl"' not in text or 'lang="ar"' not in text:
        errors.append("Missing dir='rtl' or lang='ar' on <html>.")

    # Check embedded base64 fonts
    if "data:font/woff2;base64," not in text:
        errors.append("Missing embedded base64 woff2 fonts.")
    for fam in ("Cairo", "Tajawal"):
        if f"font-family: '{fam}'" not in text and f'font-family: "{fam}"' not in text:
            errors.append(f"Missing @font-face for {fam}.")

    # Strip <script> blocks for attribute checks, but check fetch() and URLs inside scripts too
    # 1. src= or href= pointing to http(s):// or //
    for m in re.finditer(r'''(?:src|href)\s*=\s*["']([^"']+)["']''', text, re.IGNORECASE):
        val = m.group(1).strip()
        if val.startswith("#") or val.startswith("data:"):
            continue
        if val.startswith("http://") or val.startswith("https://") or val.startswith("//"):
            if val not in ALLOWED_NS:
                errors.append(f"External src/href found: {val}")

    # 2. CSS url(...) pointing to http(s):// or //
    for m in re.finditer(r'''url\(\s*["']?([^)"']+)["']?\s*\)''', text, re.IGNORECASE):
        val = m.group(1).strip()
        if val.startswith("data:") or val.startswith("#"):
            continue
        if val.startswith("http://") or val.startswith("https://") or val.startswith("//"):
            errors.append(f"External CSS url() found: {val}")

    # 3. @import
    for m in re.finditer(r'''@import\s+(?:url\()?["']?([^"');\s]+)["']?\)?''', text, re.IGNORECASE):
        val = m.group(1).strip()
        errors.append(f"@import found: {val}")

    # 4. fetch(...) or XMLHttpRequest.open(..., url)
    for m in re.finditer(r'''fetch\(\s*["']([^"']+)["']''', text, re.IGNORECASE):
        val = m.group(1).strip()
        if val.startswith("http://") or val.startswith("https://") or val.startswith("//"):
            errors.append(f"External fetch() found: {val}")

    # 5. Any stray protocol-relative // inside quotes in HTML/CSS/JS (excluding comments & SVG/math)
    for m in re.finditer(r'''["'](//[^"'\s]+)["']''', text):
        val = m.group(1)
        errors.append(f"Protocol-relative URL found: {val}")

    return errors

if __name__ == "__main__":
    files = [Path(p) for p in sys.argv[1:]] or sorted(Path("docs").glob("*.html"))
    all_ok = True
    for f in files:
        errs = validate_html(f)
        if errs:
            all_ok = False
            print(f"[FAIL] {f}:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"[PASS] {f} ({f.stat().st_size // 1024} KB)")
    sys.exit(0 if all_ok else 1)
