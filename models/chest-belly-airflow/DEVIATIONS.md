# Chest and belly tape measures and device airflow: deviations

Technical edition. [Simple edition](DEVIATIONS-SIMPLE.md) · [Outcome](OUTCOME.md) · [Protocol](PROTOCOL.md) · [Machine-readable protocol](PROTOCOL.json) · [Data credit](NOTICE.md)

Section 18 of the protocol requires every change after seal C1 to be listed here as a numbered deviation with its reason and time. Seal C1 is commit 2691f44 on the public main branch. Times are in UTC.

`PROTOCOL.md` and `PROTOCOL-SIMPLE.md` are unchanged since C1, `PROTOCOL.json` differs from its C1 bytes only in the wording of one line (deviation 3), and each of the ten files whose SHA-256 `PROTOCOL.json` lists under `companion_files` still has that SHA-256. One of them, the data credit `NOTICE.md`, was changed in commit 4df28b9, which added a paragraph on the outcome, a sentence on the S2 values that this folder holds and links to both outcome editions; the commit after it restored its C1 bytes, before either commit was published. No deviation below changes a rule, a number or the code. Deviation 1 records a run condition that was not met; deviation 2 records how the counts of people in a fit, in sections 12 and 13, were read; deviation 3 records a wording change in `PROTOCOL.json` made after the outcome.

## State of the study

Stage S2 ran on 1 December 2026 from 16:48 to 17:27, on the fitting people only, with the code of seal C1 and the S2 runner `run_s2.py` (commit 7d5bd64). It stopped at the gates of section 14. The values below are gate results on the fitting people, not test results:

- **Sensitivity gate: failed.** R1, estimated by the folds, had lower error than R0 in 38 of the 48 fitting people; 40 are needed. U1 did so in 41. The 7 people with fewer than 15,000 common rows count as not beating R0.
- **Detectable effect for V1: above the limit.** With s = 0.519, the sample standard deviation of d over the 41 people with at least 15,000 common rows (d from the fold estimates of M* and R1), the detectable effect is 0.545 x s = 0.283, above the limit of 0.20.
- The causality test passed, and no fit exceeded its time limit.

Sections 14 and 19 therefore applied: the track returned to the lead, no `FREEZE.json` exists, seal C2 has not been made, and the test people's files have not been fetched. A separate reviewer recomputed the gates with code of their own and found the same results. The lead then decided that this stop is the outcome of protocol version 1: no rule is changed and S2 is not run again. The 32 test people stay unopened and are reserved; any later use of them needs a new protocol version, sealed before any of their files is fetched. [OUTCOME.md](OUTCOME.md) reports the outcome.

## Deviations

### 1. CPUs 8 to 15 were not kept free of other work during stage S2

- **Time.** 1 December 2026, throughout stage S2, 16:48:40 to 17:27:13. Other work was measured on these CPUs at 16:48:30, before the stage `folds`, and in every sample from 16:56:30 to 17:27:13.
- **Rule.** Section 17, item 12, S1 completion (2 December 2026): "Stage S2 runs with CPUs 8 to 15 kept free of other work."
- **What happened.** `run_s2.py` runs S2 in three stages: `folds` (16:48:40 to 16:55:40), `final` (16:57:00 to 17:07:43) and `gates` (17:08:29 to 17:27:13). Each stage was started by a private helper script, `run_stage.sh`, which is kept in the private records and not in this folder; `run_s2.py` itself does not measure the load. The helper measured the load of CPUs 8 to 15 three times for 10 s before each stage and once for 10 s after it, while no stage was running: the share of time each CPU was busy, read from `/proc/stat`, averaged over the eight CPUs. It logged these samples and did not wait for the load to fall, so no stage of S2 waited for a quiet machine. (The second timing run of S1, section 17 item 12, had waited for three consecutive samples below 15%.)

  | Stage | Before (three samples) | After |
  |---|---|---|
  | `folds` | 0.3%, 0.3%, 7.8% (one CPU at 17%) | 0.1% |
  | `final` | 9.8%, 11.2%, 7.9% | 19.8% |
  | `gates` | 15.4%, 15.7%, 19.9% | 9.4% |

  Other work was therefore already using these CPUs in the 10 s just before the stage `folds` started, and it used them from before the stage `final` until after the stage `gates`. No sample was taken during a stage, so whether other work ran during the stage `folds` is not known.
