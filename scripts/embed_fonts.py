#!/usr/bin/env python3
import base64
import sys
from pathlib import Path

FONTS_DIR = Path("assets/fonts")

FONT_SPECS = [
    ("Cairo", 600, "arabic", "cairo-600-arabic.woff2",
     "U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC"),
    ("Cairo", 600, "latin", "cairo-600-latin.woff2",
     "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"),
    ("Cairo", 700, "arabic", "cairo-600-arabic.woff2",
     "U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC"),
    ("Cairo", 700, "latin", "cairo-600-latin.woff2",
     "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"),
    ("Tajawal", 400, "arabic", "tajawal-400-arabic.woff2",
     "U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC"),
    ("Tajawal", 400, "latin", "tajawal-400-latin.woff2",
     "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"),
    ("Tajawal", 700, "arabic", "tajawal-700-arabic.woff2",
     "U+0600-06FF, U+0750-077F, U+0870-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC"),
    ("Tajawal", 700, "latin", "tajawal-700-latin.woff2",
     "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"),
]

def build_font_css() -> str:
    b64_cache = {}
    blocks = []
    for family, weight, subset, filename, urange in FONT_SPECS:
        if filename not in b64_cache:
            raw = (FONTS_DIR / filename).read_bytes()
            b64_cache[filename] = base64.b64encode(raw).decode("ascii")
        blocks.append(
            f"@font-face {{\n"
            f"  font-family: '{family}';\n"
            f"  font-style: normal;\n"
            f"  font-weight: {weight};\n"
            f"  font-display: swap;\n"
            f"  src: url('data:font/woff2;base64,{b64_cache[filename]}') format('woff2');\n"
            f"  unicode-range: {urange};\n"
            f"}}"
        )
    return "\n".join(blocks)

if __name__ == "__main__":
    css = build_font_css()
    targets = [Path(p) for p in sys.argv[1:]] or sorted(Path("docs").glob("*.html"))
    for target in targets:
        html = target.read_text(encoding="utf-8")
        if "/* __EMBED_FONTS__ */" in html:
            target.write_text(html.replace("/* __EMBED_FONTS__ */", css), encoding="utf-8")
            print(f"Embedded fonts into {target} ({target.stat().st_size // 1024} KB)")
        else:
            print(f"Skipped {target} (already embedded or no placeholder)")
