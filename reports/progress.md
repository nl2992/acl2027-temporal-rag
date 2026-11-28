# Progress

Current verified state (2026-11-07): TEMPO BM25 has 13/13 domains matching author-rounded ordinary nDCG@10, macro 0.107878. BGE has 11/13 domains complete, all matching rounded targets; HSM failed twice with confirmed kernel out-of-memory kills, including a retry with extra swap. History remains pending. The historical integrity audit remains WARN for earlier provenance gaps. INSTRUCTOR-L has 7/13 domains complete: six match author-rounded ordinary nDCG@10; Monero nDCG@10 0.16599 does not match published 16.9% rounded. Qwen access is deferred. Full dense coverage, temporal judge metrics, FRESCO/Re3/Q-TIE and the stronger-baseline gate remain incomplete. Combinatorial search stays locked. See tempo_retriever_coverage.md and the dated entries below.

Updated: 2026-11-05. Research status: P0 REPRO_PARTIAL; TEMPO reproduction in progress. Combinatorial search locked until the full baseline registry is resolved.

| Phase | Status | Completion evidence / next gate |
|---|---|---|
| Preserve protocol and factorial | Complete | Byte-identical copies and SHA256 manifest |
| Factorial preregistration structure | Validated | 144 unique configurations, five factor dimensions |
| Repository and skills | Complete | Private GitHub repository published; ARIS, 12 HKUSTDial skills, Graphify installed; dependency check passed |
| R0 source, paper, license audit | Partial | Upstream frozen; dataset counts/IDs and metric discrepancy checked; licenses and remaining papers unresolved |
| R1 native environment | Native pins conflict; repaired setup verified | Linux/Python 3.11.5/PyTorch 2.3.1 CUDA calculation and pip check pass; disclosed Notebook repair |
| R2 numeric reproduction | Eight full backbone/domain runs complete | All eight base nDCG cells match tolerance; automatic matches both Law cells and misses six other cells. See baseline_parity.md |
| C fixed candidates | Not run | Candidate recall, ceiling, immutable cache |
| F factorial development | Not run | Frozen group splits and dev-only selection |
| Final lockbox/external evaluation | Locked / not created | Freeze winner before one-time evaluation |

Dataset path/university filename and metric imports repaired in a separate Git worktree. True labels are inaccessible to the unprivileged prediction worker through a private mount namespace; evaluation and best-alpha diagnostics occur afterwards. The first inherited-working-directory isolation defect was corrected and independently retested. BGE-M3 real smoke passed on 2 queries/20 documents using the pinned local snapshot; those scores are not paper reproduction results. Full-domain results and parity are saved in baseline_parity.md. Continue all listed baseline reproductions before any factorial search.

TEMPO: independent environment ready after compiler/Java prerequisites, missing InstructorEmbedding addition, and a separate optional-vLLM import repair. Source-function identity and evaluator fixtures reviewed. Eight full BM25 domains completed with rounded published parity; five domains and temporal judge metrics remain pending. User elected continued local work with documented hardware limits; no rental started.

## 2026-11-05 verified continuation

All eight P0 backbone/domain runs finished (24,000 query/backbone predictions). All eight base nDCG cells satisfy the prescribed tolerance; automatic TimelyRAG satisfies two Law cells and misses six others. Status is REPRO_PARTIAL, with no scoring changes made to fit published numbers. Full saved-artifact deterministic audit evidence is in P0_EXPERIMENT_AUDIT.md and review_tools/p0_evidence.json. The review agent later hit an account usage limit; its written artifact and completed deterministic evidence are retained, but no additional review completion is inferred.

TEMPO BM25 completed eight of thirteen domains: Iota, Quant, Law, Workplace, Economics, Cardano, Monero and Travel. All eight round to published NDCG@10 values (tempo_parity.md). Bitcoin's first attempt exited 137 after a kernel OOM event; remaining domains are incomplete. Local Linux has 7.6 GiB RAM and initially 2 GiB swap, on a host with about 16 GiB physical RAM. With all workers confirmed stopped, added a temporary 8 GiB swap file without increasing physical-RAM allocation. Bitcoin retry tempo-bitcoin-bm25-20261105T073857Z now runs alone, full original corpus/settings. This is a resource repair, not a method change or successful reproduction yet.

