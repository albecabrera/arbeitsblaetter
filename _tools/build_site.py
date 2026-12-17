#!/usr/bin/env python3
"""Build the static "Unterrichtsvorbereitung" site for GitHub Pages.

Creates/updates:
  index.html                      Startseite: alle Stunden nach Fach
  <Fach>/index.html               Fachseite
  <...>/<material>.html           Stundenseite: Verlauf, Arbeitsblatt, interaktive Übung

Run:  python3 _tools/build_site.py
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/albecabrera/arbeitsblaetter"

LESSONS = [
    dict(
        fach="Informatik", stufe="Klasse 6", thema="Algorithmen", dauer="45 Minuten",
        titel="Algorithmen – Schritt für Schritt",
        beschreibung=("Was ist ein Algorithmus, Reihenfolge ordnen, Fehler finden und einen "
                      "eigenen Algorithmus schreiben – mit Illustrationen und Wortkasten."),
        lernziel=("Die Schülerinnen und Schüler erklären, was ein Algorithmus ist, ordnen "
                  "Ablaufschritte logisch und erkennen, dass jeder Schritt eindeutig sein muss."),
        datum="2026-12-16",
        png="Informatik/Klasse 6/02_Arbeitsblaetter/"
            "informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.png",
        docx="Informatik/Klasse 6/01_Unterricht/"
             "informatik_klasse-6_algorithmen_unterrichtsverlauf_2026-12-16.docx",
        src="Informatik/Klasse 6/_src/"
            "informatik_klasse-6_algorithmen_arbeitsblatt.html",
        interaktiv=None,
    ),
    dict(
        fach="Informatik", stufe="WP8", thema="Künstliche Intelligenz", dauer="45 Minuten",
        titel="Diskriminative und generative KI",
        beschreibung=("Merkmale, Beispiele und Zuordnung D/G – dazu eine interaktive Station "
                      "mit Spam-Filter und Text-Generator."),
        lernziel=("Die Schülerinnen und Schüler unterscheiden diskriminative und generative KI "
                  "anhand der Ausgabe (Label vs. neues Werk) und ordnen Beispiele zu."),
        datum="2026-12-16",
        png="Informatik/WP8/02_Arbeitsblaetter/"
            "informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt_2026-12-16.png",
        docx="Informatik/WP8/01_Unterricht/"
             "informatik_wp8_ki-generativ-diskriminativ_unterrichtsverlauf_2026-12-16.docx",
        src="Informatik/WP8/_src/"
            "informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt.html",
        interaktiv="Informatik/WP8/04_Medien/"
                   "informatik_wp8_ki-generativ-diskriminativ_interaktiv.html",
    ),
    dict(
        fach="Spanisch", stufe="Q2", thema="Resumen", dauer="45 Minuten",
        titel="Redemittel für den Resumen",
        beschreibung=("Anfangssätze für Einleitung, Hauptteil und Schluss, Regeln und "
                      "Checkliste – Niveau B1/B2."),
        lernziel=("Die Schülerinnen und Schüler fassen einen spanischen Text in eigenen Worten "
                  "zusammen und nutzen dabei die Redemittel korrekt."),
        datum="2026-12-16",
        png="Spanisch/Q2/02_Arbeitsblaetter/"
            "spanisch_q2_resumen_redemittel_arbeitsblatt_2026-12-16.png",
        docx="Spanisch/Q2/01_Unterricht/"
             "spanisch_q2_resumen_redemittel_unterrichtsverlauf_2026-12-16.docx",
        src="Spanisch/Q2/_src/"
            "spanisch_q2_resumen_redemittel_arbeitsblatt.html",
        interaktiv=None,
    ),
]

S = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    "download": f'<svg viewBox="0 0 24 24"><path {S} d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M4.5 17.5V19a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-1.5"/></svg>',
    "docx": f'<svg viewBox="0 0 24 24"><path {S} d="M6.5 3h7l4.5 4.5V21h-11Z"/><path {S} d="M13.5 3v4.5H18M9.5 12.5h5M9.5 16.5h5"/></svg>',
    "png": f'<svg viewBox="0 0 24 24"><path {S} d="M4 6.5h16v11H4Z"/><path {S} d="M4 15l4.5-4 3.5 3.5 3-3L20 17"/><circle cx="8.5" cy="10" r="1.4" {S}/></svg>',
    "pdf": f'<svg viewBox="0 0 24 24"><path {S} d="M6.5 3h7l4.5 4.5V21h-11Z"/><path {S} d="M13.5 3v4.5H18M9.5 12.5h5M9.5 16.5h3"/></svg>',
    "html": f'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" {S}/><path {S} d="M3.5 12h17M12 3.5c2.8 3.2 2.8 13.8 0 17M12 3.5c-2.8 3.2-2.8 13.8 0 17"/></svg>',
    "interaktiv": f'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" {S}/><path {S} d="M10 8.6l6 3.4-6 3.4Z"/></svg>',
    "doc": f'<svg viewBox="0 0 24 24"><path {S} d="M6 3.5h7l4.5 4.5V20.5h-11Z"/><path {S} d="M13 3.5V8h4.5"/></svg>',
}


def q(path: str) -> str:
    return quote(path, safe="/")


def rel_href(page: Path, target: str) -> str:
    rel = os.path.relpath(ROOT / target, page.parent)
    return q(Path(rel).as_posix())



def human(rel_target: str) -> str:
    p = ROOT / rel_target
    if not p.exists():
        return "fehlt"
    n = p.stat().st_size
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n/1024:.0f} KB"
    return f"{n/1024/1024:.1f} MB"


def lesson_page_path(m: dict) -> Path:
    return ROOT / Path(m["png"]).with_suffix(".html")


def materials(m: dict) -> list[dict]:
    pdf = str(Path(m["png"]).with_suffix(".pdf"))
    rows = [
        dict(cls="docx", icon="docx", label="Unterrichtsverlauf",
             hint=f"Word-Datei (.docx) · {human(m['docx'])}",
             url=m["docx"], download=True,
             note="Verlaufsplan, Kompetenzen, Differenzierung, Hausaufgabe"),
        dict(cls="png", icon="png", label="Arbeitsblatt",
             hint=f"Bild (.png), 300 dpi · {human(m['png'])}",
             url=m["png"], download=True, note="Druckvorlage A4"),
        dict(cls="pdf", icon="pdf", label="Arbeitsblatt zum Drucken",
             hint=f"PDF, A4, eine Seite · {human(pdf)}",
             url=pdf, download=True, note="druckfertig"),
        dict(cls="html", icon="html", label="Arbeitsblatt als Webseite",
             hint=f"HTML-Quelle · {human(m['src'])}",
             url=m["src"], download=True, open_tab=True, note="scharfe Ansicht, Text markierbar"),
    ]
    if m["interaktiv"]:
        rows.append(dict(cls="interaktiv", icon="interaktiv", label="Interaktive Übung",
                         hint=f"HTML · {human(m['interaktiv'])}",
                         url=m["interaktiv"], download=True, open_tab=True,
                         note="im Browser lauffähig, offline"))
    return rows


def crumbs_html(items: list[tuple[str, str | None]], page: Path) -> str:
    parts = []
    for label, target in items:
        parts.append(label if target is None else f'<a href="{rel_href(page, target)}">{label}</a>')
    return '<span class="sep">/</span>'.join(parts)


def write_page(page: Path, *, title: str, chip: str, h1: str, subtitle: str,
               body: str, crumbs: list[tuple[str, str | None]],
               head_chips: str = "") -> None:
    chrome = f'<div class="head-chips">{head_chips}</div>' if head_chips else ""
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
    {chrome}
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


def lesson_card(m: dict, page: Path) -> str:
    page_url = rel_href(page, lesson_page_path(m).relative_to(ROOT).as_posix())
    pdf = str(Path(m["png"]).with_suffix(".pdf"))
    quick = [
        ("var(--blue)", m["docx"], True, "Unterrichtsverlauf (Word)", "Verlauf"),
        ("var(--green)", m["png"], True, "Arbeitsblatt (PNG)", "PNG"),
        ("var(--purple)", pdf, True, "Arbeitsblatt (PDF)", "PDF"),
    ]
    if m["interaktiv"]:
        quick.append(("var(--orange)", m["interaktiv"], False, "Interaktive Übung öffnen", "Interaktiv"))
    quick_html = "".join(
        f'<a href="{rel_href(page, url)}"{" download" if dl else " target=_blank rel=noopener"} '
        f'title="{title}"><i style="background:{color}"></i>{ICONS["download"]}{label}</a>'
        for color, url, dl, title, label in quick
    )
    return f"""<article class="card">
  <a class="thumb-link" href="{page_url}"><img class="thumb" src="{rel_href(page, m['png'])}" loading="lazy" alt="Vorschau: {m['titel']}"></a>
  <span class="kicker">{m['fach']} &middot; {m['stufe']} &middot; {m['thema']}</span>
  <h3>{m['titel']}</h3>
  <p>{m['beschreibung']}</p>
  <div class="quick">{quick_html}</div>
  <div class="links"><a class="btn" href="{page_url}">Stunde &ouml;ffnen &rarr;</a></div>
