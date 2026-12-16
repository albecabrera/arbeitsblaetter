#!/usr/bin/env python3
"""Create the three dependency-free DOCX lesson plans for the repository."""
from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DATE = "16.12.2026"
NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XMLNS = f'xmlns:w="{NS}"'


def w(tag, attrs="", content=""):
    return f'<w:{tag} {attrs}>{content}</w:{tag}>'


def run(text, bold=False, size=22, color=None, italic=False):
    props = []
    if bold:
        props.append("<w:b/>")
    if italic:
        props.append("<w:i/>")
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    return w("r", "", w("rPr", "", "".join(props)) + w("t", 'xml:space="preserve"', escape(text)))


def paragraph(text="", style=None, bold=False, size=22, color=None, italic=False, before=0, after=120):
    ppr = ""
    if style:
        ppr += w("pStyle", f'w:val="{style}"')
    if before or after:
        ppr += w("spacing", f'w:before="{before}" w:after="{after}"')
    return w("p", "", w("pPr", "", ppr) + run(text, bold, size, color, italic))


def bullet(text):
    ppr = w("pStyle", 'w:val="ListBullet"') + w("spacing", 'w:after="60"')
    return w("p", "", w("pPr", "", ppr) + run(text, size=21))


def cell(text, header=False, width=1800):
    shade = w("shd", 'w:fill="1F4E78"') if header else ""
    color = "FFFFFF" if header else None
    tcpr = w("tcW", f'w:w="{width}" w:type="dxa"') + shade + w("vAlign", 'w:val="center"')
    return w("tc", "", w("tcPr", "", tcpr) + paragraph(text, bold=header, size=18, color=color, after=20))


def table(rows):
    widths = [850, 1500, 3900, 1500, 2200]
    borders = "".join(w("{}Border".format(edge), 'w:val="single" w:sz="8" w:space="0" w:color="8EA9C1"') for edge in ("top", "left", "bottom", "right", "insideH", "insideV"))
    grid = "".join(w("gridCol", f'w:w="{width}"') for width in widths)
    body = []
    for row_index, row in enumerate(rows):
        body.append(w("tr", "", "".join(cell(value, row_index == 0, widths[i]) for i, value in enumerate(row))))
    tblpr = w("tblW", 'w:w="9950" w:type="dxa"') + w("tblLayout", 'w:type="fixed"') + w("tblBorders", "", borders) + w("tblCellMar", "", w("top", 'w:w="80" w:type="dxa"') + w("start", 'w:w="100" w:type="dxa"') + w("bottom", 'w:w="80" w:type="dxa"') + w("end", 'w:w="100" w:type="dxa"'))
    return w("tbl", "", w("tblPr", "", tblpr) + w("tblGrid", "", grid) + "".join(body))


def styles_xml():
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {XMLNS}>
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="100"/></w:pPr><w:rPr><w:b/><w:color w:val="1F4E78"/><w:sz w:val="34"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="140" w:after="70"/></w:pPr><w:rPr><w:b/><w:color w:val="2F75B5"/><w:sz w:val="26"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr></w:style>
</w:styles>'''


def document_xml(plan):
    blocks = [paragraph(plan["title"], "Heading1", size=34, color="1F4E78", after=80), paragraph(plan["subtitle"], bold=True, size=19, color="5B6573", after=180)]
    blocks += [paragraph("Lernziel", "Heading2"), paragraph(plan["goal"], after=130), paragraph("Kompetenzen", "Heading2")]
    blocks += [bullet(item) for item in plan["competencies"]]
    blocks += [paragraph("Verlaufsplan", "Heading2"), table(plan["table"]), paragraph("Differenzierung", "Heading2")]
    blocks += [bullet(item) for item in plan["differentiation"]]
    blocks += [paragraph("Hausaufgabe", "Heading2"), paragraph(plan["homework"]), paragraph("Materialübersicht", "Heading2")]
    blocks += [bullet(item) for item in plan["materials"]]
    sect = w("sectPr", "", w("pgSz", 'w:w="11906" w:h="16838" w:orient="portrait"') + w("pgMar", 'w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"'))
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document {XMLNS} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>{''.join(blocks)}{sect}</w:body></w:document>'''


def content_types():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>'''


def rels():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'''