- **Reason.** Other work on the shared machine, not part of stage S2, ran on CPUs 8 to 15 while S2 ran, and the helper that started each stage logged the load without waiting for it to fall.
- **Effect.** None was found. The only rule whose outcome depends on how busy the machine is, is the slow-fit rule of section 19, which concerns wall-clock time, and no fit came near its limit. All 36 network fits of S2 took 10.9 to 27.8 s: the A2 fits 10.9 to 14.7 s against a limit of 120 s, and the fits of A3, which is M*, and of its four twins 16.9 to 27.8 s against a limit of 240 s. The longest fit of each kind took less than one eighth of its limit. The 18 network fits of the stage `final` (6 final fits and 12 twin fits) took 12.8 to 26.7 s. No fit was stopped and no number of updates changed. The stage `gates` made no fit. The separate reviewer's NumPy forward passes from the written weights give the same fold and in-sample errors as the run, within 1.1e-16 L/s. Whether the load changed the last bits of any network weight was not checked; a check would need fits beyond the budget of 36.
- **Later runs.** None: the lead decided that S2 is not run again under protocol version 1 ([OUTCOME.md](OUTCOME.md)).

### 2. Sections 12 and 13 count 40 people in a fold fit and 48 in a final fit; the fits used 33 to 35 and 41

- **Time.** Applied throughout stage S2, 1 December 2026, 16:48 to 17:27.
- **Rule.** Section 12, scaling of inputs: the means and standard deviations "are person-weighted and come from the people of the fit: 40 in a fold fit, 48 in a final fit". `PROTOCOL.json` (`fitting.scaling`) and the Simple edition give the same counts, and the Simple edition says that five folds are 40 people. Section 13, item 3: "Final models of every arm are then fitted on all 48 fitting people." `PROTOCOL.json` (`fitting.final_models`) says the same: "Every arm is fitted on all 48 fitting people.", and so does item 3 under "How settings and the final model are chosen" in the Simple edition: "The final models of every arm are then fitted on all 48 fitting people." Section 10 says that a person needs at least 15,000 common rows to be fitted or scored, and section 17, item 7 found 41 such people among the 48; persons 31, 33, 37, 43, 44, 47 and 53 have fewer and are not fitted.
- **What was done.** Every fit made on a group of people, with its scaling statistics, its person weights and its batch draws, used the people of the fit who have at least 15,000 common rows. The fold fits that held out folds 1 to 6 used 34, 35, 35, 33, 34 and 34 people. The final fits of R1, R1d, A1, A2 and A3, and of the four twins of M* (C-stale, C-nosize, chest-only and belly-only), each used the 41. U1 is not fitted on a group of people: it is fitted on each person's own rows 1 to 6,000, and it was fitted for each of the 48 fitting people. R0 has nothing to fit.
- **Reason.** Section 10 decides who is fitted. The counts 40 and 48 in section 12, and "all 48 fitting people" in section 13, hold only when every fitting person has at least 15,000 common rows. The words "the people of the fit" are followed, and "all 48 fitting people" is read as all the fitting people whom section 10 allows to be fitted. The method is that of sections 10, 12 and 13 as sealed. The separate reviewer's scalers, computed from the same people, equal the written ones exactly.

### 3. One line of `PROTOCOL.json` was reworded after the outcome

- **Time.** 2 December 2026, after the outcome of protocol version 1 was published. The change is in the commit that adds this entry.
- **Rule.** Section 18: every change after seal C1 is a numbered deviation with its reason and time (`governing_document` in `PROTOCOL.json`).
- **What was done.** The line `rights.lease` of `PROTOCOL.json` now begins "The instruction of 27 November 2026, with the admission, covers". Before, it attributed that instruction to a person. The rest of the line and every other line of the file are unchanged.
- **Reason.** To remove a private quotation from a public file.
- **Effect.** None on the study. The line covers the same downloads as before, and no rule, number or result changed. `PROTOCOL.md` and `PROTOCOL-SIMPLE.md` were not changed, so their SHA-256 values under `companion_files` still hold. No file records the SHA-256 of `PROTOCOL.json`, and no `FREEZE.json` exists. `fetch.py` compares `PROTOCOL.json` byte for byte with the public main branch, so once this change is on that branch the gate of stage D1 opens as before. The 32 test people stay unopened.
