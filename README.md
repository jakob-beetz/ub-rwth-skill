# ub-rwth-skill

Agent-Skill für die Katalogsuche im Bestand der **Universitätsbibliothek der RWTH Aachen**
(ISIL `DE-82`) über die offene [lobid-resources-API](https://lobid.org/resources) des hbz.
Funktioniert in Hermes und in jedem Agenten, der dem
[Agent Skills](https://agentskills.io/specification)-Format folgt (Claude Code, Codex u. a.).

Kein Login, kein API-Key, keine Konfiguration. Alle Abfragen sind rein lesend.

## Was der Skill kann

- Titel, Autoren, Abstracts, Inhaltsverzeichnisse und Online-Verfügbarkeit im RWTH-Bestand suchen
- auf den gesamten hbz-Verbund ausweiten (`--all-libraries`)
- Signaturen und Exemplare nachschlagen (E-Book-Aufnahme vs. gedrucktes Exemplar)
- Namensvetter disambiguieren (z. B. `contribution.agent.label:"Beetz, Jakob"`)
- fehlende Abstracts über die ISBN der Druckausgabe nachladen (`--enrich`)

## Installation

### Hermes

```bash
hermes skills install jakob-beetz/ub-rwth-skill/ub-rwth
```

Das ist die Kurzform; ausgeschrieben funktioniert auch
`hermes skills install jakob-beetz/ub-rwth-skill/skills/ub-rwth`.
Ein `github:`-Präfix gibt es in dieser Hermes-Version nicht — der Identifier ist
`owner/repo/<skill>`, das Repo muss `skills/<skill>/` enthalten.

Optional als Tap registrieren (für `hermes skills update` und Browse-Ansicht):

```bash
hermes skills tap add jakob-beetz/ub-rwth-skill
hermes skills tap list
```

Geteiltes Verzeichnis statt Installation (z. B. Chair-NFS-Share, alle Rechner holen
Änderungen per `git pull`):

```yaml
# ~/.hermes/config.yaml
skills:
  external_dirs:
    - /pfad/zu/ub-rwth-skill/skills
```

Hinweis: `external_dirs` ist keine Schreibschranke — bei Schreibrechten kann der Agent
Dateien dort ändern. Für read-only-Freigaben Dateirechte setzen.

### Andere Agenten

```bash
git clone https://github.com/jakob-beetz/ub-rwth-skill.git ~/.agents/skills-repo
ln -s ~/.agents/skills-repo/skills/ub-rwth ~/.agents/skills/ub-rwth
```

### Ohne Agent (reines CLI-Werkzeug)

Das Suchskript ist eigenständig und braucht nur Python ≥ 3.8 (Standardbibliothek):

```bash
python3 skills/ub-rwth/scripts/search_ub_rwth.py --help
python3 skills/ub-rwth/scripts/search_ub_rwth.py --author Beetz --max 20
python3 skills/ub-rwth/scripts/search_ub_rwth.py --title Bauentwurfslehre --year-from 2010 --max 40
python3 skills/ub-rwth/scripts/search_ub_rwth.py 'contribution.agent.label:"Beetz, Jakob"' --max 30
```

Unter Windows `python` statt `python3`.

## Beispielausgabe

```
# 7 Treffer  (q=(contribution.agent.label:"Beetz, Jakob") | filter=hasItem.heldBy.isil:"DE-82")

## Building Information Modeling (2021)
   Autoren:   Borrmann, André; König, Markus; Koch, Christian; Beetz, Jakob
   ISBN:      9783658333614
   lobid:     http://lobid.org/resources/99371115332106441
   Online:    https://doi.org/10.1007/978-3-658-33361-4
   RWTH-Zugang (nur im RWTH-Netz/VPN): https://eu04.alma.exlibrisgroup.com/...
```

## Struktur

| Datei | Inhalt |
|---|---|
| `SKILL.md` | Anweisungen für den Agenten: Aufruf, Optionen, Recherche- und Antwortregeln |
| `reference.md` | API-Details, Query-Syntax, Testergebnisse |
| `scripts/search_ub_rwth.py` | Suchskript (stdlib only) |

## Lizenz

Code und Skill-Text: MIT — siehe [LICENSE](LICENSE).
Die abgefragten Katalogdaten unterliegen der Lizenz der Quelle (lobid/hbz: CC0).
