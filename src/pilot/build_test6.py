"""Build test6 from the 27 mined families never sampled into any batch. Run from the repo root: python3 -B src/pilot/build_test6.py
Writes data/pilot/corpus_test6.json (old corpus + test6, used as the retrieval corpus for test6), data/pilot/cases_test6.json (test6 only)
and annotation/split_v6.json. The old corpus.json and cases.json are not touched."""
import json, re, random, time, datetime as dt, urllib.request, urllib.error
D = dt.date.fromisoformat

def _get(u, tries=8):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(u, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(5 * (k + 1))

old = json.load(open("data/pilot/corpus.json"))
pool = json.load(open("data/pilot/families_v3_full.json"))
have = {d["family"] for d in old.values()}
fam = {k: v for k, v in pool.items() if k not in have}
ids = [d["document_number"] for v in fam.values() for d in v]
assert not set(ids) & set(old)
extra = {}
for i in range(0, len(ids), 20):
    u = ("https://www.federalregister.gov/api/v1/documents/" + ",".join(ids[i:i + 20]) +
         ".json?fields[]=document_number&fields[]=abstract&fields[]=dates&fields[]=correction_of&fields[]=corrections")
    for r in _get(u)["results"]: extra[r["document_number"]] = r

fmt = lambda s: D(s).strftime("%B %-d, %Y")
dropped, new, kept = [], {}, {}
for k, v in fam.items():
    ok = []
    for d in v:
        r = extra.get(d["document_number"], {})
        if fmt(d["effective_on"]) in " ".join((r.get("dates") or "").split()): ok.append(d)
        else: dropped.append(d["document_number"])
    if len(ok) >= 4:
        kept[k] = ok
        for d in ok:
            r = extra[d["document_number"]]
            new[d["document_number"]] = {**d, "family": k, "abstract": r.get("abstract") or "", "dates_text": r.get("dates") or "",
                                         "has_correction": bool(r.get("corrections")), "is_correction": bool(r.get("correction_of"))}

cases, today = [], D("2026-11-23")
for k, v in kept.items():   # same construction as build_pilot.py
    v = sorted(v, key=lambda d: d["publication_date"])
    topic = re.sub(r"\s+", " ", v[-1]["title"]).strip()
    base = {"family": k, "topic": topic}
    for d in v[1:]:
        p, e = D(d["publication_date"]), D(d["effective_on"])
        if e - p >= dt.timedelta(days=14):
            mid = p + (e - p) / 2
            for intent, t, h in [("valid_at", mid, today), ("known_at", mid, mid), ("valid_known", mid, mid)]:
                cases.append({**base, "intent": intent, "t": t.isoformat(), "h": h.isoformat(), "probe_doc": d["document_number"]})
    for d in v[1:]:
        p, e = D(d["publication_date"]), D(d["effective_on"])
        if p - e >= dt.timedelta(days=3):
            mid = e + (p - e) / 2
            for intent, h in [("valid_at", today), ("valid_known", mid)]:
                cases.append({**base, "intent": intent, "t": mid.isoformat(), "h": h.isoformat(), "probe_doc": d["document_number"], "kind": "retroactive"})
    cases.append({**base, "intent": "current", "t": today.isoformat(), "h": today.isoformat(), "probe_doc": None})

json.dump({**old, **new}, open("data/pilot/corpus_test6.json", "w"))
json.dump(cases, open("data/pilot/cases_test6.json", "w"))
json.dump({k: "test6" for k in kept}, open("annotation/split_v6.json", "w"), indent=1)
print(f"fetched {len(extra)} of {len(ids)}; dropped (date not in DATES text) {len(dropped)}: {dropped}")
print(f"families kept {len(kept)} of {len(fam)}; rules {len(new)}; cases {len(cases)}")
