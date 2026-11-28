"""Round-2 experiments: fresh model-written questions, model query parser, re-ranker. See reports/exp2/PLAN.md. All text from models; no human data.
Run from the repo root, SET in dev | newa | newb | old:
    python3 -B src/pilot/exp2.py write SET            # model-written questions (not for 'old')
    python3 -B src/pilot/exp2.py parse SET [MODEL]    # model query parser: sees the question and today's date only
    python3 -B src/pilot/exp2.py rerank SET           # model re-ranker over BM25 top 20
    python3 -B src/pilot/exp2.py score SET [--dense]  # (--dense needs .venv/bin/python)"""
import os, sys, csv, json, random, re, collections, datetime as dt, statistics as st
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
STAGE, SET = ARGS[0], ARGS[1]
if SET == "newb":
    os.environ["CORPUS"] = "data/pilot/corpus_test6.json"; os.environ["CASES"] = "data/pilot/cases_test6.json"
exec(open(os.path.join(HERE, "controls_test5.py")).read().split('print(f"scorer')[0])
sys.path.insert(0, HERE); import codex_call

def lift(path, start, end):   # run one block of another script without running the script
    src = open(os.path.join(HERE, path)).read(); exec(src[src.index(start):src.index(end)], globals())
lift("make_human_sheets.py", "ASK = {", "def write(")
lift("codex_sim.py", "ids_of = lambda", 'WRITE = """')
lift("codex_sim.py", 'WRITE = """', 'LABEL = """')
lift("llm_rerank.py", 'SYSTEM = """', "def sample(")

OUT, RAW, QDIR = "reports/exp2", "reports/exp2/raw", "annotation/codex_sim2"
WRITERS = ("gpt-6.1-sol", "gpt-6.1-terra")
PARSERS = {"luna": "gpt-6-luna", "sol": "gpt-6.2-sol"}
RERANKER = "gpt-6-luna"
os.makedirs(RAW, exist_ok=True); os.makedirs(QDIR, exist_ok=True)

def draw():
    """The cases for this set: up to 30 per intent with one date or none, plus 60 two-date cases (30 each side). Fixed seed."""
    study = picked() if SET != "newb" else []
    if SET == "old": return study
    want = {"dev": ("dev", "dev2"), "newa": ("test5",), "newb": ("test6",)}[SET]
    sp = dict(split)
    if SET == "newb": sp = json.load(open("annotation/split_v6.json"))
    used_ids = {(c["family"], c["intent"], c["t"], c["h"]) for _, c in study}
    base = [c for c in cases if sp.get(c["family"]) in want and gold(c) and (c["family"], c["intent"], c["t"], c["h"]) not in used_ids]
    rng = random.Random({"dev": 101, "newa": 102, "newb": 103}[SET]); out = []
    def take(pool, n):
        pool = list(pool); rng.shuffle(pool); per = collections.Counter(); got = []
        for c in pool:
            if len(got) < n and per[c["family"]] < 2: per[c["family"]] += 1; got.append(c)
        return got
    for it in INTENTS: out += [dict(c, group="one-date") for c in take([c for c in base if c["intent"] == it], 30)]
    vk = [c for c in base if c["intent"] == "valid_known"]; rng.shuffle(vk)
    for group, sign, lo, hi, part in (("h<t", -1, 30, 540, vk[::2]), ("h>t", 1, 30, 720, vk[1::2])):
        moved = []
        for c in part:
            h = min(D(c["t"]) + dt.timedelta(days=sign * rng.randint(lo, hi)), TODAY)
            if h != D(c["t"]) and (h > D(c["t"])) == (sign > 0): moved.append(dict(c, h=h.isoformat(), group=group))
        out += take(moved, 30)
    rng.shuffle(out)
    return [(f"{ {'dev': 'D', 'newa': 'A', 'newb': 'B'}[SET]}{k:03d}", c) for k, c in enumerate(out, 1)]