TEMPO BGE smoke tempo-iota-bge-smoke-001 completed unchanged native FP32/batch128 inference on two queries and all 10,372 Iota documents. Offline evaluation completed; NDCG@10 0.37875 is a smoke value, not full-domain reproduction. Measured Torch peak allocation 7,796,289,536 bytes. Source/settings pre-review exists; independent post-execution review remains incomplete after reviewer usage limit. Dense full runs remain pending. The running Linux worker version is preserved in worker provenance; the Windows forward revision includes a document-only cache-key correction not yet deployed.

All listed SOTA methods remain in scope, with hardware/source/data limits documented separately. No paid resources, factorial runs, lockbox access or SOTA claim. CPU/GPU memory-heavy jobs must be serialized.

2026-11-05 update: Bitcoin retry completed, 100 queries/153,291 documents, ordinary NDCG@10=0.06157 (published6.2% after rounding). TEMPO BM25 now9/13 domains complete. Genealogy has started; Politics/HSM/History remain queued. Resumed independent BGE smoke review passed saved ranking/cache and all31 metric checks; see tempo_dense_smoke_review.md. Full Iota BGE is cleared on the repaired track after the CPU queue; no cross-domain feasibility assumed.

2026-11-05 update: Genealogy completed115queries/156,228docs, NDCG@10=.13273 (published13.3% rounded), retrieval284.767322seconds. TEMPOBM25 now10/13 domains completed with matching rounded author targets. Politics run tempo-politics-bm25-20261105T074747Z started; HSM/History queued. Host diskfree47,760,523,264bytes atboundary. No whole-benchmark macro claim before remaining domains finish.

2026-11-05 update: Politics complete150queries/183,394docs, NDCG@10=.32694, matching published32.7% rounded. TEMPOBM25 now11/13 completed. HSM run tempo-hsm-bm25-20261105T075235Z active, History last; hostdiskfree46,755,729,408bytes atboundary. FullIotaBGE waits behind the CPUqueue plus fullscope/hash/idle gates.

Current update (2026-11-05): QuantBGE completed34queries/28,785docs, ordinary nDCG@10 .11737 (11.7%rounded), soBGE2/13domains. Historical16-runaudit completedWARN withverifiednumericparityandexplicitprovenancegaps; seereportandtrace. Futureevaluatorloggingwrapperdeployedandimport-onlychecked, no metricimplementationchanged. Law's onepreflightfailureispreservedandreviewedforno-computationrecovery. RemainingBGEqueue can nowresume under source/resource guards. AllotherSOTAscope andfactoriallockunchanged.

2026-11-05 — User answered gated-Qwen access question: continue othermethods; userwillarrangeaccesslater. Qwenremainsincomplete/pendingauthorizedaccess, notremovedfromfullSOTAobjective. No repeatedauthprompt, tokenrequest, gateacceptance or gatedweightdownload scheduled. Otherlocalbaselinescontinue; factoriallockunchanged.

2026-11-06 — TEMPO BGE full-domain coverage advanced to 8/13, all eight matching the author's rounded nDCG@10 targets. Workplace, Economics, Cardano, Monero and Travel completed; Bitcoin tempo-bitcoin-bge-20261106T011741Z is active in queue handle70715. The INSTRUCTOR-L isolated worker draft passed CPU-only source and cold/warm-cache fixtures, including rejection of a wrong-dtype cache write. It has not been deployed, loaded a real model, or completed a native smoke; separate launcher and evaluator identity integration remain pending. Full SOTA objective and factorial lock remain unchanged.

2026-11-06 — Bitcoin BGE is still running in the existing sequential queue. A separate INSTRUCTOR-L namespace launcher draft has been prepared; deployment and real smoke remain pending.

2026-11-06 — INSTRUCTOR-L draft launcher syntax and synthetic CPU fixture passed. Real model loading and native smoke remain pending while Bitcoin BGE continues.

2026-11-06 — Corrected the stale opening progress snapshot against tempo_retriever_coverage.md: eight of 13 BGE domains are complete and match author-rounded targets. Bitcoin remains in progress; no new result is claimed.

2026-11-06 — Prepared a disabled INSTRUCTOR-L runner draft that separately records and checks the inference worker and trusted evaluator entry-point hashes. It is not reviewed or deployed; end-to-end integration, isolation, fixtures and real model smoke remain pending.

2026-11-06 — A synthetic fixture executed the draft's actual export assertions and rejected six identity or digest mismatches. This is a narrow local check, not a review or end-to-end run; deployment remains blocked on the remaining checks.