</article>"""


def stufe_page_rel(m: dict) -> str:
    return f'{m["fach"]}/{m["stufe"]}/index.html'


def subhead(seite: Path, fach: str, stufe: str, count: int, link_label: str) -> str:
    url = rel_href(seite, f'{fach}/{stufe}/index.html')
    n = "Stunde" if count == 1 else "Stunden"
    return (f'<h3 class="subhead">{stufe} <span class="count">{count} {n}</span>'
            f'<a class="btn ghost" href="{url}">{link_label} &rarr;</a></h3>')


def by_fach_stufe(items: list[dict]):
    out: dict[str, dict[str, list[dict]]] = {}
    for m in items:
        out.setdefault(m["fach"], {}).setdefault(m["stufe"], []).append(m)
    return out


def stufe_blocks(seite: Path, items: list[dict], link_label: str) -> str:
    blocks = []
    for fach, stufen in by_fach_stufe(items).items():
        for stufe, lessons in sorted(stufen.items()):
            cards = "\n".join(lesson_card(m, seite) for m in lessons)
            blocks.append(f'<section class="stufe-block">'
                          f'{subhead(seite, fach, stufe, len(lessons), link_label)}'
                          f'<div class="grid">{cards}</div></section>')
    return "\n".join(blocks)


def build_root() -> None:
    page = ROOT / "index.html"
    blocks = []
    for fach in sorted({m["fach"] for m in LESSONS}):
        items = [m for m in LESSONS if m["fach"] == fach]
        stufen = sorted({m["stufe"] for m in items})
        blocks.append(
            f'<h2 class="section">{fach} <span class="count">{len(items)} Stunden</span>'
            f'<span class="count">{", ".join(stufen)}</span>'
            f'<a class="btn ghost" style="font-size:13px;padding:6px 14px;margin-left:auto" '
            f'href="{rel_href(page, fach + "/index.html")}">Fachseite</a></h2>')
        for stufe in stufen:
            lessons = [m for m in items if m["stufe"] == stufe]
            cards = "\n".join(lesson_card(m, page) for m in lessons)
            blocks.append(f'<section class="stufe-block">'
                          f'{subhead(page, fach, stufe, len(lessons), "Klassenseite")}'
                          f'<div class="grid">{cards}</div></section>')
    write_page(page, title="Unterrichtsvorbereitung – Materialien",
               chip="Unterrichtsvorbereitung", h1="Materialien f&uuml;r den Unterricht",
               subtitle=("Alles f&uuml;r die Stundenvorbereitung an einem Ort: "
                         "Unterrichtsverlauf (Word), Arbeitsblatt (PNG/PDF) und interaktive &Uuml;bungen."),
               body="\n".join(blocks), crumbs=[("Start", None)])


def build_subjects() -> None:
    for fach in sorted({m["fach"] for m in LESSONS}):
        page = ROOT / fach / "index.html"
        items = [m for m in LESSONS if m["fach"] == fach]
        body = stufe_blocks(page, items, "Klassenseite")
        write_page(page, title=f"{fach} – Unterrichtsvorbereitung", chip=fach,
                   h1=fach,
                   subtitle="Stunden nach Klasse geordnet – mit Verlauf, Arbeitsblatt und interaktiven Übungen.",
                   body=body, crumbs=[("Start", "index.html"), (fach, None)])


def build_stufen() -> None:
    for fach in sorted({m["fach"] for m in LESSONS}):
        for stufe in sorted({m["stufe"] for m in LESSONS if m["fach"] == fach}):
            page = ROOT / fach / stufe / "index.html"
            items = [m for m in LESSONS if m["fach"] == fach and m["stufe"] == stufe]
            cards = "\n".join(lesson_card(m, page) for m in items)
            n = "Stunde" if len(items) == 1 else "Stunden"
            body = (f'<h2 class="section">{len(items)} {n} in {fach} {stufe}</h2>'
                    f'<div class="grid">{cards}</div>'
                    f'<p class="back"><a href="{rel_href(page, fach + "/index.html")}">'
                    f'&larr; Zur&uuml;ck zu {fach}</a> &middot; '
                    f'<a href="{rel_href(page, "index.html")}">&Uuml;bersicht aller F&auml;cher</a></p>')
            write_page(page, title=f"{fach} {stufe} – Unterrichtsvorbereitung",
                       chip=f"{fach} &middot; {stufe}", h1=f"{fach} {stufe}",
                       subtitle=", ".join(sorted({m["thema"] for m in items})) + " – Materialien und Verlauf.",
                       body=body,
                       crumbs=[("Start", "index.html"), (fach, f"{fach}/index.html"), (stufe, None)])


def mat_row(row: dict, page: Path) -> str:
    url = rel_href(page, row["url"])
    target = ' target="_blank" rel="noopener"' if row.get("open_tab") else ""
    main = (f'<a class="matmain" href="{url}"{target}>'
            f'<span class="mico t-{row["cls"]}">{ICONS[row["icon"]]}</span>'
            f'<span class="mtxt"><strong>{row["label"]}</strong>'
            f'<em>{row["hint"]}</em><em>{row["note"]}</em></span></a>')
    dl = (f'<a class="dl" href="{url}" download title="Herunterladen: {row["label"]}" '
          f'aria-label="{row["label"]} herunterladen">{ICONS["download"]}</a>')
    return f'<div class="mat">{main}{dl}</div>'


def build_lessons() -> None:
    for m in LESSONS:
        page = lesson_page_path(m)
        pdf = str(Path(m["png"]).with_suffix(".pdf"))
        rows = "\n".join(mat_row(r, page) for r in materials(m))
        chips = "".join(f"<span>{c}</span>" for c in (
            m["fach"], m["stufe"], m["thema"], m["dauer"], f"Stand: {m['datum']}"))
        left = (f'<h3>Materialien &amp; Downloads</h3><div class="mats">{rows}</div>')
        right = (f'<div class="frame"><img src="{rel_href(page, m["png"])}" '
                 f'alt="Arbeitsblatt: {m["titel"]}"></div>')
        body = [
            f'<div class="goalbox"><span class="ic">{ICONS["doc"]}</span>'
            f'<p><b>Lernziel</b>{m["lernziel"]}</p></div>',
            f'<h2 class="section">Stunde auf einen Blick</h2>',
            f'<div class="cols"><div class="panel">{left}</div>{right}</div>',
        ]
        if m["interaktiv"]:
            inter = rel_href(page, m["interaktiv"])
            body.append(
                f'<h2 class="section">Interaktive &Uuml;bung</h2>'
                f'<div class="frame"><iframe src="{inter}" title="Interaktive &Uuml;bung: {m["titel"]}" '
                f'loading="lazy"></iframe></div>'
                f'<div class="links" style="margin-top:14px">'
                f'<a class="btn orange" href="{inter}" target="_blank" rel="noopener">'
                f'{ICONS["interaktiv"]} In neuem Tab &ouml;ffnen</a>'
                f'<a class="btn ghost" href="{inter}" download>{ICONS["download"]} HTML herunterladen</a>'
                f'</div>')
        body.append(
            f'<p class="back"><a href="{rel_href(page, m["fach"] + "/index.html")}">'
            f'&larr; {m["fach"]}</a> &middot; '
            f'<a href="{rel_href(page, stufe_page_rel(m))}">{m["fach"]} {m["stufe"]}</a> &middot; '
            f'<a href="{rel_href(page, "index.html")}">&Uuml;bersicht aller F&auml;cher</a></p>')
        write_page(page, title=f"{m['titel']} – {m['fach']} {m['stufe']}",
                   chip=f"{m['fach']} &middot; {m['stufe']}", h1=m["titel"],
                   subtitle=m["beschreibung"], body="\n".join(body),
                   crumbs=[("Start", "index.html"), (m["fach"], f"{m['fach']}/index.html"),
                           (m["stufe"], stufe_page_rel(m)), (m["thema"], None)],
                   head_chips=chips)


def check_inputs() -> list[str]:
    missing = []
    for m in LESSONS:
        for key in ("docx", "png", "src", "interaktiv"):
            rel = m.get(key)
            if rel and not (ROOT / rel).exists():
                missing.append(rel)
        pdf = str(Path(m["png"]).with_suffix(".pdf"))
        if not (ROOT / pdf).exists():
            missing.append(pdf)
    return missing


def main() -> None:
    missing = check_inputs()
    if missing:
        print("WARNUNG: folgende Dateien fehlen:")
        for x in missing:
            print("  -", x)
    build_root()
    build_subjects()
    build_stufen()
    build_lessons()
    print("built pages:")
    for p in sorted(ROOT.rglob("*.html")):
        if "_src" in p.parts or ".git" in p.parts:
            continue
        print(" ", p.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
