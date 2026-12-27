# Projekt-Notizen – so wird an dieser Seite gearbeitet

Diese Datei ist die Übergabe für jede neue Sitzung mit Claude. Wer hier weiterarbeitet, liest sie zuerst.

## Ziel

- Alle Funktionen aus dem Audi Technology Portal verstehen: 99 Funktionen, zusammengefasst aus 409 Portal-Artikeln.
- Pro Tag **15 Funktionen**, ausführlich, auf **Deutsch und Türkisch**.
- Ergebnis ist diese GitHub-Pages-Seite: https://efetorun.github.io/fahrzeugfunktionen/
- Die Unterhaltung mit dem Repo-Inhaber läuft auf **Türkisch**; die Seiteninhalte sind zweisprachig (DE/TR).

## Stand (27.12.2026)

- **Alle 99 von 99 beschrieben.** Reihenfolge der Bearbeitung: ARCH-01, ARCH-02, ARCH-03, SW-01, ADAS-01, ADAS-06, ADAS-10, ADAS-12, ADAS-13, ADAS-14, CTRL-01, CTRL-02, MM-02, LIGHT-01, LIGHT-07, SAFE-01, SAFE-03, DT-01, DT-02, DT-07, DT-08, DT-10, CH-07, CH-10, ADAS-02, ADAS-03, ADAS-04, ADAS-05, ADAS-07, ADAS-08, ADAS-09, ADAS-15, ADAS-16, ADAS-17, ADAS-18, ADAS-21, CTRL-03, MM-01, MM-03, MM-06, LIGHT-02, LIGHT-03, LIGHT-05, LIGHT-06, SAFE-02, DT-03, DT-06, DT-09, DT-11, DT-13, DT-16, CH-01, CH-06, CH-08, CH-09, FUT-02, ADAS-11, ADAS-19, ADAS-20, ADAS-22, ADAS-23, ADAS-24, ADAS-25, ADAS-26, CTRL-04, CTRL-05, CTRL-06, CTRL-07, CTRL-08, CTRL-09, MM-04, MM-05, MM-07, LIGHT-04, SAFE-04, DT-04, DT-12, DT-14, DT-18, DT-20, DT-21, CH-02, CH-03, CH-04, CH-05, BODY-01, BODY-06, BODY-07, DT-05, DT-15, DT-17, DT-19, CH-11, BODY-02, BODY-03, BODY-04, BODY-05, FUT-01, FUT-03.
- Welche Funktion „gelernt“ ist, ergibt sich allein daraus, ob `content/<ID>.json` existiert.

**Keine offenen Funktionen mehr.** Neue Portal-Artikel oder Funktionen zuerst in `tools/katalog.json` eintragen, dann wie unten beschrieben eine Inhaltsdatei anlegen.

Die Reihenfolge allgemein: Funktionen mit hoher HiL-Relevanz zuerst, dann mittlere, niedrige, Rest; innerhalb davon in Katalogreihenfolge. `reihenfolge` im Katalog bildet das bereits ab – einfach die nächsten ohne Inhaltsdatei nehmen.

## Aufbau des Repos

| Pfad | Inhalt |
|---|---|
| `tools/katalog.json` | Alle 99 Funktionen: `id`, `name`, `bereich`, `reihenfolge`, `artikel` (Titel + URL der Portal-Artikel) |
| `content/<ID>.json` | Lerninhalt einer Funktion (Schema unten) |
| `tools/build.py` | Erzeugt `index.html` und `funktionen/<ID>.html` aus Katalog + Inhalten |
| `index.html` | Startseite: geöffnet/neu-Markierung, „Zuletzt hinzugefügt“, Suche/Filter, Liste nach Bereichen; noch nicht beschriebene Funktionen eingeklappt am Ende |
| `funktionen/<ID>.html` | Eine Seite pro gelernter Funktion |
| `assets/style.css`, `assets/app.js` | Design (inkl. Dark Mode, mobil) und Sprachumschalter/Suche |

Keine Abhängigkeiten außer Python 3. `.nojekyll` wird nicht gebraucht.

**Markierung „geöffnet“:** `assets/app.js` merkt sich beim Öffnen einer Funktionsseite die ID in `localStorage` (`ff-geoeffnet`), die Startseite färbt diese Einträge grün. Gilt pro Browser, keine Synchronisierung zwischen Handy und PC. `index.html` immer mit `tools/build.py` erzeugen, nicht von Hand ergänzen (`li[data-id]`, Zähler).

