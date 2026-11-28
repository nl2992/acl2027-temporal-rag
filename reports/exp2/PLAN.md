# Improvement round 2: plan, written before any new output is read (2026-11-28)

All "readers", "writers", "auditors" and "parsers" below are language models through `codex exec`. Nothing here is human data.

## Proposed improvements

| # | Addresses | Experiment |
|---|---|---|
| E1 | missing analysis (HKUSTDial guide: error taxonomy, difficulty) | where v2 misses on template and rewritten questions; top-1 by publication-to-effective lag and by cluster size |
| E2 | some "effective" dates are expiry dates | a model reads each DATES statement (not shown the recorded date) and extracts start and end; compare, then rescore |
| E3 | clusters may not be replacement chains | a model labels each cluster: chain / mixed subjects / separate events; rescore by label |
| E4 | router and parser break on rewording and t != h | model query parser (intent, t, h) feeding the unchanged v2; plus a repaired regex parser as the cheap baseline |
| E5 | no untouched families left in the paper | test6: the 27 families never sampled into any batch |

## Data
- test6: the 27 families of `families_v3_full.json` not used by test3/4/5 (leftovers of seeded sampling). Same rules as before: drop a rule whose recorded effective date does not appear in its DATES text; drop families with fewer than 4 rules; cases built with the `build_pilot.py` logic. Retrieval corpus = old corpus + test6. Mostly fisheries and drawbridges.
- DEV: question writing and parser development use dev/dev2 families only.
- NEW-A: test5 families, cases not among the 120 study cases. NEW-B: test6. Each: 30 cases per intent with one date (or none), plus 60 two-date cases (30 with h < t, 30 with h > t). DEV has the same shape.

## Roles and models
- Writers: gpt-6.1-sol, gpt-6.1-terra (same instructions as the first stand-in study).
- Parsers (see only the question and today's date): gpt-6-luna (primary), gpt-6.2-sol (secondary).
- Re-ranker baseline: gpt-6-luna, BM25 top 20, same prompt as before.
- Auditors: gpt-6-luna.

## Systems and settings (frozen)
v2 with K=50 (BM25) / 100 (dense), delta=1.5. B2 gated (100, 1.5), B3 gated (50, 1.5), router over them as chosen earlier on dev.
Compared: v2+regex (original), v2+repaired regex, v2+model parser (luna, sol), router over B2/B3 + model parser (luna), LLM re-ranker, v2 with true intent and dates.
The parser prompt and the regex repair may be changed only after looking at DEV. Each is then frozen and run once on NEW-A, NEW-B and the 120 old cases.

## Primary comparison
Top-1 on NEW-B (all 180 questions), v2+model parser (luna) minus v2+regex, family-cluster bootstrap.
Secondary: minus router over B2/B3 with the same model parse (does the two-clock filter still matter once the question is understood?).
Reported on all sets whatever the sign.

## Audits
Audit results never replace the frozen test5 labels or headline numbers; they are reported beside them. Raw audit and re-ranker outputs reveal case answers: kept local (`reports/exp2/raw/`, gitignored).

## Log (before any NEW-A / NEW-B / old-set output is read)
- 2026-11-28 11:2x: test6 built: 27 families, 233 rules, 390 cases; no rule dropped.
- Codex usage limit hit at about 11:35 after DEV and part of NEW-A question writing; resumed after the 13:17 reset by `src/pilot/exp2_run.sh`.
- Parser batch size 20 -> 40 and re-ranker batch kept at 8, to spare quota (changed before any parser output).
- E4 regex repair frozen: `src/pilot/parser_v3.py`, written from DEV questions only; 0.978 intent-and-dates on DEV (development fit, not a result).
9cf11efe04d51265ed83a3976cb65e051427d9e3010d5b20ee6c498fffe6bbf8  src/pilot/parser_v3.py
- 2026-11-28 13:2x: DEV parse by gpt-6-luna: intent and dates 1.000 (180 questions; regex 0.461, repaired regex 0.978). PARSE prompt left unchanged and frozen before any NEW/old parse. sha256 of the PARSE block in `src/pilot/exp2.py`: c51265d528ae0631e1a8623715caae098e166867f385ae0938d0614835c401ad
- The PARSE sentence about words that "merely describe the subject of the rule" comes from a failure seen on the 120 old cases, so old-set parser results are not independent of the prompt. NEW-A and NEW-B are.
- Writing-rule breaks left after one retry: DEV 6, NEW-A 31, NEW-B 35, all of one kind (more than three consecutive title words copied). Kept in all primary numbers; a sensitivity row without them is reported beside (added after the sets were written, before any parse).
- 2026-11-28 13:25-13:35: parses, audits and re-ranker ran. `parse_old_luna_02` returned invalid JSON once and was drawn again before its content was used (same prompt; the runner's normal retry).
- Added after seeing results (post hoc, labelled as such): bootstraps for one-date and two-date questions separately; loss stages for v2 + model parser; categories of the audited date disagreements, read by the project assistant (not a human), with partial rescoring; overlap of the CFR screen with the cluster auditor.
- Amendment: NEW-B has 177 questions, not 180: only 27 families, so only 27 current cases (the other intents have 30 one-date and the two two-date groups 30 each).
- After review round 1 (post hoc): scores by the cluster auditor's verdict; prompt manifest (185 prompts rebuilt, all of the saved length; `src/pilot/exp2_records.py`); item-level date table kept local in raw/. New replies now save their prompt.
- After review round 2, before running: the strongest re-ranker available without downloads, gpt-6.1-sol (the model of the earlier Table 3), same prompt, effort medium, BM25 top 20, run once on NEW-A and NEW-B. Compared with v2 + model parser (luna) by family-cluster bootstrap, and split by question writer because gpt-6.1-sol wrote half of the questions. Reported whatever the sign.
