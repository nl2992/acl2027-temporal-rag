"""E1: where v2 misses, and top-1 by difficulty. Existing data only. Run from the repo root: python3 -B src/pilot/exp2_errors.py [--dense]"""
import os, sys, csv, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "controls_test5.py")).read().split('print(f"scorer')[0])
src = open(os.path.join(HERE, "make_human_sheets.py")).read(); exec(src[src.index("ASK = {"):src.index("def write(")])
K, DL = FROZEN
HQ = {r["case_id"]: r["your_question"] for L in "AB" for r in csv.DictReader(open(f"annotation/codex_sim/writer_{L}.csv"))}

def why(c, q):
    """First stage at which the v2 pipeline loses the gold answer."""
    top1_ = run("v2", c, K, DL, q=q)[:1]; g = GOLD[id(c)]
    if (g == "NONE" and not top1_) or (top1_ and top1_[0] == g): return "correct"
    it = route2(q)
    if it != c["intent"]: return "intent wrong"
    rs = resolve(q, it)
    true = (TODAY, TODAY) if it == "current" else (D(c["t"]), D(c["h"]))
    used = {"current": (), "valid_at": (0,), "known_at": (1,), "valid_known": (0, 1)}[it]
    if not rs or any(rs[j] != true[j] for j in used): return "date wrong"
    if g == "NONE": return "should abstain"
    s, z = pool(q, K)
    if g not in s: return "gold not retrieved"
    if z[g] < max(z.values()) - DL: return "gold cut by gate"
    if not elig(g, rs[0], rs[1], it): return "gold ineligible under used dates"
    return "wrong family ranked first" if not top1_ or C[top1_[0]]["family"] != c["family"] else "wrong version of right family"

STAGES = ["correct", "intent wrong", "date wrong", "should abstain", "gold not retrieved", "gold cut by gate", "gold ineligible under used dates",
          "wrong family ranked first", "wrong version of right family"]
study = picked()
sets = {"template, all test5": [(c, query(c)) for c in test], "template, 120 study cases": [(c, query(c)) for _, c in study],
        "model-written, 120 study cases": [(c, HQ[i]) for i, c in study]}
for _, c in study: GOLD[id(c)] = gold(c)
print(f"scorer: {'bge-small-en-v1.5' if DENSE else 'BM25'}")
print("\n## where v2 loses the answer (share of cases)")
res = {k: collections.Counter(why(c, q) for c, q in v) for k, v in sets.items()}
print(f"{'stage':36}" + "".join(f"{k[:30]:>32}" for k in sets))
for s in STAGES: print(f"{s:36}" + "".join(f"{res[k][s] / len(sets[k]):>32.3f}" for k in sets))

print("\n## difficulty: template test5, v2 top-1 (n)")
hit = {id(c): outcome(run("v2", c, K, DL), c)[0] for c in test}
def table(label, key, order):
    g = collections.defaultdict(list)
    for c in test: g[key(c)].append(hit[id(c)])
    print(f"  {label}: " + " | ".join(f"{k} {st.mean(g[k]):.3f} ({len(g[k])})" for k in order if g[k]))
def lag(c):
    if GOLD[id(c)] == "NONE": return "no answer"
    d = (eff(GOLD[id(c)]) - pub(GOLD[id(c)])).days
    return "retroactive" if d < 0 else "0-13 days" if d < 14 else "14-59 days" if d < 60 else "60+ days"
table("gold rule's publication-to-effective lag", lag, ["retroactive", "0-13 days", "14-59 days", "60+ days", "no answer"])
size = collections.Counter(d["family"] for d in C.values())
table("rules in the cluster", lambda c: "4-5" if size[c["family"]] <= 5 else "6-10" if size[c["family"]] <= 10 else "11+", ["4-5", "6-10", "11+"])