2026-11-06 — Fresh reviewer identified missing source/stager pins and cross-run resource exclusion, incomplete scope checks and warm-cache validation gaps in the disabled INSTRUCTOR runner. Interim findings are recorded in instructor_runner_review_checkpoint.md; no deployment approval or completed independent review is claimed.

2026-11-06 — The fresh reviewer completed its read-only assessment and confirmed the four findings; review is same-family provisional with backend identity not independently attested. The draft remains disabled pending repairs and re-review.

2026-11-06 — Partially repaired the disabled INSTRUCTOR runner: added stager and retriever hash checks and run-scope checks against the corresponding completed BM25 reference. Synthetic export tests reject eleven identity, scope and digest mismatches. Concurrency, cache integrity, deployed namespace, real-model checks and re-review remain pending.

2026-11-06 — The INSTRUCTOR worker draft now exclusively creates a run-specific cold cache rather than reusing previous embeddings; a synthetic filesystem fixture rejects reuse. Artifact validation, concurrency, namespace tests, real-model smoke and re-review remain pending. No INSTRUCTOR execution has occurred.

2026-11-06 — The disabled INSTRUCTOR draft also validates cold-cache vector shape, FP32 dtype, finite values and document mapping, and records file hashes. Synthetic valid and malformed cache fixtures passed; real-model compatibility, concurrency, namespace tests and re-review remain pending.

2026-11-06 — Prototyped a cooperative Windows process lock for future launchers; subprocess tests cover exclusion and release, including abnormal exit. It is not integrated into either launcher and does not protect the running BGE queue. Resource admission and re-review remain pending.

2026-11-06 — Added resource admission checks to the disabled INSTRUCTOR runner and observed that it refuses to start during the live BGE job. This is a snapshot check, not an atomic lock; cooperative launcher integration, idle-path testing and re-review remain pending.

2026-11-06 — Verified the current Linux evaluation directory is owner-only and inaccessible to the inference user, and added the same read-only check to the disabled runner. This does not substitute for an actual namespace isolation test; lock integration and re-review remain pending.

2026-11-06 — Exercised the INSTRUCTOR draft launcher's mount setup in a separate Linux namespace with a harmless probe instead of its worker. The probe confirmed the inference UID, working directory, selected masked paths and denial of private evaluation access. The launcher has not been deployed or used for a model run; shared lock integration and re-review remain pending.

2026-11-06 — Extended the namespace probe to verify read permission for all 12 pinned INSTRUCTOR checkpoint files as the inference user. This is an access check, not a model load or a fresh hash verification.

2026-11-06 — Connected the disabled INSTRUCTOR runner draft to the cooperative Windows owner lock for its run lifetime; it also retains the existing process/resource admission check. The active BGE queue does not use that lock. Integrated runner behavior, a future BGE owner, and independent re-review remain pending.

2026-11-06 — A synthetic test of the draft runner's actual failure block confirmed lock release after admission failure and after a failure while saving status. Success-path integration, future BGE cooperation and re-review remain pending.

2026-11-06 — Fresh same-family provisional re-review found prior source/scope/cache issues addressed, but the live BGE queue is not a lock participant and checkpoint inventory identity was mutable. Added a canonical inventory digest guard in a new disabled worker draft; synthetic altered-path and empty-inventory cases are rejected. The changed worker needs re-review; no deployment or INSTRUCTOR experiment occurred.

2026-11-06 — Focused fresh same-family provisional review confirmed the checkpoint inventory guard under normal Python execution, including 10 negative in-memory mutations. It did not rehash weights or authorize deployment; queue ownership and real-model smoke remain pending.

2026-11-06 — Bitcoin BGE completed: 100 queries and 153,291 documents, ordinary nDCG@10 0.14436, matching the author-rounded 14.4% target. Coverage is now 9/13, all nine matching rounded targets. The existing queue advanced to Genealogy; no temporal judge or full TEMPO reproduction is claimed.

2026-11-06 — Genealogy BGE completed: 115 queries and 156,228 documents, ordinary nDCG@10 0.22041, matching the author-rounded 22.0% target. Coverage is 10/13, all ten matching rounded targets. Politics has started; temporal judge and full SOTA reproduction remain incomplete.

2026-11-07 — Economics INSTRUCTOR-L full-domain run completed: 83 queries, 93,756 documents, ordinary nDCG@10 0.17467, matching the published 17.5% after rounding. Coverage is 5/13; temporal judge metrics and the full baseline registry remain incomplete.