## Schema `content/<ID>.json`

```json
{
  "id": "ADAS-01",
  "titel_de": "…", "titel_tr": "…",
  "gelernt_am": "JJJJ-MM-TT",
  "kurz": {"de": "…", "tr": "…"},
  "abschnitte": [
    {"titel_de": "…", "titel_tr": "…", "de": ["Absatz", "…"], "tr": ["Paragraf", "…"]}
  ],
  "begriffe": [{"de": "Fachbegriff", "tr": "Türkçe karşılık", "erklaerung_tr": "kısa açıklama"}],
  "quiz": [{"frage_de": "…", "frage_tr": "…", "antwort_de": "…", "antwort_tr": "…"}],
  "weitere_quellen": [{"title": "…", "url": "…"}]
}
```

Übliche Abschnitte: Was macht die Funktion? · Wie funktioniert es / welche Systeme sind beteiligt? · Bedienung im Fahrzeug · So testet man es am HiL. Dazu 5–9 Fachbegriffe und 4–5 Quizfragen. Vorlage: `content/CH-10.json` oder `content/ADAS-01.json`.

`weitere_quellen` ist optional; doppelte URLs mit dem Katalog werden beim Bauen entfernt.

## Ablauf pro Tag

1. `git clone https://github.com/efetorun/fahrzeugfunktionen` (github.com ist erreichbar; `efetorun.github.io` aus der Shell meist nicht – live prüfen im Browser).
2. Die nächsten 15 IDs bestimmen (siehe oben).
3. Die Portal-Artikel der Funktion lesen (URLs in `katalog.json`, per WebFetch). Viele Artikel sind alt (2011–2018) und kurz; dann mit Allgemeinwissen ergänzen und vorsichtig formulieren („je nach Modell“). Für E³/PPE helfen die Audi-Pressemitteilungen.
4. `content/<ID>.json` schreiben, `gelernt_am` = heutiges Datum.
5. `python3 tools/build.py`
6. Prüfen: alle JSON gültig; Seiten bei 390 px und 1200 px ohne horizontalen Überlauf und ohne Konsolenfehler (Playwright).
   - `playwright install` ist im Container gesperrt (cdn.playwright.dev). Stattdessen `pip install playwright` und Chrome Headless Shell direkt laden: `https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.85/linux64/chrome-headless-shell-linux64.zip`, dann `chromium.launch(executable_path=…)`.
   - Portal-Artikel: `curl` auf audi-technology-portal.de ist gesperrt, WebFetch funktioniert. SAFE-Funktionen haben keine Katalogartikel → Allgemeinwissen + `weitere_quellen`.
7. Hochladen über die GitHub-Weboberfläche mit Claude in Chrome (der Inhaber ist dort angemeldet). Pro Ordner: `https://github.com/efetorun/fahrzeugfunktionen/upload/main/<ordner>` öffnen, Dateien in das File-Input laden, Commit-Zusammenfassung und Beschreibung ausfüllen, „Commit changes“.
   - `funktionen/` (neue HTML-Seiten), `content/` (neue JSON), Wurzel (`index.html`); `assets/` und `tools/` nur, wenn geändert.
   - Commit-Beschreibung:
     ```
     Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
     ```
   - Keine versteckten Dateien hochladen.
8. Unter „Actions“ warten, bis der letzte „pages build and deployment“ grün ist (frühere Läufe werden abgebrochen, das ist normal). Dann die Live-Seite im Browser prüfen.
9. Dem Inhaber auf Türkisch kurz melden, was neu ist, mit Link.

## Regeln für die öffentliche Seite

- Nur öffentlich zugängliche Portal-Informationen und Allgemeinwissen, **in eigenen Worten**. Keine Texte, Bilder, Videos oder Logos aus dem Portal kopieren; stattdessen auf die Originalartikel verlinken.
- **Keine internen Informationen** von Arbeitgeber oder Kunde: keine Testspezifikationen, Ticketnummern, Fehlercodes aus Projekten, Softwarestände, Prüfstandsdetails oder interne Bewertungen.
- Testideen im Abschnitt „So testet man es am HiL“ bleiben allgemein (wie man so etwas grundsätzlich an einem HiL prüft).
- Hinweis im Footer bleibt: inoffiziell, keine Verbindung zur AUDI AG.
- `noindex` bleibt gesetzt.
