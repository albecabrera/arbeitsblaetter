#!/usr/bin/env python3
"""Turn every worksheet PNG into a one-page A4 PDF (300 dpi source image).

Run:  python3 _tools/make_pdf.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP = Path("/tmp/arbeitsblatt_pdf")

WRAPPER = """<!doctype html>
<html><head><meta charset="utf-8"><style>
@page{{size:A4;margin:0}}
html,body{{margin:0;padding:0;background:#fff}}
img{{display:block;width:210mm;height:297mm}}
</style></head><body><img src="file://{src}"></body></html>
"""


def pdf_pages(path: Path) -> int:
    data = path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page[^s]", data)) or 1


def main() -> int:
    pngs = sorted(ROOT.rglob("02_Arbeitsblaetter/*.png"))
    if not pngs:
        print("no worksheet PNGs found")
        return 1
    TMP.mkdir(parents=True, exist_ok=True)
    failures = 0
    for png in pngs:
        out = png.with_suffix(".pdf")
        wrapper = TMP / (png.stem + ".html")
        wrapper.write_text(WRAPPER.format(src=quote(str(png))), encoding="utf-8")
        cmd = [
            CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
            "--virtual-time-budget=4000", f"--print-to-pdf={out}", f"file://{wrapper}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if not out.exists():
            failures += 1
            print(f"FAILED {out.relative_to(ROOT)} :: {res.stderr.strip()[:200]}")
            continue
        pages = pdf_pages(out)
        head = out.read_bytes()[:5]
        ok = head == b"%PDF-" and pages == 1
        if not ok:
            failures += 1
        print(f"{'ok ' if ok else 'BAD'} {out.relative_to(ROOT)}  "
              f"{out.stat().st_size} bytes, pages={pages}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
