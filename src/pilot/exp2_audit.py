"""E2 (date roles) and E3 (replacement chains) audits by a language model; not a human audit. Covers test5 and test6 clusters.
Run from the repo root:  python3 -B src/pilot/exp2_audit.py dates | chains | score [--dense]
The date auditor sees title, publication date and DATES text, not the recorded effective date. Audited values never replace the frozen labels."""
import os, sys, json, ast, random, collections, datetime as dt, statistics as st
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = [a for a in sys.argv[1:] if not a.startswith("--")][0]
exec(open(os.path.join(HERE, "controls_test5.py")).read().split('print(f"scorer')[0])
sys.path.insert(0, HERE); import codex_call
MODEL, RAW, OUT = "gpt-6-luna", "reports/exp2/raw", "reports/exp2"
ALL = json.load(open("data/pilot/corpus_test6.json"))   # old corpus + test6
s5 = json.load(open("annotation/split_v5.json")); s6 = json.load(open("annotation/split_v6.json"))
FAMS = collections.defaultdict(list)
for i, d in ALL.items():
    if d["family"] in s5 or d["family"] in s6: FAMS[d["family"]].append(i)
for v in FAMS.values(): v.sort(key=lambda i: (ALL[i]["publication_date"], i))

DATES = """For each official rule below, read its DATES statement and report:
- "start": the date from which the rule's action has effect (takes effect, becomes applicable, or a closure or window begins), as YYYY-MM-DD.
  If the statement gives a retroactive applicability date for the action, use that date. Comment deadlines and compliance dates are not the start.
- "end": the date on which the action stops having effect, if the statement gives one (for "through", "until", "to" windows), else null.
Use only the statement and the publication date. If no start can be determined, use null.
Reply with one JSON object only, mapping each id to {"start": ..., "end": ...}."""

CHAINS = """Each group below holds official rules that were grouped automatically because their titles look alike. Judge each group:
- "chain": the documents are successive versions of one standing rule or one recurring determination for the same subject, so that a later one
  updates or replaces an earlier one (annual rate or threshold updates for the same programme count).
- "events": the same kind of action on the same subject, but each document is a separate temporary event that does not replace the others
  (for example seasonal closures or one-off safety zones).
- "mixed": the documents concern different subjects, places, species or agencies that only share a title pattern.
Reply with one JSON object only, mapping each group id to {"verdict": "chain" | "events" | "mixed", "note": at most 12 words}."""

def run_calls(tag, items, size, build):
    jobs = [(f"{RAW}/{tag}_{b // size:02d}.json", build(items[b:b + size])) for b in range(0, len(items), size)]
    print(tag, len(jobs), "calls to", MODEL, flush=True)
    with ThreadPoolExecutor(4) as ex: ok = list(ex.map(lambda j: codex_call.call(j[0], j[1], MODEL), jobs))
    assert all(ok), f"{tag}: {ok.count(False)} calls failed; run again to retry them"
    ans = {}
    for p, _ in jobs: ans.update(json.load(open(p))["answers"])
    return ans

RULES = sorted(i for v in FAMS.values() for i in v)
GIDS = {f"G{k:03d}": f for k, f in enumerate(sorted(FAMS), 1)}

def dates():
    line = lambda i: f"{i} | {ALL[i]['title'][:140]} | published {ALL[i]['publication_date']} | DATES: {' '.join((ALL[i].get('dates_text') or '').split())[:700]}"
    ans = run_calls("audit_dates", RULES, 50, lambda ids: DATES + "\n\n" + "\n".join(map(line, ids)))
    json.dump(ans, open(f"{RAW}/audit_dates.json", "w"))

def parts(i):
    r = ALL[i].get("cfr_references"); r = ast.literal_eval(r) if isinstance(r, str) else r or []
    return ", ".join(sorted({f"{x.get('title')} CFR {x.get('part')}" for x in r}))

def chains():
    def block(g):
        v = FAMS[GIDS[g]]; v = v if len(v) <= 14 else sorted(random.Random(g).sample(v, 14), key=lambda i: ALL[i]["publication_date"])
        return f"### {g}\n" + "\n".join(f"- published {ALL[i]['publication_date']} | {ALL[i]['title'][:200]} | {parts(i)} | {(ALL[i].get('abstract') or '')[:260]}" for i in v)
    ans = run_calls("audit_chains", sorted(GIDS), 8, lambda gs: CHAINS + "\n\n" + "\n\n".join(map(block, gs)))
    json.dump({GIDS[g]: ans.get(g) for g in GIDS}, open(f"{OUT}/audit_chains.json", "w"), indent=1)

