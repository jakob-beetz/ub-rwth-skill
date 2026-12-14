#!/usr/bin/env python3
"""Suche im Bestand der UB RWTH Aachen (ISIL DE-82) ueber die offene lobid-resources-API (hbz).
Nur Standardbibliothek. Keine Authentifizierung noetig."""
import argparse, json, sys, urllib.parse, urllib.request

API = "https://lobid.org/resources/search"
ISIL = "DE-82"


def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "ub-rwth-skill/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def build_filter(a):
    f = []
    if not a.all_libraries:
        f.append(f'hasItem.heldBy.isil:"{ISIL}"')
    if a.online:
        f.append("_exists_:fulltextOnline.id")
    if a.type:
        f.append(f"type:{a.type}")
    if a.year_from or a.year_to:
        f.append(f"publication.startDate:[{a.year_from or '*'} TO {a.year_to or '*'}]")
    return " AND ".join(f)


def enrich(members):
    """Online-Datensaetze haben oft keinen Abstract/TOC; diese haengen an der Druckausgabe.
    Ueber die ISBN im ganzen Verbund nachschlagen."""
    extra = {}
    isbns = sorted({i for m in members if "abstract" not in m for i in m.get("isbn", [])})
    for i in range(0, len(isbns), 20):
        q = " OR ".join(f'isbn:"{x}"' for x in isbns[i:i + 20]) + " AND _exists_:abstract"
        for r in get({"q": q, "size": 100, "format": "json"}).get("member", []):
            for x in r.get("isbn", []):
                extra.setdefault(x, r)
    for m in members:
        if "abstract" in m:
            continue
        for x in m.get("isbn", []):
            if x in extra:
                for k in ("abstract", "tableOfContents", "description"):
                    if k in extra[x]:
                        m.setdefault(k, extra[x][k])
                m["_enriched_from"] = extra[x]["id"]
                break


def show(m, full):
    year = (m.get("publication") or [{}])[0].get("startDate", "?")
    auth = "; ".join(c["agent"]["label"] for c in m.get("contribution", [])[:4] if "agent" in c)
    online = [e["id"] for e in m.get("fulltextOnline", [])]
    mine = [i.get("electronicLocator") for i in m.get("hasItem", [])
            if i.get("heldBy", {}).get("isil") == ISIL and i.get("electronicLocator")]
    print(f"## {m.get('title')} ({year})")
    if auth: print(f"   Autoren:   {auth}")
    if m.get("isbn"): print(f"   ISBN:      {m['isbn'][0]}")
    print(f"   lobid:     {m['id'].rstrip('#!')}")
    if online: print(f"   Online:    {online[0]}")
    if mine: print(f"   RWTH-Zugang (nur im RWTH-Netz/VPN): {mine[0]}")
    if m.get("abstract"):
        t = m["abstract"][0]
        print(f"   Abstract:  {t if full else t[:300] + ('...' if len(t) > 300 else '')}")
        if m.get("_enriched_from"): print(f"   (Abstract/TOC aus Druckausgabe {m['_enriched_from'].rstrip('#!')})")
    for t in m.get("tableOfContents", [])[:2]: print(f"   Inhaltsverzeichnis (PDF): {t['id']}")
    for t in m.get("description", [])[:1]: print(f"   Inhaltstext: {t['id']}")
    print()


def main():
    p = argparse.ArgumentParser(description="UB RWTH Aachen Suche (lobid-resources)")
    p.add_argument("query", nargs="?", help='Freitext, z.B. \'Beetz AND "building information"\'')
    p.add_argument("--raw", action="store_true", help="query unveraendert als lobid/Lucene-Query verwenden")
    p.add_argument("--author"); p.add_argument("--title"); p.add_argument("--abstract", help="Begriffe im Abstract")
    p.add_argument("--online", action="store_true", help="nur online verfuegbar (fulltextOnline)")
    p.add_argument("--all-libraries", action="store_true", help="ganzer hbz-Verbund statt nur DE-82")
    p.add_argument("--type", help="z.B. Book, Periodical, Article")
    p.add_argument("--year-from"); p.add_argument("--year-to")
    p.add_argument("--max", type=int, default=10)
    p.add_argument("--enrich", action="store_true", help="fehlende Abstracts/TOC ueber ISBN aus Druckausgaben holen")
    p.add_argument("--full", action="store_true", help="Abstract ungekuerzt")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    q = a.query if (a.query and (a.raw or "AND" in a.query or "OR" in a.query or ":" in a.query)) else None
    if a.query and q is None:  # Freitext: alle Woerter muessen vorkommen
        q = " AND ".join(a.query.split())
    parts = [x for x in [q, a.author and f"contribution.agent.label:{a.author}",
                         a.title and f'title:"{a.title}"', a.abstract and f"abstract:({a.abstract})"] if x]
    query = " AND ".join(f"({x})" for x in parts) or "*"
    params = {"q": query, "size": a.max, "format": "json"}
    flt = build_filter(a)
    if flt: params["filter"] = flt
    try:
        d = get(params)
    except Exception as e:
        sys.exit(f"Fehler bei lobid-Abfrage: {e}")
    members = d.get("member", [])
    if a.enrich: enrich(members)
    if a.json:
        json.dump({"query": query, "filter": flt, "totalItems": d.get("totalItems"), "member": members},
                  sys.stdout, ensure_ascii=False, indent=1)
        return
    print(f"# {d.get('totalItems', 0)} Treffer  (q={query} | filter={flt})\n")
    for m in members: show(m, a.full)


if __name__ == "__main__":
    main()
