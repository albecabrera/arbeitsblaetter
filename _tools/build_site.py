#!/usr/bin/env python3
"""Generate the static GitHub Pages site.

Creates/updates:
  index.html                                  (Startseite, after Fach gruppiert)
  <Fach>/index.html                           (Fachseite)
  <...>/<material>.html                       (Materialseite next to the PNG)

Run:  python3 _tools/build_site.py
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/albecabrera/arbeitsblaetter"

MATERIALS = [
    dict(
        fach="Informatik", stufe="Klasse 6", thema="Algorithmen",
        titel="Algorithmen – Schritt für Schritt",
        beschreibung=("Was ist ein Algorithmus, Reihenfolge ordnen, Fehler finden, "
                      "eigener Algorithmus – mit Illustrationen und Wortkasten."),
        png="Informatik/Klasse 6/02_Arbeitsblaetter/"
            "informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.png",
        src="Informatik/Klasse 6/_src/"
            "informatik_klasse-6_algorithmen_arbeitsblatt.html",
        interaktiv=None,
        datum="2026-12-16",
    ),
    dict(
        fach="Informatik", stufe="WP8", thema="Künstliche Intelligenz",
        titel="Diskriminative und generative KI",
        beschreibung=("Merkmale, Beispiele, Zuordnung D/G und eigene KI-Idee – "
                      "dazu eine interaktive Station mit Spam-Filter und Text-Generator."),
        png="Informatik/WP8/02_Arbeitsblaetter/"
            "informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt_2026-12-16.png",
        src="Informatik/WP8/_src/"
            "informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt.html",
        interaktiv="Informatik/WP8/04_Medien/"
                   "informatik_wp8_ki-generativ-diskriminativ_interaktiv.html",
        datum="2026-12-16",
    ),
    dict(
        fach="Spanisch", stufe="Q2", thema="Resumen",
        titel="Redemittel für den Resumen",
        beschreibung=("Anfangssätze für Einleitung, Hauptteil und Schluss, "
                      "Regeln und Checkliste – Niveau B1/B2."),
        png="Spanisch/Q2/02_Arbeitsblaetter/"
            "spanisch_q2_resumen_redemittel_arbeitsblatt_2026-12-16.png",
        src="Spanisch/Q2/_src/"
            "spanisch_q2_resumen_redemittel_arbeitsblatt.html",
        interaktiv=None,
        datum="2026-12-16",
    ),
]


def q(path: str) -> str:
    return quote(path, safe="/")


def rel_href(page: Path, target: str) -> str:
    """Relative URL from a generated page to a repo-relative target."""
    rel = os.path.relpath(ROOT / target, page.parent)
    return q(Path(rel).as_posix())


def viewer_page(m: dict) -> Path:
    return ROOT / Path(m["png"]).with_suffix(".html")


def crumbs_html(items: list[tuple[str, str | None]], page: Path) -> str:
    parts = []
    for label, target in items:
        if target is None:
            parts.append(label)
        else:
            parts.append(f'<a href="{rel_href(page, target)}">{label}</a>')
    return '<span class="sep">/</span>'.join(parts)


def write_page(page: Path, *, title: str, chip: str, h1: str, subtitle: str,
               body: str, crumbs: list[tuple[str, str | None]]) -> None:
    html = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{rel_href(page, 'assets/site.css')}">
</head>
<body>
<header class="site-head">
  <div class="wrap">
    <nav class="crumbs">{crumbs_html(crumbs, page)}</nav>
    <span class="chip">{chip}</span>
    <h1>{h1}</h1>
    <p>{subtitle}</p>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="wrap site-foot">
  <p>Quellen (HTML) liegen in den <code>_src/</code>-Ordnern &middot;
     <a href="{rel_href(page, 'README.md')}">README</a> &middot;
     <a href="{REPO}">Repository auf GitHub</a></p>
</footer>
</body>
</html>
"""
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(html, encoding="utf-8")


def card_html(m: dict, page: Path, with_thumb: bool = True) -> str:
    links = [
        f'<a class="btn" href="{rel_href(page, viewer_page(m).relative_to(ROOT).as_posix())}">Ansehen</a>',
        f'<a class="btn ghost" href="{rel_href(page, m["png"])}">PNG</a>',
        f'<a class="btn ghost" href="{rel_href(page, m["src"])}">Webseite</a>',
    ]
    if m["interaktiv"]:
        links.insert(1, f'<a class="btn green" href="{rel_href(page, m["interaktiv"])}">Interaktiv</a>')
    thumb = ""
    if with_thumb:
        thumb = (f'<a class="thumb-link" href="{rel_href(page, viewer_page(m).relative_to(ROOT).as_posix())}">'
                 f'<img class="thumb" src="{rel_href(page, m["png"])}" loading="lazy" '
                 f'alt="Vorschau: {m["titel"]}"></a>')
    return (f'<article class="card">{thumb}'
            f'<span class="kicker">{m["fach"]} &middot; {m["stufe"]} &middot; {m["thema"]}</span>'
            f'<h3>{m["titel"]}</h3><p>{m["beschreibung"]}</p>'
            f'<div class="links">{"".join(links)}</div></article>')