def calls(tag, model, items, size, build):
    jobs = [(f"{RAW}/{tag}_{b // size:02d}.json", build(items[b:b + size])) for b in range(0, len(items), size)]
    print(tag, len(jobs), "calls to", model, flush=True)
    with ThreadPoolExecutor(4) as ex: ok = list(ex.map(lambda j: codex_call.call(j[0], j[1], model), jobs))
    assert all(ok), f"{tag}: {ok.count(False)} calls failed; run the same command again to retry them"
    ans = {}
    for p, _ in jobs: ans.update(json.load(open(p))["answers"])
    return ans

def write():
    items = draw(); out = {}
    def block(item):
        cid, c = item; ids = sorted(i for i in C if C[i]["family"] == c["family"]); random.Random(cid).shuffle(ids)
        ask = ASK[c["intent"]].format(t=c["t"], h=c["h"])
        return f"### {cid}\nthe question must ask: {ask}\nrules:\n" + "\n".join(map(doc_line, ids[:3]))
    build = lambda xs: WRITE + "\n\n" + "\n\n".join(map(block, xs))
    for w, part in enumerate((items[0::2], items[1::2])):
        ans = calls(f"q_{SET}_{w}", WRITERS[w], part, 10, build)
        bad = [(cid, c) for cid, c in part if not ans.get(cid) or problems(str(ans[cid]), c, [i for i in C if C[i]["family"] == c["family"]])]
        if bad:   # rows that break a writing rule are sent back once
            ans.update(calls(f"q_{SET}_{w}retry", WRITERS[w], bad, 10, lambda xs: build(xs) + "\n\nEarlier attempts at these broke a writing rule (copied title words, a document number, a banned term, or a missing date). Follow every rule."))
        for cid, c in part: out[cid] = (str(ans[cid]).strip(), WRITERS[w])
    left = 0
    with open(f"{QDIR}/q_{SET}.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["case_id", "question", "writer", "rule_broken"])
        for cid, c in items:
            q, m = out[cid]; pr = problems(q, c, [i for i in C if C[i]["family"] == c["family"]]); left += bool(pr)
            w.writerow([cid, q, m, "; ".join(pr)])
    print(len(items), "questions;", left, "still break a rule (kept)", dict(collections.Counter(c["group"] for _, c in items)))

def questions():
    if SET == "old":
        return {r["case_id"]: r["your_question"] for L in "AB" for r in csv.DictReader(open(f"annotation/codex_sim/writer_{L}.csv"))}
    return {r["case_id"]: r["question"] for r in csv.DictReader(open(f"{QDIR}/q_{SET}.csv"))}

PARSE = """Today is 23 November 2026. Each question below asks which version of a recurring official rule is meant. Two clocks matter:
when a rule was in force (it had taken effect and had not ended), and when it was published (could be read by the public).
For each question give:
- "intent": "current" if it asks what is in force today; "valid_at" if it asks what was in force on a date, using anything published since;
  "known_at" if it asks what had been published by a date, whether or not it was in force yet;
  "valid_known" if it asks what was in force on a date but using only what had been published by a date (the two dates may be equal or different).
- "target": the date the in-force question is about, as YYYY-MM-DD, or null.
- "horizon": the latest publication date allowed, as YYYY-MM-DD, or null.
Words that merely describe the subject of the rule (for example "requirements" or "operative parts") do not decide the intent.
Do not answer the question itself. Reply with one JSON object only, mapping each question id to {"intent": ..., "target": ..., "horizon": ...}."""

def parse():
    q = questions(); tag = ARGS[2] if len(ARGS) > 2 else "luna"
    items = sorted(q)
    ans = calls(f"parse_{SET}_{tag}", PARSERS[tag], items, 40, lambda ids: PARSE + "\n\n" + "\n".join(f"{i}: {q[i]}" for i in ids))
    json.dump({i: ans.get(i) for i in items}, open(f"{OUT}/parse_{SET}_{tag}.json", "w"), indent=1)

def as_inputs(p):
    """(intent, t, h) as dates from one model parse; (None, None, None) if unusable."""
    def d(x):
        try: return D(str(x)[:10])
        except ValueError: return None
    if not isinstance(p, dict) or p.get("intent") not in INTENTS: return None, None, None
    it, t, h = p["intent"], d(p.get("target")), d(p.get("horizon"))
    if it == "current": return it, TODAY, TODAY
    if it == "valid_at": t, h = t or h, TODAY
    elif it == "known_at": t = h = h or t
    else: t, h = t or h, h or t
    return (it, t, h) if t and h else (it, None, None)

def rerank_ids(q):
    ids = list(pool(q, 20)[0]); random.Random(q + "top20").shuffle(ids); return ids

def rerank(tag=None, model=None):
    q = questions(); items = sorted(q)
    def block(i):
        lines = [f"### case {i}", f"question: {q[i]}", "candidates:"]
        for d_ in rerank_ids(q[i]):
            d = C[d_]
            lines.append(f"- id {d_} | {d['title'][:160]} | published {d['publication_date']} | effective {d['effective_on']} | DATES: {' '.join((d.get('dates_text') or '').split())[:200]}")
        return "\n".join(lines)
    calls(tag or f"rerank_{SET}", model or RERANKER, items, 8, lambda ids: SYSTEM + "\n\n" + "\n\n".join(map(block, ids)))

CFG = {"B2": (100, 1.5), "B3": (50, 1.5)}                      # dev-chosen earlier (router_switch.py)
SW = {"current": "B3", "valid_at": "B3", "known_at": "B2", "valid_known": "B3"}

def rerank61():   # added after review round 2: the stronger re-ranker model of Table 3, same prompt
    rerank(f"rr61_{SET}", "gpt-6.1-sol")

def score():
    items = draw(); q = questions(); K, DL = FROZEN
    CASE = dict(items); ids = [i for i, _ in items]
    for i in ids: GOLD[id(CASE[i])] = gold(CASE[i])
    group = {i: CASE[i].get("group", "one-date") for i in ids}
    parses = {}
    def regex(i):
        it = route2(q[i]); rs = resolve(q[i], it); return (it, *rs) if rs else (it, None, None)
    parses["regex"] = {i: regex(i) for i in ids}
    if os.path.exists(os.path.join(HERE, "parser_v3.py")):
        from parser_v3 import parse_v3
        parses["regex repaired"] = {i: parse_v3(q[i]) for i in ids}
    for tag in PARSERS:
        p = f"{OUT}/parse_{SET}_{tag}.json"
        if os.path.exists(p):
            raw = json.load(open(p)); parses[f"model {tag}"] = {i: as_inputs(raw.get(i)) for i in ids}
    parses["true"] = {i: (CASE[i]["intent"], *((TODAY, TODAY) if CASE[i]["intent"] == "current" else (D(CASE[i]["t"]), D(CASE[i]["h"])))) for i in ids}
    first = lambda r: r[0] if r else "NONE"
    def v2(i, name):
        it, t, h = parses[name][i]
        if t is None: return "NONE"
        return first(run("v2", {**CASE[i], "t": t.isoformat(), "h": h.isoformat()}, K, DL, mode="meta", q=q[i], fixed=it))
    def switch(i, name):
        it, t, h = parses[name][i]
        if it is None or t is None: return "NONE"
        n = SW[it]
        return first(run(n, {**CASE[i], "t": t.isoformat(), "h": h.isoformat()}, *CFG[n], mode="meta", q=q[i]))
    SYS = {"B3 gated (regex dates)": lambda i: first(run("B3", CASE[i], *CFG["B3"], q=q[i])),
           "router over B2/B3 (regex)": lambda i: first(run(SW[route2(q[i])], CASE[i], *CFG[SW[route2(q[i])]], q=q[i]))}
    for name in parses:
        if name != "true": SYS[f"v2 + {name}"] = lambda i, n=name: v2(i, n)
    for name in parses:
        if name.startswith("model"): SYS[f"router over B2/B3 + {name}"] = lambda i, n=name: switch(i, n)
    SYS["v2, true intent and dates"] = lambda i: v2(i, "true")
    rr = {}
    for f in sorted(os.listdir(RAW)):
        if f.startswith(f"rerank_{SET}_") and f.endswith(".json"): rr.update(json.load(open(f"{RAW}/{f}"))["answers"])
    if rr and not DENSE: SYS["model re-ranker, top 20"] = lambda i: str(rr.get(i, "?"))
    big = {}
    for f in sorted(os.listdir(RAW)):
        if f.startswith(f"rr61_{SET}_") and f.endswith(".json"): big.update(json.load(open(f"{RAW}/{f}"))["answers"])
    if big and not DENSE: SYS["model re-ranker gpt-6.1-sol"] = lambda i: str(big.get(i, "?"))
    scorer = "bge-small-en-v1.5" if DENSE else "BM25"
    print(f"set {SET} | scorer {scorer} | {len(ids)} questions, {len({CASE[i]['family'] for i in ids})} families | model-written, not human data")
    print("gold NONE:", sum(GOLD[id(CASE[i])] == "NONE" for i in ids), "| groups:", dict(collections.Counter(group.values())))
    print("\n## parsing: intent right / intent and both dates right (two-date h<t, h>t)")
    for name, p in parses.items():
        if name == "true": continue
        ok_i = {i: p[i][0] == parses["true"][i][0] for i in ids}; ok_all = {i: p[i] == parses["true"][i] for i in ids}
        line = f"{name:18} intent {st.mean(ok_i.values()):.3f}  all {st.mean(ok_all.values()):.3f}"
        for g in ("one-date", "h<t", "h>t"):
            xs = [i for i in ids if group[i] == g]
            if xs: line += f" | {g}: {st.mean(ok_all[i] for i in xs):.3f}"
        print(line)
    hit = {}; cols = INTENTS
    print(f"\n## top-1 vs metadata key\n{'system':34} {'all':>6} {'inadm':>6}  one-date  h<t   h>t  | one-date by intent")
    for name, fn in SYS.items():
        top = {i: fn(i) for i in ids}
        hit[name] = {i: int(top[i] == GOLD[id(CASE[i])]) for i in ids}
        inadm = st.mean(int(top[i] != "NONE" and top[i] in C and not admissible(top[i], CASE[i])) for i in ids)
        g = lambda x: (lambda v: f"{st.mean(v):.3f}" if v else "  -  ")([hit[name][i] for i in ids if group[i] == x])
        by = " ".join((lambda v: f"{it} {st.mean(v):.2f}" if v else f"{it} -")([hit[name][i] for i in ids if group[i] == "one-date" and CASE[i]["intent"] == it]) for it in cols)
        print(f"{name:34} {st.mean(hit[name].values()):6.3f} {inadm:6.3f}  {g('one-date')}  {g('h<t')} {g('h>t')} | {by}")
    def boot(a, b, B=4000):
        byf = collections.defaultdict(list)
        for i in ids: byf[CASE[i]["family"]].append(hit[a][i] - hit[b][i])
        F = list(byf); rng = random.Random(5)
        ms = sorted(st.mean([d for f in rng.choices(F, k=len(F)) for d in byf[f]]) for _ in range(B))
        return st.mean(d for f in F for d in byf[f]), ms[int(.025 * B)], ms[int(.975 * B)]
    print("\n## family-cluster bootstrap, top-1 difference")
    if "v2 + model luna" in hit:
        for other in [n for n in hit if n != "v2 + model luna"]:
            print(f"  v2 + model luna minus {other:34} %+.3f [%+.3f, %+.3f]" % boot("v2 + model luna", other))
    if "v2 + model luna" in hit:
        one = [i for i in ids if group[i] == "one-date"]
        keep_all = ids[:]; ids[:] = one
        print(f"  one-date only ({len(one)}): minus router over B2/B3 + model luna %+.3f [%+.3f, %+.3f]" % boot("v2 + model luna", "router over B2/B3 + model luna"))
        if len(one) < len(keep_all):
            ids[:] = [i for i in keep_all if group[i] != "one-date"]
            print(f"  two-date only ({len(ids)}): minus router over B2/B3 + model luna %+.3f [%+.3f, %+.3f]" % boot("v2 + model luna", "router over B2/B3 + model luna"))
        ids[:] = keep_all
        stage = collections.Counter()   # first stage at which v2 + model luna loses the answer
        for i in ids:
            g = GOLD[id(CASE[i])]; top = v2(i, "model luna")
            if top == g: stage["correct"] += 1; continue
            it, t, h = parses["model luna"][i]
            if (it, t, h) != parses["true"][i]: stage["parse wrong"] += 1; continue
            if g == "NONE": stage["should abstain"] += 1; continue
            s_, z = pool(q[i], K)
            if g not in s_: stage["gold not retrieved"] += 1
            elif z[g] < max(z.values()) - DL: stage["gold cut by gate"] += 1
            elif C[top]["family"] != CASE[i]["family"] if top in C else True: stage["wrong family or abstained"] += 1
            else: stage["wrong version of right family"] += 1
        print("\n## v2 + model luna, where it loses: " + " | ".join(f"{k} {v / len(ids):.3f}" for k, v in stage.most_common()))
    if "model re-ranker gpt-6.1-sol" in hit:   # gpt-6.1-sol also wrote half the questions
        W = {r["case_id"]: r["writer"] for r in csv.DictReader(open(f"{QDIR}/q_{SET}.csv"))}
        print("\n## by question writer")
        for w in sorted(set(W.values())):
            v = [i for i in ids if W[i] == w]
            print(f"  written by {w:14} ({len(v)}): " + " | ".join(f"{n} {st.mean(hit[n][i] for i in v):.3f}" for n in ("v2 + model luna", "model re-ranker, top 20", "model re-ranker gpt-6.1-sol")))
    if os.path.exists(f"{OUT}/audit_chains.json") and "v2 + model luna" in hit:   # post hoc: by the cluster auditor's verdict
        V = {f: (v or {}).get("verdict", "?") for f, v in json.load(open(f"{OUT}/audit_chains.json")).items()}
        print("\n## by cluster verdict (model auditor)")
        whole = ids[:]
        for k in ("chain", "events", "mixed"):
            ids[:] = [i for i in whole if V.get(CASE[i]["family"]) == k]
            if not ids: continue
            print(f"  {k:6} ({len(ids)} questions, {len({CASE[i]['family'] for i in ids})} families): " + " | ".join(
                f"{n} {st.mean(hit[n][i] for i in ids):.3f}" for n in ("v2 + regex", "v2 + model luna", "router over B2/B3 + model luna")))
            if k == "chain":
                for other in ("v2 + regex", "router over B2/B3 + model luna"):
                    print(f"         chain only: v2 + model luna minus {other} %+.3f [%+.3f, %+.3f]" % boot("v2 + model luna", other))
        ids[:] = whole
    if SET != "old":   # sensitivity: drop questions that still break a writing rule
        keep = {r["case_id"] for r in csv.DictReader(open(f"{QDIR}/q_{SET}.csv")) if not r["rule_broken"]}
        print(f"\n## sensitivity: only the {len(keep)} questions that break no writing rule")
        for name in hit: print(f"  {name:34} {st.mean(hit[name][i] for i in ids if i in keep):.3f}")
        if "v2 + model luna" in hit:
            ids[:] = [i for i in ids if i in keep]
            print("  v2 + model luna minus v2 + regex %+.3f [%+.3f, %+.3f]" % boot("v2 + model luna", "v2 + regex"))

{"write": write, "parse": parse, "rerank": rerank, "rerank61": rerank61, "score": score}[STAGE]()
