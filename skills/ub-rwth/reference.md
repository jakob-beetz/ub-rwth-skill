# UB RWTH Aachen: Schnittstellen und Suche – Zusammenfassung

Stand: 2026-11-11. Alle Aussagen wurden per `curl` getestet, außer wo "nicht getestet" steht.

## 1. Verfügbare Schnittstellen

| Schnittstelle | Zweck | Status |
|---|---|---|
| **lobid-resources** (hbz) `https://lobid.org/resources/search` | Verbundkatalog als JSON, RWTH-Bestand per Filter | **empfohlen**, offen, getestet |
| **OAI-PMH** `https://publications.rwth-aachen.de/oai2d` | Harvesting von RWTH Publications (Dissertationen, Aufsätze), MARC21 | `Identify` getestet, keine Suche |
| **Invenio-Suche** RWTH Publications | URL-basierte Suche im Publikationsserver | nur Software belegt (SHERPA), nicht getestet |
| **SRU** UB RWTH (DE-82) | Katalogsuche, PicaPlusXML | laut SIGEL vorhanden, Basis-URL nicht gefunden |
| **Primo / Z39.50 / lizenzierte Datenbanken** | – | brauchen eigene Lizenzen (UB-Jahresbericht 2015), keine REST-API gefunden |

## 2. lobid-Grundlagen

- Keine Authentifizierung, kein Key. Aus dem RWTH-Netz nutzbar (dort nicht getestet; evtl. Proxy/Firewall).
- Nur JSON(-LD). `format=bibtex|ris|marcxml|rdf|ttl` wird ignoriert und liefert JSON.
- Bestandsfilter RWTH: `filter=hasItem.heldBy.isil:"DE-82"` (**nicht** `heldBy.id` oder `owner.id`, die liefern 0).
- Freitext mit `AND` und Anführungszeichen verwenden. Ohne sie wird zu breit gesucht (776.196 Treffer für „Beetz building information modeling").
- `contribution.agent.label:Beetz AND title:"building information model*"` ergab 0 (Wildcard in Phrase). `contribution.agent.label:Beetz` plus `title:"building information"` funktioniert.
- Bulk: `format=jsonl`. Rate-Limits nicht dokumentiert gefunden.

## 3. Wichtige Felder

| Feld | Bedeutung |
|---|---|
| `id`, `almaMmsId`, `hbzId` | IDs |
| `type` | Book, Periodical, Article ... |
| `title`, `otherTitleInformation` | Titel / Untertitel |
| `contribution[].agent.label` | Autoren, `agent.id` = GND |
| `publication[]` | Ort, Verlag, `startDate` |
| `isbn`, `doi` | Identifikatoren |
| `subject`, `subjectslabels` | Schlagwörter, RVK |
| `medium` | Online-Ressource = `http://rdaregistry.info/termList/RDACarrierType/1018` |
| `hasItem[]` | Exemplare: `heldBy.isil`, Signatur; E-Books: Typ `DigitalDocument` + `electronicLocator` (Alma-Resolver) |
| `fulltextOnline[]` | Direktlinks (DOI) |
| `related[]` | Verknüpfte Ausgaben (Druck/Online) |
| `abstract[]` | Zusammenfassung/Klappentext, **durchsuchbar** (~2,36 Mio. Datensätze) |
| `tableOfContents[]` | nur Link auf Inhaltsverzeichnis-PDF |
| `description[]` | nur Link auf DNB-„Inhaltstext" (kleine HTML-Seite) |

## 4. Online verfügbare Bücher der RWTH

Drei funktionierende Filter (jeweils mit `hasItem.heldBy.isil:"DE-82" AND ...`):
1. `_exists_:fulltextOnline.id` (einfachste)
2. `medium.id:"http://rdaregistry.info/termList/RDACarrierType/1018"`
3. `hasItem.type:DigitalDocument`

Beispiel „Beetz building information": 5 Treffer, alle Borrmann/König/Koch/Beetz
(2015 `10.1007/978-3-658-05606-3`, 2018 `10.1007/978-3-319-92862-3`, 2021 `10.1007/978-3-658-33361-4`).
Die englische 2018er Ausgabe erscheint 3x (verschiedene Lizenzpakete).

**Zugriff:** DOI/Alma-Links öffnen lizenzierte Springer-Bücher nur im RWTH-Netz oder per VPN.

## 5. Abstracts und Inhaltsverzeichnisse

- Die RWTH-Online-Datensätze (E-Books) haben meist **kein** `abstract`/`tableOfContents`; beides hängt an den gedruckten Datensätzen derselben Titel.
- Lösung: Online-Datensatz → ISBN → im ganzen Verbund `isbn:"..." AND _exists_:abstract` (im Skill: `--enrich`).
- Inhaltsverzeichnis-PDFs sind ohne Login ladbar (Test: 13 Seiten, 323 KB, OCR-Text, `pdftotext` brauchbar).
- Volltext der Bücher durchsucht lobid nicht.
- `abstract:(A B)` sucht A **oder** B; für UND explizit `abstract:(A AND B)`. Mehrere harte Begriffe ergeben schnell 0 Treffer.

## 6. Zotero

- Kein Zotero-Konnektor für lobid bekannt.
- Wege: DOI/ISBN in Zotero „Eintrag über Identifikator hinzufügen" (nicht getestet), oder JSON per Skript in RIS/BibTeX umwandeln, oder per Zotero-MCP (`zotero_add_item`).

## 7. Offene Punkte

- Aus dem RWTH-Netz nicht getestet (Proxy?).
- SRU-Basis-URL der UB RWTH und Invenio-Such-API von RWTH Publications nicht verifiziert.
- Primo-REST-API: nichts gefunden.
