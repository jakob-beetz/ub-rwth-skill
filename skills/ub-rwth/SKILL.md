---
name: ub-rwth
description: Search the holdings of the RWTH Aachen University Library (UB RWTH, ISIL DE-82) via the open lobid-resources API (hbz union catalog). Use when the user asks to find books, e-books, online-available titles, abstracts or tables of contents at the RWTH library, by author, title, subject or abstract text.
version: 1.0.0
author: Jakob Beetz
license: MIT
platforms: [linux, macos, windows]
allowed-tools: Bash,Read
metadata:
  hermes:
    tags: [library, catalog, lobid, rwth, aachen, bibliography, marc]
---

# UB RWTH Aachen – Katalogsuche (lobid)

Durchsucht den Bestand der UB RWTH (ISIL `DE-82`) über `https://lobid.org/resources/search`.
Kein Login, kein API-Key, keine Konfiguration. Details und Testergebnisse: [reference.md](reference.md).

## Aufruf

Das Skript liegt im Skill-Verzeichnis. Pfad einmal setzen, dann immer denselben Aufruf benutzen:

```bash
SKILL_DIR="${HERMES_HOME:-$HOME/.hermes}/skills/ub-rwth"   # ggf. anpassen
python3 "$SKILL_DIR/scripts/search_ub_rwth.py" [QUERY] [Optionen]
```

Auf Windows `python` statt `python3`. Läuft mit reiner Standardbibliothek (Python ≥ 3.8), keine Installation nötig.

| Option | Wirkung |
|---|---|
| `QUERY` | Freitext. Wörter werden mit AND verknüpft. Enthält er `AND`, `OR` oder `:`, wird er als lobid-Query unverändert benutzt (Phrasen in `"..."`). |
| `--author NAME` | Autorenname (z. B. `Beetz`) |
| `--title PHRASE` | Phrase im Titel |
| `--abstract TERMS` | Begriffe im Abstract (Standard ODER; für UND `"A AND B"`) |
| `--online` | nur online verfügbar (`fulltextOnline`) |
| `--type Book` | Ressourcentyp (Book, Periodical, Article) |
| `--year-from / --year-to` | Erscheinungsjahr |
| `--all-libraries` | ganzer hbz-Verbund statt nur RWTH |
| `--enrich` | fehlende Abstracts/Inhaltsverzeichnisse über die ISBN aus Druckausgaben nachladen |
| `--full` | Abstract ungekürzt |
| `--max N` | Trefferzahl (Standard 10) |
| `--json` | Rohdaten als JSON |

## Beispiele

```bash
# Online verfügbare Bücher von Beetz zu BIM, mit Abstract
python3 "$SKILL_DIR/scripts/search_ub_rwth.py" --author Beetz --title "building information" --online --enrich

# Suche im Abstract
python3 "$SKILL_DIR/scripts/search_ub_rwth.py" --abstract "BIM AND IFC" --type Book --max 20
```

## Autorensuche disambiguieren

`--author Beetz` trifft jede Person dieses Nachnamens im Verbund (über 100 Treffer: Jürgen, Manfred, Michael, Bernhard, Wilhelm, Andrea …). Für „Bücher von X“ zuerst mit **exakter Feldphrase** eingrenzen:

```bash
python3 "$SKILL_DIR/scripts/search_ub_rwth.py" 'contribution.agent.label:"Beetz, Jakob"' --max 30
```

- Schreibweise ist `Nachname, Vorname`; Abkürzungen wie `"Beetz, J."` liefern 0 Treffer.
- Freitext `'"Jakob Beetz"'` wird vom Skript zu `("Jakob AND Beetz")` umgebaut und liefert ebenfalls 0 — die Feldphrase benutzen.
- `--max` großzügig setzen (30–60); der Standard 10 schneidet ab, die Kopfzeile nennt die echte Gesamtzahl.
- `--all-libraries` bringt zusätzlich Parallelaufnahmen (andere ISBN-Ausgabe, abweichende Transliteration mit Umlauten) — nach Werk deduplizieren, nicht jede Aufnahme einzeln aufführen.