def write_docx(path, plan):
    path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().replace(microsecond=0).isoformat() + "Z"
    core = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(plan["title"])}</dc:title><dc:language>de-DE</dc:language><dcterms:created xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:type="dcterms:W3CDTF">{now}</dcterms:created></cp:coreProperties>'''
    app = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Standard Library DOCX Generator</Application><DocSecurity>0</DocSecurity><ScaleCrop>false</ScaleCrop></Properties>'''
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types())
        archive.writestr("_rels/.rels", rels())
        archive.writestr("word/document.xml", document_xml(plan))
        archive.writestr("word/styles.xml", styles_xml())
        archive.writestr("docProps/core.xml", core)
        archive.writestr("docProps/app.xml", app)


# Complete structured lesson-plan data.
PLANS = [
    (ROOT / "Informatik/Klasse 6/01_Unterricht/informatik_klasse-6_algorithmen_unterrichtsverlauf_2026-12-16.docx", {"title": "Unterrichtsverlauf: Algorithmen", "subtitle": "Informatik · Klasse 6 · Algorithmen · 16.12.2026 · Dauer: 45 Minuten", "goal": "Die Lernenden verstehen einen Algorithmus als eindeutige, geordnete Anleitung mit einem klaren Ende und können einfache Algorithmen erstellen, ordnen und auf Fehler prüfen.", "competencies": ["Alltagsabläufe als Schrittfolgen beschreiben", "die Merkmale eines Algorithmus erklären", "Reihenfolgen ordnen und fehlende Schritte erkennen", "einen eigenen Algorithmus verständlich formulieren"], "table": [["Zeit", "Phase", "Inhalt", "Sozialform", "Material"], ["5 Min.", "Einstieg", "Alltagsalgorithmus: Rührei oder Schulweg als Schrittfolge sammeln.", "Plenum", "Tafel"], ["8 Min.", "Erarbeitung", "Definition: Anleitung mit eindeutigen Schritten und einem Ende.", "Unterrichtsgespräch", "Arbeitsblatt"], ["10 Min.", "Übung", "Käsebrot: fünf Schritte in die richtige Reihenfolge bringen.", "Partnerarbeit", "Arbeitsblatt"], ["8 Min.", "Fehlersuche", "Roboter „Saft-Einschenker“ prüfen; fehlenden Schritt „Schließe die Flasche“ ergänzen.", "Partnerarbeit", "Arbeitsblatt"], ["10 Min.", "Anwendung", "Eigenen Algorithmus für das Lieblingsfrühstück schreiben.", "Einzelarbeit", "Arbeitsblatt"], ["4 Min.", "Sicherung", "Ergebnisse vergleichen und wichtigste Merkmale reflektieren.", "Plenum", "Tafel"]], "differentiation": ["Basis: Wortkasten nutzen und Schritte mit Bild- oder Satzbausteinen formulieren.", "Standard: alle Aufgaben selbstständig bearbeiten.", "Profi: einen Schritt als Schleife mit „WIEDERHOLE … BIS“ formulieren."], "homework": "Beschreibe zu Hause einen Alltagsalgorithmus mit mindestens sechs eindeutigen Schritten.", "materials": ["Arbeitsblatt PNG: informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.png", "Arbeitsblatt PDF: informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.pdf", "HTML-Quelle: informatik_klasse-6_algorithmen_arbeitsblatt_2026-12-16.html"]}),
    (ROOT / "Informatik/WP8/01_Unterricht/informatik_wp8_ki-generativ-diskriminativ_unterrichtsverlauf_2026-12-16.docx", {"title": "Unterrichtsverlauf: Diskriminative und generative KI", "subtitle": "Informatik · WP8 · Diskriminative und generative KI · 16.12.2026 · Dauer: 45 Minuten", "goal": "Die Lernenden unterscheiden diskriminative KI, die Eingaben Klassen oder Labels zuordnet, von generativer KI, die neue Inhalte erzeugt, und wenden die Unterscheidung auf Beispiele an.", "competencies": ["diskriminative und generative KI anhand ihrer Ausgabe unterscheiden", "Wahrscheinlichkeiten bei einer Textgenerierung nachvollziehen", "KI-Anwendungen begründet zuordnen", "eine eigene KI-Idee beschreiben und reflektieren"], "table": [["Zeit", "Phase", "Inhalt", "Sozialform", "Material"], ["6 Min.", "Einstieg", "Station A: Spam-Filter ordnet Nachrichten zu.", "Partnerarbeit", "Interaktive Station"], ["9 Min.", "Erarbeitung", "Merkmale klären: Label bei diskriminativer KI, neues Werk bei generativer KI.", "Plenum", "Tafel, Arbeitsblatt"], ["9 Min.", "Station B", "Text-Generator: Wort-für-Wort-Wahrscheinlichkeit; jeder Durchlauf kann anders sein.", "Partnerarbeit", "Interaktive Station"], ["8 Min.", "Sicherung", "Merksatz: „Was ist das?“ vs. „Was könnte daraus entstehen?“; D/G zuordnen.", "Plenum", "Arbeitsblatt"], ["9 Min.", "Transfer", "Eigene KI-Idee entwickeln und Mini-Quiz bearbeiten.", "Einzel-/Partnerarbeit", "Arbeitsblatt"], ["4 Min.", "Abschluss", "Begründungen austauschen und offene Fragen sammeln.", "Plenum", "Tafel"]], "differentiation": ["Basis: Station A und B gemeinsam am Beamer bearbeiten.", "Standard: Arbeitsblatt-Aufgaben 1–3 selbstständig bearbeiten.", "Profi: eine KI nennen, die beides kann, und die Einordnung begründen."], "homework": "Finde ein Beispiel für diskriminative und eines für generative KI und begründe jeweils die Zuordnung in zwei Sätzen.", "materials": ["Arbeitsblatt PNG: informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt_2026-12-16.png", "Arbeitsblatt PDF: informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt_2026-12-16.pdf", "HTML-Quelle: informatik_wp8_ki-generativ-diskriminativ_arbeitsblatt_2026-12-16.html", "Interaktive Station: informatik_wp8_ki-generativ-diskriminativ_interaktiv.html"]}),
    (ROOT / "Spanisch/Q2/01_Unterricht/spanisch_q2_resumen_redemittel_unterrichtsverlauf_2026-12-16.docx", {"title": "Unterrichtsverlauf: Resumen de un texto – Redemittel", "subtitle": "Spanisch · Q2 · Resumen de un texto: Redemittel · 16.12.2026 · Dauer: 45 Minuten", "goal": "Die Lernenden kennen den Aufbau eines resumen, nutzen passende Redemittel und verfassen die ersten vier Sätze einer sachlichen Zusammenfassung.", "competencies": ["den Aufbau von Einleitung, Hauptteil und Schluss erklären", "Redemittel passend zu den Teilen eines resumen einsetzen", "im Präsens und mit eigenen Worten zusammenfassen", "einen Text mithilfe einer Checkliste überarbeiten"], "table": [["Zeit", "Phase", "Inhalt", "Sozialform", "Material"], ["5 Min.", "Einstieg", "Aufbau eines resumen: Einleitung, Hauptteil, Schluss ordnen.", "Plenum", "Tafel, Arbeitsblatt"], ["10 Min.", "Erarbeitung", "Redemittel sichern: „El texto «…», escrito por … y publicado en … el …, trata de …“; „En primer lugar…“, „A continuación…“, „Según el autor…“; „Para terminar…“, „En resumen…“.", "Unterrichtsgespräch", "Arbeitsblatt"], ["7 Min.", "Regeln", "Präsens, eigene Worte, keine eigene Meinung: gemeinsam an Beispielen prüfen.", "Partnerarbeit", "Arbeitsblatt"], ["13 Min.", "Anwendung", "Die ersten vier Sätze eines resumen schreiben und mit der Checkliste prüfen.", "Einzelarbeit", "Arbeitsblatt"], ["6 Min.", "Sicherung", "Sätze vergleichen, Redemittel markieren und Verbesserungen begründen.", "Partner-/Plenumsarbeit", "Tafel"], ["4 Min.", "Ausblick", "Hausaufgabe erklären und Qualitätskriterien festhalten.", "Plenum", "Tafel"]], "differentiation": ["Basis: Satzanfänge übernehmen und mit Informationen aus dem Text ergänzen.", "Standard: eigene Sätze mit passenden Konnektoren formulieren.", "Profi: „sin embargo“ oder „por lo tanto“ sinnvoll einbauen."], "homework": "Schreibe ein resumen zu einem Text aus dem Lehrbuch (ca. 120 Wörter).", "materials": ["Arbeitsblatt PNG: spanisch_q2_resumen_redemittel_arbeitsblatt_2026-12-16.png", "Arbeitsblatt PDF: spanisch_q2_resumen_redemittel_arbeitsblatt_2026-12-16.pdf", "HTML-Quelle: spanisch_q2_resumen_redemittel_arbeitsblatt_2026-12-16.html"]})
]


if __name__ == "__main__":
    for output, plan in PLANS:
        write_docx(output, plan)
        print(output.relative_to(ROOT))
