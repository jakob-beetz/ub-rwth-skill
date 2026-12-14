# hermes-skills

Agent-Skills für die Hermes-CLI, nutzbar auch in anderen Agenten, die dem
[Agent Skills](https://agentskills.io/specification)-Format folgen (Claude Code, Codex u. a.).

## Enthaltene Skills

| Skill | Zweck | Abhängigkeiten |
|---|---|---|
| [`ub-rwth`](skills/ub-rwth/SKILL.md) | Bestand der Universitätsbibliothek der RWTH Aachen (ISIL `DE-82`) über die offene lobid-resources-API durchsuchen: Titel, Autoren, Abstracts, Inhaltsverzeichnisse, Online-Verfügbarkeit, Signaturen | Python ≥ 3.8, nur Standardbibliothek |

## Installation

### Hermes

Als Tap hinzufügen (einmalig je Rechner):

```bash
hermes skills tap add <owner>/hermes-skills
hermes skills browse --source <owner>/hermes-skills
hermes skills install <owner>/hermes-skills/skills/ub-rwth
```

Ohne Tap direkt aus dem Repo installieren:

```bash
hermes skills install github:<owner>/hermes-skills/skills/ub-rwth
```

Alternativ als geteiltes Verzeichnis einbinden (z. B. Chair-NFS-Share, alle Skills
unter einem Pfad, Aktualisierung per `git pull`):

```yaml
# ~/.hermes/config.yaml
skills:
  external_dirs:
    - /pfad/zu/hermes-skills/skills
```

### Andere Agenten

```bash
git clone <repo-url> ~/.agents/skills-repo
ln -s ~/.agents/skills-repo/skills/ub-rwth ~/.agents/skills/ub-rwth
```

### Ohne Agent (reines CLI-Werkzeug)

Das Suchskript ist eigenständig und braucht nur Python 3:

```bash
python3 skills/ub-rwth/scripts/search_ub_rwth.py --author Beetz --max 20
```

## Nutzung

```bash
python3 skills/ub-rwth/scripts/search_ub_rwth.py --help
python3 skills/ub-rwth/scripts/search_ub_rwth.py --author Neufert --title Bauentwurfslehre --max 40
python3 skills/ub-rwth/scripts/search_ub_rwth.py 'contribution.agent.label:"Beetz, Jakob"' --max 30
```

Datenquelle ist die offene [lobid-resources-API](https://lobid.org/resources) des hbz
(CC0-Daten, keine Registrierung). Alle Abfragen sind rein lesend.

## Lizenz

MIT – siehe [LICENSE](LICENSE). Die abgefragten Katalogdaten unterliegen der Lizenz
der jeweiligen Quelle (lobid/hbz: CC0).
