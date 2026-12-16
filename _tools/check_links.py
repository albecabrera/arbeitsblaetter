#!/usr/bin/env python3
"""Check that every local href/src in the repo's HTML files resolves.

Run:  python3 _tools/check_links.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
ATTR = re.compile(r'(?:href|src)="([^"]+)"')
SKIP = ("http://", "https://", "mailto:", "data:", "javascript:", "#", "//")

def main() -> int:
    broken: list[str] = []
    checked = 0
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts:
            continue
        text = page.read_text(encoding="utf-8", errors="replace")
        for raw in ATTR.findall(text):
            if raw.startswith(SKIP):
                continue
            target = raw.split("#")[0].split("?")[0]
            if not target:
                continue
            path = (page.parent / unquote(target)).resolve()
            checked += 1
            if path.is_dir():
                ok = (path / "index.html").exists()
            else:
                ok = path.exists()
            if not ok:
                broken.append(f"{page.relative_to(ROOT)}: {raw}")
    print(f"links checked: {checked}")
    if broken:
        print(f"broken: {len(broken)}")
        for b in broken:
            print("  -", b)
        return 1
    print("broken: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
