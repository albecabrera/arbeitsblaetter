# ▶ [albecabrera.github.io/arbeitsblaetter](https://albecabrera.github.io/arbeitsblaetter/)

## Arbeitsblätter

Sammlung von Unterrichtsmaterial, geordnet nach Fach und Klasse.

## Struktur

```text
<Fach>/
  Klasse <N>/
    01_Unterricht/        Unterrichtsverlauf, Tafelbilder, Notizen
    02_Arbeitsblaetter/   fertige Arbeitsblätter (PDF/PNG/DOCX)
    03_Loesungen/         Lösungsblätter (getrennt von den Schülermaterialien)
    04_Medien/            Bilder, Audio, Video, Grafiken
    05_Klausuren_Tests/   Lernkontrollen, Tests, Klassenarbeiten
    _src/                 HTML-Quellen und Assets zum Rendern
```

## Namensschema

```text
<fach>_klasse-<n>_<thema>_<art>_<YYYY-MM-DD>.<ext>
```

Beispiel: `informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.png`

## Rendern: HTML → PNG

Die Quelldateien liegen in `_src/`. Der HTTP-Server ist nötig, weil Chrome
Webfonts nicht von `file://` lädt.

```bash
cd "Informatik/Klasse 6/_src"
python3 -m http.server 8765 --bind 127.0.0.1 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1240,1754 --default-background-color=ffffffff \
  --virtual-time-budget=6000 \
  --screenshot="../02_Arbeitsblaetter/informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.png" \
  "http://127.0.0.1:8765/informatik_klasse-6_algorithmen_arbeitsblatt.html"
```

- A4 bei 300 dpi: `--window-size=1240,1754` mit `--force-device-scale-factor=2` → 2480×3508 px.
- Selbstkontrolle im Dokument: `--dump-dom` gibt den Inhalt von `#audit` mit
  Geometrie- und Layout-Prüfungen (Überlauf, Fonts, Icons) aus.

## Schriften

Fredoka und Nunito (SIL Open Font License), lokal in `_src/assets/fonts/`.
## Online

Landingpage und interaktive Materialien: https://albecabrera.github.io/arbeitsblaetter/

## Website (GitHub Pages)

Der Ordner wird als statische Website veröffentlicht:
<https://albecabrera.github.io/arbeitsblaetter/>

- `index.html` – Startseite, nach Fach gruppiert (von `_tools/build_site.py` erzeugt)
- `<Fach>/index.html` – Fachseite
- `<...>/<material>.html` – Materialseite mit Vorschau, Download und Quellenlink

Nach jedem neuen Arbeitsblatt:

```bash
python3 _tools/build_site.py    # Seiten neu erzeugen
python3 _tools/check_links.py   # alle lokalen Links prüfen
git add -A && git commit -m "docs: update site" && git push
```

## Was liegt wo?

- `01_Unterricht/` – Unterrichtsverlauf als Word-Datei (`.docx`): Lernziel, Kompetenzen, Verlaufsplan-Tabelle, Differenzierung, Hausaufgabe
- `02_Arbeitsblaetter/` – Arbeitsblatt als `.png` (300 dpi) und `.pdf` (A4, eine Seite)
- `04_Medien/` – interaktive Übungen (`.html`, offline lauffähig)
- `_src/` – HTML-Quellen der Arbeitsblätter inkl. Schriften

## Werkzeuge

```bash
python3 _tools/make_docx.py     # Unterrichtsverlauf-DOCX neu erzeugen
python3 _tools/make_pdf.py      # PNG -> druckfertiges A4-PDF
python3 _tools/build_site.py    # Seiten für GitHub Pages erzeugen
python3 _tools/check_links.py   # alle lokalen Links prüfen
```
