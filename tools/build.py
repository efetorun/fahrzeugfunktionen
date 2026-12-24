#!/usr/bin/env python3
"""Erzeugt die statische Lernseite aus tools/katalog.json und content/*.json.

Aufruf:  python3 tools/build.py
Neue Funktion lernen: content/<ID>.json anlegen und das Skript erneut ausführen.
"""
import html
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KATALOG = json.load(open(os.path.join(ROOT, "tools", "katalog.json"), encoding="utf-8"))
CONTENT_DIR = os.path.join(ROOT, "content")

SITE_TITEL = "Fahrzeugfunktionen verstehen"
SITE_SUB_DE = "Lernnotizen zu den Funktionen aus dem Audi Technology Portal"
SITE_SUB_TR = "Audi Technology Portal'daki araç fonksiyonları üzerine öğrenme notları"
HINWEIS = ("Private, inoffizielle Lernseite. Keine Verbindung zur AUDI AG. "
           "Alle Erklärungen sind in eigenen Worten verfasst; maßgeblich sind die Originalartikel im "
           "<a href=\"https://www.audi-technology-portal.de/en/\" rel=\"noopener\">Audi Technology Portal</a> "
           "und die Betriebsanleitung des jeweiligen Fahrzeugs. · "
           "Resmî olmayan, kişisel bir öğrenme sitesidir; AUDI AG ile bağlantısı yoktur.")

e = html.escape


def load_content():
    data = {}
    if not os.path.isdir(CONTENT_DIR):
        return data
    for fn in sorted(os.listdir(CONTENT_DIR)):
        if fn.endswith(".json"):
            c = json.load(open(os.path.join(CONTENT_DIR, fn), encoding="utf-8"))
            data[c["id"]] = c
    return data


def page(title, body, prefix=""):
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body class="lang-both">
<div class="wrap">
{body}
<footer class="site">{HINWEIS}<br>Stand: {date.today().strftime('%d.%m.%Y')}</footer>
</div>
<script src="{prefix}assets/app.js"></script>
</body>
</html>
"""


def fmt_datum(iso):
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


def build_index(content):
    funcs = KATALOG["funktionen"]
    gelernt = sum(1 for f in funcs if f["id"] in content)
    gesamt = len(funcs)
    learned = sorted((f for f in funcs if f["id"] in content),
                     key=lambda f: (content[f["id"]]["gelernt_am"], f["reihenfolge"]), reverse=True)
    zuletzt = ""
    if learned:
        zuletzt = ('<div class="card"><h2 style="font-size:1.05rem;margin:0 0 8px">Zuletzt hinzugefügt '
                   '<span class="meta">· Son eklenenler</span></h2><ul style="margin:0;padding-left:1.1em">' +
                   "".join(f'<li data-id="{f["id"]}"><a href="funktionen/{f["id"]}.html">{e(content[f["id"]]["titel_de"])}</a> '
                           f'<span class="meta">· {fmt_datum(content[f["id"]]["gelernt_am"])}</span></li>'
                           for f in learned[:10]) + "</ul></div>")
    parts = [f"""<header class="site">