## Exemplare und Signaturen nachschlagen

Das Skript gibt keine Besitzangaben aus. Wenn der Nutzer wissen will, ob ein Titel gedruckt im Regal steht oder nur als E-Book lizenziert ist, den Datensatz als JSON lesen: `https://lobid.org/resources/<ID>` mit `Accept: application/json` per Python (`urllib.request`, read-only GET) holen und `hasItem[].heldBy.label` / `hasItem[].callNumber` filtern; `extent` liefert den Umfang.

- E-Book-Aufnahmen haben `callNumber: null` (Zugang nur über Alma/VPN) — bei gedruckten Ausgaben steht dort die echte Signatur (z. B. `(1)069501`, `01:ZH 3450 0001+43`).
- Dieselbe Aufnahme kann Druck- und Online-Ausgabe in getrennten Datensätzen führen: für Signaturen die Print-ISBN suchen, nicht die E-ISBN.
- Die Dublettenzahl zeigt sich in `hasItem` (mehrfach identische Signatur = mehrere Exemplare).
- `hasItem` kann Aachener Standorte **außerhalb** der UB nennen: „Gemeinsame Bibliothek der Lehrstühle“ bzw. „Kooperierende Bibliothek der Lehrstühle“ (Signaturen wie `202:FF - Ab 8`). Das ist vor Ort verfügbar, aber kein UB-Bestand — bei „haben wir das?“ beides getrennt nennen, statt den Titel als „nicht vorhanden“ zu melden.
- Bei leerer Antwort oder `JSONDecodeError`: kurze Pause, dann `curl -s -L -H "Accept: application/json" https://lobid.org/resources/<ID>.json` erneut (Rate-Limit, kein Fehler im Datensatz).

## Hinweise für die Antwort an den Nutzer

- Immer Titel, Jahr, Autoren, DOI/Online-Link und lobid-Link nennen; auf Wunsch („mit link“) jede Zeile als Tabelle mit beiden Links.
- Online-/Alma-Links führen bei lizenzierten Titeln (z. B. Springer) nur im RWTH-Netz oder per VPN zum Volltext; das dazusagen.
- Bei Auflagenreihen (z. B. Bauentwurfslehre, 24 Auflagen) eine Tabelle Jahr | ISBN | lobid bauen und die aktuelle Auflage mit Signatur hervorheben, statt alle Einträge als Fließliste zu wiederholen.
- Bringt `--online` 0 Treffer, das ausdrücklich sagen („kein Online-Volltext im RWTH-Bestand“), statt es zu verschweigen.
- Keine Monografie, sondern nur Aufsätze/Herausgeberschaften: das benennen und auf RWTH Publications (nicht von lobid erfasst) verweisen.
- E-Book-Datensätze haben oft kein Abstract; `--enrich` holt es aus der Druckausgabe (Quelle wird angezeigt).
- Inhaltsverzeichnisse sind PDF-Links (`pdftotext -layout` zum Lesen); lobid durchsucht sie nicht.
- Bei 0 Treffern: weniger AND-Begriffe, Wildcards nicht in Phrasen, ggf. `--all-libraries` ausprobieren.
- Nichts wird geschrieben oder gesendet; nur lesende Abfragen.

## Nicht abgedeckt

OAI-PMH von RWTH Publications (`https://publications.rwth-aachen.de/oai2d`, MARC21, nur Harvesting), SRU und Primo. Siehe reference.md.

## Wartung dieser Kopie

Die kanonische, veröffentlichbare Fassung liegt in diesem Repo
(`jakob-beetz/ub-rwth-skill`, MIT). Nach Änderungen beide Seiten angleichen —
`diff -r <repo>/skills/ub-rwth ~/.hermes/skills/ub-rwth` —, sonst laufen geteilte
und lokale Version auseinander. In Beispielen nie `~/.hermes/...` fest verdrahten,
sondern `SKILL_DIR="${HERMES_HOME:-$HOME/.hermes}/skills/ub-rwth"`, sonst scheitert
der Skill in fremden Installationen und Profilen.