# Categories of the 20 test5 rules where the auditor's start differs from the recorded date: the project assistant's own reading of
# the DATES statements (not a human audit).  A: the recorded date is the end of the action.  B: retroactive applicability or actual notice,
# so which date counts is a choice.  C: confirmation, delay or change notice for another rule.  D: auditor misread or mixed-action statement.
CATS = {"A": "2013-03847 2014-05546 2015-00593 2015-19377 2016-02777 2021-02127 2022-01530", "B": "2013-03202 2014-00906 2015-02492",
        "C": "2013-27381 2014-13524 2015-27369 2017-20050 2023-05361 2017-10474 2015-12734", "D": "2017-02587 2016-09681 2018-04397"}

# End dates where the project's regex reader is wrong on the assistant's reading and the auditor right: a comment deadline, a later season
# or a phase-in or change date read as the end of the rule.
END_ERR = "2016-16190 2016-15168 2013-29059 2011-33849 2016-09907 2017-09096 2025-04126 2015-12734"

def score():
    def d(x):
        try: return D(str(x)[:10])
        except ValueError: return None
    K, DL = FROZEN
    B3 = (50, 1.5); SW = {"current": ("B3", (50, 1.5)), "valid_at": ("B3", (50, 1.5)), "known_at": ("B2", (100, 1.5)), "valid_known": ("B3", (50, 1.5))}
    SYS = {"B3 gated": lambda c: run("B3", c, *B3), "router over B2/B3 gated": lambda c: run(SW[route2(query(c))][0], c, *SW[route2(query(c))][1]),
           "v2": lambda c: run("v2", c, K, DL)}
    print(f"scorer: {'bge-small-en-v1.5' if DENSE else 'BM25'} | auditor {MODEL} (a model, not a human audit)")
    if os.path.exists(f"{OUT}/audit_chains.json"):
        V = {f: (v or {}).get("verdict", "?") for f, v in json.load(open(f"{OUT}/audit_chains.json")).items()}
        for batch, sp in (("test5", s5), ("test6", s6)):
            print(f"\n## cluster verdicts, {batch}: {dict(collections.Counter(V.get(f) for f in sp))}")
        print("\ntest5 template top-1 by cluster verdict (n cases)")
        for name, fn in SYS.items():
            r = {id(c): outcome(fn(c), c)[0] for c in test}
            by = collections.defaultdict(list)
            for c in test: by[V.get(c["family"], "?")].append(r[id(c)])
            print(f"  {name:26} all {st.mean(r.values()):.3f} | " + " | ".join(f"{k} {st.mean(v):.3f} ({len(v)})" for k, v in sorted(by.items())))
    if not os.path.exists(f"{RAW}/audit_dates.json"): return
    A = json.load(open(f"{RAW}/audit_dates.json"))
    mine = [i for i in RULES if i in C]   # test5 rules (test6 rules are not in the old corpus)
    for batch, ids in (("test5", mine), ("test6", [i for i in RULES if i not in C])):
        got = [i for i in ids if A.get(i) and d(A[i].get("start"))]
        diff = [i for i in got if d(A[i]["start"]) != D(ALL[i]["effective_on"])]
        print(f"\n## date audit, {batch}: {len(ids)} rules, start read for {len(got)}; start differs from the recorded effective date: {len(diff)}"
              f"; of these the recorded date equals the audited end: {sum(d(A[i].get('end')) == D(ALL[i]['effective_on']) for i in diff)}")
        if batch == "test5":
            ends = [(i, d(A[i].get("end")), common.vto(i)) for i in got]
            print(f"   end of validity: auditor and regex agree on {st.mean(a == b for _, a, b in ends):.3f}; auditor finds an end the regex misses {sum(a is not None and b is None for _, a, b in ends)}; the reverse {sum(a is None and b is not None for _, a, b in ends)}")
    # rescore test5 with audited dates
    base_gold = dict(GOLD); old_eff, old_vto = common.eff, common.vto
    aeff = {i: d(A[i].get("start")) for i in mine if A.get(i) and d(A[i].get("start"))}
    aend = {i: d(A[i].get("end")) for i in aeff}
    new_eff = lambda i: aeff.get(i) or old_eff(i)
    new_vto = lambda i: aend[i] if i in aeff else old_vto(i)
    got = {i for i in aeff if aeff[i] != old_eff(i)}
    listed = {i for v in CATS.values() for i in v.split()}
    assert got == listed, ("categories do not match the audit", got ^ listed)
    print("\ndisagreements by category (assistant's reading): " + ", ".join(f"{k} {len(v.split())}" for k, v in CATS.items()))
    def use(e, v):
        common.eff, common.vto = e, v
        globals()["eff"] = e
    results = {}
    use(new_eff, new_vto); newg = {id(c): gold(c) for c in test}; use(old_eff, old_vto)
    changed = sum(newg[id(c)] != base_gold[id(c)] for c in test)
    print(f"\ntest5 cases whose gold answer changes under audited dates: {changed} of {len(test)}")
    for name, fn in SYS.items():
        r0 = [fn(c) for c in test]
        use(new_eff, new_vto); r1 = [fn(c) for c in test]; use(old_eff, old_vto)
        hit = lambda r, g: st.mean(((not x) if g[id(c)] == "NONE" else bool(x) and x[0] == g[id(c)]) for x, c in zip(r, test))
        print(f"  {name:26} frozen labels {hit(r0, base_gold):.3f} | audited labels: system on recorded dates {hit(r0, newg):.3f}, system on audited dates {hit(r1, newg):.3f}")
    print("\n## partial rescoring: only some audited values applied, to labels and system alike (changed gold; top-1)")
    A_ids = set(CATS["A"].split()); AC = A_ids | set(CATS["C"].split())
    for label, ids_, ends in (("A only (end recorded as start)", A_ids, True), ("A and C (adds notices)", AC, True), ("all 20 starts, ends as before", got, False)):
        e2 = lambda i, s_=ids_: aeff[i] if i in s_ else old_eff(i)
        v2_ = (lambda i, s_=ids_: aend[i] if i in s_ else old_vto(i)) if ends else old_vto
        use(e2, v2_); g2 = {id(c): gold(c) for c in test}; rs = {n: [f(c) for c in test] for n, f in SYS.items()}; use(old_eff, old_vto)
        acc = {n: st.mean(((not x) if g2[id(c)] == "NONE" else bool(x) and x[0] == g2[id(c)]) for x, c in zip(r, test)) for n, r in rs.items()}
        print(f"  {label:34} changed {sum(g2[id(c)] != base_gold[id(c)] for c in test):3d} | " + " | ".join(f"{n} {a:.3f}" for n, a in acc.items()))
    E_ids = set(END_ERR.split())
    for label, starts in (("end errors only (comment dates etc.)", set()), ("A starts plus end errors", A_ids)):
        e2 = lambda i, s_=starts: aeff[i] if i in s_ else old_eff(i)
        v2_ = lambda i, s_=starts: aend[i] if i in s_ | E_ids else old_vto(i)
        use(e2, v2_); g2 = {id(c): gold(c) for c in test}; rs = {n: [f(c) for c in test] for n, f in SYS.items()}; use(old_eff, old_vto)
        acc = {n: st.mean(((not x) if g2[id(c)] == "NONE" else bool(x) and x[0] == g2[id(c)]) for x, c in zip(r, test)) for n, r in rs.items()}
        print(f"  {label:34} changed {sum(g2[id(c)] != base_gold[id(c)] for c in test):3d} | " + " | ".join(f"{n} {a:.3f}" for n, a in acc.items()))
    def screen(f):   # the CFR-part screen of review_fixes.py
        groups = []
        for i in FAMS[f]:
            r = ALL[i].get("cfr_references"); r = ast.literal_eval(r) if isinstance(r, str) else r or []
            q = {(str(x.get("title")), str(x.get("part"))) for x in r if str(x.get("part")) != "None"}
            if not q: continue
            for g in [g for g in groups if g & q]: q |= g; groups.remove(g)
            groups.append(q)
        return len(groups) > 1
    flagged = [f for f in s5 if screen(f)]
    print(f"\n## CFR-part screen against auditor, test5: flagged {len(flagged)}; auditor verdicts on them {dict(collections.Counter(V[f] for f in flagged))}")

{"dates": dates, "chains": chains, "score": score}[STAGE]()