<h1>{e(SITE_TITEL)}</h1>
<p>{e(SITE_SUB_DE)}</p>
<p>{e(SITE_SUB_TR)}</p>
</header>
<div class="card">
<div class="progress"><strong><span id="n-auf">0</span> von {gelernt} geöffnet <span class="meta">· {gelernt} fonksiyondan açtıkların</span></strong>
<div class="bar" id="balken" role="progressbar" aria-label="Geöffnet / Açılan" aria-valuenow="0" aria-valuemin="0" aria-valuemax="{gelernt}"><span style="width:0%"></span></div>
<span class="meta">{gelernt} von {gesamt} Funktionen sind fertig beschrieben · {gesamt} fonksiyondan {gelernt} tanesi hazır</span></div>
</div>
{zuletzt}
<div class="controls">
<input type="search" id="suche" placeholder="Funktion suchen … / Fonksiyon ara …" aria-label="Suche">
<button class="chip" data-filter="alle" aria-pressed="true">Alle · Hepsi</button>
<button class="chip" data-filter="neu" aria-pressed="false">Neu · Açmadıklarım <span data-zahl="neu"></span></button>
<button class="chip" data-filter="auf" aria-pressed="false">Geöffnet · Açtıklarım <span data-zahl="auf"></span></button>
</div>"""]
    def art_txt(f):
        return "1 Artikel" if len(f["artikel"]) == 1 else f"{len(f['artikel'])} Artikel"

    geplant = []
    for bereich in KATALOG["bereiche"]:
        items = sorted((f for f in funcs if f["bereich"] == bereich), key=lambda f: f["reihenfolge"])
        geplant += [f for f in items if f["id"] not in content]
        fertig = [f for f in items if f["id"] in content]
        if not fertig:
            continue
        parts.append(f'<div data-gruppe><h2 class="bereich">{e(bereich)} <span class="meta" data-stand></span></h2><ul class="liste">')
        for f in fertig:
            c = content[f["id"]]
            parts.append(
                f'<li data-status="neu" data-id="{f["id"]}"><span class="nr">{f["reihenfolge"]}</span>'
                f'<span class="fname"><a href="funktionen/{f["id"]}.html">{e(c["titel_de"])}</a>'
                f'<small>{e(c["titel_tr"])} · {art_txt(f)}</small></span>'
                f'<button class="haken" type="button" aria-pressed="false" '
                f'aria-label="Geöffnet / Açıldı: {e(c["titel_de"])}"></button></li>')
        parts.append("</ul></div>")
    if geplant:
        geplant.sort(key=lambda f: f["reihenfolge"])
        parts.append(f'<details class="geplant" data-gruppe><summary>Noch nicht beschrieben · Henüz hazırlanmadı ({len(geplant)})</summary><ul class="liste">')
        for f in geplant:
            parts.append(f'<li data-status="geplant"><span class="nr">{f["reihenfolge"]}</span>'
                         f'<span class="fname">{e(f["name"])}<small>{f["id"]} · {art_txt(f)}</small></span></li>')
        parts.append("</ul></details>")
    parts.append('<p class="meta">Geöffnete Seiten werden automatisch grün markiert; der Kreis rechts schaltet die Markierung um. '
                 'Gespeichert wird nur in diesem Browser. · Açtığın sayfalar otomatik yeşil olur; sağdaki daireye dokunarak '
                 'işareti kendin de değiştirebilirsin. Bu bilgi yalnızca bu tarayıcıda saklanır.</p>')
    return page(SITE_TITEL, "\n".join(parts))


def zwei(de, tr):
    def block(items, lang, label, cls):
        if isinstance(items, str):
            inner = f"<p>{e(items)}</p>"
        else:
            inner = "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"
        return f'<div class="{cls}" lang="{lang}"><div class="lang">{label}</div>{inner}</div>'
    return ('<div class="zwei">' + block(de, "de", "Deutsch", "only-de") +
            block(tr, "tr", "Türkçe", "only-tr") + "</div>")


def build_funktion(f, c):
    out = [f'<a class="crumb" href="../index.html">← Übersicht / Genel bakış</a>',
           f'<div class="titel"><h1>{e(c["titel_de"])}</h1><div class="tr-sub">{e(c["titel_tr"])}</div>'
           f'<div class="meta">{f["id"]} · {e(f["bereich"])} · gelernt am {fmt_datum(c["gelernt_am"])}</div></div>',
           '<div class="langswitch"><button class="chip" data-lang="both">Beide</button>'
           '<button class="chip" data-lang="de">Deutsch</button><button class="chip" data-lang="tr">Türkçe</button></div>',
           f'<section class="card kurz"><h2>Kurz erklärt <span class="tr">· Kısaca</span></h2>{zwei(c["kurz"]["de"], c["kurz"]["tr"])}</section>']
    for a in c["abschnitte"]:
        out.append(f'<section class="card"><h2>{e(a["titel_de"])} <span class="tr">· {e(a["titel_tr"])}</span></h2>'
                   f'{zwei(a["de"], a["tr"])}</section>')
    if c.get("begriffe"):
        rows = "".join(f'<tr><td><strong>{e(b["de"])}</strong></td><td>{e(b["tr"])}</td><td>{e(b["erklaerung_tr"])}</td></tr>'
                       for b in c["begriffe"])
        out.append('<section class="card"><h2>Fachbegriffe <span class="tr">· Terimler</span></h2>'
                   '<table class="begriffe"><thead><tr><th>Deutsch</th><th>Türkçe</th><th>Açıklama</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></section>')
    if c.get("quiz"):
        qs = []
        for i, q in enumerate(c["quiz"], start=1):
            qs.append(f'<details class="quiz"><summary>{i}. <span class="only-de">{e(q["frage_de"])}</span>'
                      f'<span class="only-tr"> {e(q["frage_tr"])}</span></summary>'
                      f'<div class="antwort"><div class="only-de">{e(q["antwort_de"])}</div>'
                      f'<div class="only-tr">{e(q["antwort_tr"])}</div></div></details>')
        out.append('<section class="card"><h2>Kurztest <span class="tr">· Kısa test</span></h2>'
                   '<p class="meta">Frage antippen, um die Antwort zu sehen. · Cevabı görmek için soruya dokun.</p>'
                   + "".join(qs) + "</section>")
    quellen, gesehen = [], set()
    for q in list(f["artikel"]) + list(c.get("weitere_quellen", [])):
        if q["url"] not in gesehen:
            gesehen.add(q["url"])
            quellen.append(q)
    li = "".join(f'<li><a href="{e(q["url"])}" rel="noopener">{e(q["title"])}</a></li>' for q in quellen)
    out.append('<section class="card"><h2>Portal-Artikel zu dieser Funktion <span class="tr">· İlgili makaleler</span></h2>'
               f'<ol class="quellen">{li}</ol></section>')
    return page(f'{c["titel_de"]} – {SITE_TITEL}', "\n".join(out), prefix="../")


def main():
    content = load_content()
    ids = {f["id"]: f for f in KATALOG["funktionen"]}
    unknown = [k for k in content if k not in ids]
    if unknown:
        raise SystemExit(f"Unbekannte Funktions-IDs in content/: {unknown}")
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(build_index(content))
    os.makedirs(os.path.join(ROOT, "funktionen"), exist_ok=True)
    for fid, c in content.items():
        with open(os.path.join(ROOT, "funktionen", f"{fid}.html"), "w", encoding="utf-8") as fh:
            fh.write(build_funktion(ids[fid], c))
    print(f"index.html + {len(content)} Funktionsseite(n) erzeugt")


if __name__ == "__main__":
    main()
