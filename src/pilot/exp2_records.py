"""Records for round 2. Run from the repo root: python3 -B src/pilot/exp2_records.py
1. reports/exp2/prompt_manifest.txt: rebuilds every prompt from the current code and the saved inputs (no model is called) and checks its
   length against the one saved with each reply. Replies saved before this script did not keep the prompt text.
2. reports/exp2/raw/date_audit_items.csv (local): every rule where the model date auditor and the recorded or regex dates disagree."""
import os, sys, csv, json, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import codex_call

def manifest():
    rows = []
    def record(path, prompt, model, effort="medium"):
        if not os.path.exists(path): return False
        d = json.load(open(path))
        rows.append((path, d["model"], d["effort"], len(prompt), "same length" if len(prompt) == d["prompt_chars"] else f"DIFFERS (saved {d['prompt_chars']})",
                     hashlib.sha256(prompt.encode()).hexdigest()[:16]))
        return True
    codex_call.call = record
    jobs = [("exp2.py", "write", s) for s in ("dev", "newa", "newb")] + [("exp2.py", "parse", s, "luna") for s in ("dev", "newa", "newb", "old")]
    jobs += [("exp2.py", "parse", s, "sol") for s in ("newa", "newb", "old")] + [("exp2.py", "rerank", s) for s in ("newa", "newb")]
    jobs += [("exp2.py", "rerank61", s) for s in ("newa", "newb")] + [("exp2_audit.py", "dates"), ("exp2_audit.py", "chains")]
    import runpy, io, contextlib
    for script, *args in jobs:
        sys.argv = [script, *args]; os.environ.pop("CORPUS", None); os.environ.pop("CASES", None); sys.modules.pop("common", None)
        before = len(rows)
        with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(os.path.join(HERE, script), run_name="__main__")
        assert len(rows) > before, (script, args)
    v = subprocess.run([codex_call.CODEX, "--version"], capture_output=True, text=True).stdout.strip()
    with open("reports/exp2/prompt_manifest.txt", "w") as fh:
        fh.write(f"codex CLI: {v}; model names as requested (the CLI reports no model revision). Columns: reply file, model, effort, prompt chars, check, prompt sha256[:16]\n")
        for r in rows: fh.write(" | ".join(map(str, r)) + "\n")
    print("prompts", len(rows), "| differing", sum(r[4] != "same length" for r in rows))

manifest()

def items():
    os.environ["VALID_TO"] = "2"; sys.modules.pop("common", None)
    import common, ast
    C = json.load(open("data/pilot/corpus.json")); common.C = C; common.vto.cache_clear()
    A = json.load(open("reports/exp2/raw/audit_dates.json")); s5 = json.load(open("annotation/split_v5.json"))
    src = open(os.path.join(HERE, "exp2_audit.py")).read()
    ns = {}; exec(src[src.index("CATS = {"):src.index("def score():")], ns)
    cat = {i: k for k, v in ns["CATS"].items() for i in v.split()}
    why = {"A": "the recorded date is the end of the action", "B": "retroactive applicability or actual notice: either date is defensible",
           "C": "confirmation, delay or change notice for another rule", "D": "auditor misread, or the statement covers several actions"}
    end_err = set(ns["END_ERR"].split()); out = []
    for i in sorted(C):
        a = A.get(i)
        if C[i]["family"] not in s5 or not a or not a.get("start"): continue
        r = common.vto(i); r = r.isoformat() if r else ""
        start_diff, end_diff = a["start"] != C[i]["effective_on"], (a.get("end") or "") != r
        if not (start_diff or end_diff): continue
        note = [f"start {cat[i]}: {why[cat[i]]}"] if i in cat else []
        if end_diff: note.append("end: regex reader wrong (a comment, later-season, phase-in or change date)" if i in end_err else "end: differs, not counted as a regex error")
        out.append([i, C[i]["publication_date"], C[i]["effective_on"], a["start"] if start_diff else "", r, a.get("end") or "", "; ".join(note), " ".join((C[i].get("dates_text") or "").split())])
    with open("reports/exp2/raw/date_audit_items.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow("document published recorded_effective auditor_start regex_end auditor_end assistant_reading DATES_text".split()); w.writerows(out)
    print("date audit items", len(out))

items()