2026-11-07 — Monero INSTRUCTOR-L run tempo-monero-inst-l-20261107T080705Z has started; preparation completed and inference is in progress.

2026-11-07 — Monero INSTRUCTOR-L full-domain run completed: 65 queries, 85,093 documents, ordinary nDCG@10 0.16599 versus published 16.9%; it does not match after rounding. Coverage is 6/13 with five rounded matches. This is ordinary retrieval only; temporal judge and the full baseline registry remain incomplete.

2026-11-07 — Cardano INSTRUCTOR-L run tempo-cardano-inst-l-20261107T203540Z started after reactivating research swap; preparation complete.

2026-11-07 — Cardano INSTRUCTOR-L completed: 51 queries, 87,201 documents, ordinary nDCG@10 0.14613, matching published 14.6% after rounding. Coverage 7/13, six rounded matches; Monero discrepancy remains. Temporal judge remains unrun.

2026-11-07 — Travel INSTRUCTOR-L run tempo-travel-inst-l-20261107T224038Z started; preparation complete.

2026-11-08 — Travel run tempo-travel-inst-l-20261107T224038Z terminated during inference, last logged batch 5,649/44,420; no score. WSL subsequently reported uptime under one minute, consistent with a restart, but cause is unverified. Retry stopped at the host disk admission threshold; no inference started.

2026-11-08 — Cleared rebuildable Linux pip cache (3.5 GiB inside WSL) and Windows pip cache (264 files). Linux `python3 -m pip cache purge` failed because system Python lacks pip; removed the verified /home/nigel/.cache/pip contents and ran `wsl -d Ubuntu-24.04 -u root -- fstrim -v /`. Host free space after cleanup was 12,736,114,688 bytes, still below the 12 GiB (12,884,901,888-byte) guard. No experiment launched. An attempt to remove the research-generated temporary skill source directory was rejected by automatic command policy; it was not removed.

2026-11-08 — After user freed disk space (16,875,110,400 bytes observed free), Travel INSTRUCTOR-L retry tempo-travel-inst-l-20261108T151818Z launched; result pending.

2026-11-08 — Corrected stale TEMPO summaries in the baseline registry and local compute note to match the existing coverage report. The Travel retry remains live; no new result is claimed.

2026-11-08 — Travel INSTRUCTOR-L retry tempo-travel-inst-l-20261108T151818Z completed: 100 queries, 177,677 documents, ordinary nDCG@10 0.24973, matching the published 25.0% on rounding. INSTRUCTOR-L coverage is 8/13, with seven rounded matches. Temporal judge remains unmeasured. A separate local supervisor is being configured for the remaining five domains; this does not make other methods complete.

2026-11-08 — The Windows `ACL2027-LocalBaselineQueue` scheduled task runs the remaining INSTRUCTOR-L domains independently of chat tokens. `ACL2027-ExperimentBackup` snapshots an allowlist of run logs, aggregate summaries, manifests and coverage reports to the private GitHub branch `codex/experiment-backup` every 30 minutes and at sign-in. Backup status is in `cache/durable-backup-status.log`. Experiments require the computer to be awake; an interrupted or failed run stops for review. Scheduled backups cannot push while offline or without working Git credentials, and later runs retry fast-forward pushes.

2026-11-08 — Scheduled Bitcoin run tempo-bitcoin-inst-l-durable-20261108T203801Z stopped during inference after its last logged batch 1,549/38,323; the scheduler reported 3221225786 and WSL had restarted, but the cause is unknown. No score was produced. Verified no worker and idle GPU; preserved the attempt and explicitly admitted a new retry. The separate backup last reported success at 21:21 UTC; the remote backup branch was reachable.

2026-11-08 — Bitcoin retry tempo-bitcoin-inst-l-durable-20261108T213818Z completed preparation and its isolated inference worker was observed live. The INSTRUCTOR queue lists five remaining domains. Scheduled `ACL2027-BGEHandoff` checks for clean completion of that entire queue before invoking the reviewed BGE suite for its remaining HSM and History domains; any BGE launch or failure requires review before retry. The backup allowlist now includes those BGE records. Other retrievers, temporal judge and other SOTA systems remain incomplete; no factorial search is authorized.