def build_root() -> None:
    page = ROOT / "index.html"
    by_fach: dict[str, list[dict]] = {}
    for m in MATERIALS:
        by_fach.setdefault(m["fach"], []).append(m)
    sections = []
    for fach, items in by_fach.items():
        cards = "\n".join(card_html(m, page) for m in items)
        sections.append(f'<h2 class="section">{fach} '
                        f'<a class="btn ghost" style="font-size:13px;padding:5px 12px;margin-left:8px" '
                        f'href="{rel_href(page, fach + "/index.html")}">Alle ansehen</a></h2>'
                        f'<div class="grid">{cards}</div>')
    body = "\n".join(sections) + (
        '\n<p class="back">Direktlink zur interaktiven Station: '
        f'<a href="{rel_href(page, MATERIALS[1]["interaktiv"])}">KI-Werkstatt öffnen</a></p>'
    )
    write_page(page, title="Arbeitsblätter – Unterrichtsmaterial",
               chip="Unterrichtsmaterial", h1="Arbeitsblätter",
               subtitle="Nach Fach und Klasse geordnet – Arbeitsblätter, interaktive Stationen und Quellen.",
               body=body, crumbs=[("Start", None)])


def build_subjects() -> None:
    for fach in sorted({m["fach"] for m in MATERIALS}):
        page = ROOT / fach / "index.html"
        items = [m for m in MATERIALS if m["fach"] == fach]
        cards = "\n".join(card_html(m, page) for m in items)
        body = f'<h2 class="section">Materialien</h2>\n<div class="grid">{cards}</div>'
        write_page(page, title=f"{fach} – Arbeitsblätter", chip=fach,
                   h1=fach, subtitle=f"{len(items)} Materialien für den Unterricht.",
                   body=body, crumbs=[("Start", "index.html"), (fach, None)])


def build_viewers() -> None:
    for m in MATERIALS:
        page = viewer_page(m)
        png_url = rel_href(page, m["png"])
        src_url = rel_href(page, m["src"])
        fach_page = f'{m["fach"]}/index.html'
        blob = f'{REPO}/blob/main/{q(m["src"])}'
        chips = (f'<div class="chips"><span>Fach: {m["fach"]}</span>'
                 f'<span>Stufe: {m["stufe"]}</span><span>Thema: {m["thema"]}</span>'
                 f'<span>Stand: {m["datum"]}</span></div>')
        buttons = [f'<a class="btn" href="{png_url}" download>PNG herunterladen</a>',
                   f'<a class="btn ghost" href="{src_url}">Als Webseite ansehen</a>']
        extra = ""
        if m["interaktiv"]:
            inter = rel_href(page, m["interaktiv"])
            buttons.append(f'<a class="btn green" href="{inter}">Interaktive Station</a>')
            extra = (f'<h2 class="section">Interaktive Station</h2>\n'
                     f'<div class="frame"><iframe src="{inter}" title="Interaktive Station: {m["titel"]}" '
                     f'loading="lazy"></iframe></div>\n'
                     f'<p class="back"><a href="{inter}">&Ouml;ffne die Station in einem neuen Tab &rarr;</a></p>')
        buttons.append(f'<a class="btn ghost" href="{blob}">Quellcode auf GitHub</a>')
        body = (chips +
                f'<div class="frame"><img src="{png_url}" alt="Arbeitsblatt: {m["titel"]}"></div>\n'
                f'<div class="links" style="margin-top:18px">{"".join(buttons)}</div>\n' +
                extra +
                f'\n<p class="back"><a href="{rel_href(page, fach_page)}">&larr; Zur&uuml;ck zu {m["fach"]}</a></p>')
        write_page(page, title=f'{m["titel"]} – {m["fach"]} {m["stufe"]}',
                   chip=f'{m["fach"]} &middot; {m["stufe"]}', h1=m["titel"],
                   subtitle=m["beschreibung"], body=body,
                   crumbs=[("Start", "index.html"), (m["fach"], fach_page),
                           (m["stufe"], None), (m["thema"], None)])


def main() -> None:
    build_root()
    build_subjects()
    build_viewers()
    print("built:")
    for p in sorted(ROOT.rglob("index.html")) + sorted(ROOT.glob("*/*/*/0*/*.html")):
        print(" ", p.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