## 2026-11-23 pivot to two-clock temporal evidence retrieval
Protocol amendment: the preregistered 144-cell factorial and further baseline reproduction are suspended by team decision to concentrate on a new contribution before the 4 Jan 2027 ARR deadline. Everything under `src/pilot/`, `annotation/` and the root *.md files is EXPLORATORY unless marked confirmatory in DECISION_LOG.md. Original reproduction results and protocol files are untouched. Status: Federal Register pilot (790 rules, 105 families), routed/gated eligibility reaches 0.86 top-1 on held-out families vs 0.18-0.30 for single-clock baselines, labels are metadata-derived; human annotation pending. See EXPERIMENT_RESULTS.md. No new SOTA or reproduction claim.

2026-11-25 — Pilot audit follow-up: added `src/pilot/controls_test5.py` and `src/pilot/make_figures.py`, reran BM25 and dense on test5, corrected `paper/main.tex` (6 pages) with four figures. Headline is now .78 BM25 / .71 dense against .50 / .47 for the best gated single-clock baseline; per-intent success criterion is not met (see EXPERIMENT_RESULTS.md). Still open: human queries and judgments, LLM re-ranker and stronger retriever baselines, official Q-TIE/Re3, rerun of correction/missing-date/ordinary-query analyses in the final setting, citation verification.

## 2026-11-26
Regenerated the human study sheets (sampling bug). Ran a Codex stand-in for writers and labellers and an LLM re-ranker through Codex; router accuracy .49 on Codex-written questions, re-ranker ahead of routed v2 there. Started the ARIS auto-review loop (review-stage/, local). Details: EXPERIMENT_RESULTS.md.

## 2026-11-26 (ARIS review loop)
Round 1: 3/10; round 2: 4/10 (both not ready). Added to the paper: router-over-baselines control, model-written questions, re-ranker, two-date probes (parser swaps dates on the wording used), title-cluster audit (20/405 clusters cite non-overlapping CFR parts); judge agreement rescored from saved answers (106 and 110 of 120). Round 3 stopped on a Codex usage limit. Scripts: src/pilot/review_fixes.py; review files in review-stage/ (local).

## 2026-11-26 (ARIS round 3: 4/10, not ready)
The family screen treated a missing CFR part as a different part; corrected to 18/405 flagged (6/100 test5, 59 cases) and described as a heuristic. Paper now states the 200-character truncation of DATES text for judges and re-ranker and says title clusters in the conclusion. The earlier "20 of 405" is superseded.

## 2026-11-26 (ARIS round 4, loop finished: 4/10, not ready)
Round 4 found that some effective_on values are expiry dates (confirmed on 2021-02121, 2021-02127, 2022-01530; at least one study case has a wrong gold NONE for this reason). Screen: src/pilot/screen_date_roles.py flags 19 of 3650 (false positives included), 2 in test5. Paper no longer claims text-verified effective dates. Evaluated dates and scores unchanged.

## 2026-11-27
Paper recast as a failure analysis (new title, abstract, structure, summary table of failures, RQs and findings), checked with the HKUSTDial benchmark-paper-template and pre-submission-reviewer skills. No new experiments or numbers. Not yet re-reviewed by Codex.

## 2026-11-27 (round 5 review: 3/10, not ready; reviewer gpt-6-luna high)
Cheaper reviewer than rounds 1-4 (gpt-6-astra), so the score is not comparable. Fixed: "every system loses accuracy" overstated (dense v2 with true intent and dates does not drop); re-ranker gold availability now reported (.78/.85 on model-written, .91/.93 on templates); judge model (claude-sonnet-5-5) and instructions saved to annotation/judge/PROMPTS.md from session logs. Own check: conclusion wrongly said the date parser failed on rewritten questions; corrected. Not fixed (needs new evidence): replacement relations, date roles, independently written questions.

## 2026-11-28: improvement round 2
Executed: error breakdown, test6 build, model query parser and repaired regex parser on fresh model-written sets, re-ranker, model audits of date roles and cluster replacement. Written into paper/main.tex (new section "What Repairs the Language Failure", audit paragraphs). Not verified: no human questions, labels or audits; the reading of the 20 date disagreements is the assistant's. Next: ARIS review loop.
ARIS run 2: three rounds, 4/10 not ready. Open: human questions and labels; human check of clusters (a model judges 45 of 100 test5 clusters not to be replacement chains); stronger retriever (download needs approval). The gpt-6.1-sol re-ranker beats the repaired pipeline with BM25 candidates.
