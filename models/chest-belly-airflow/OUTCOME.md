# Chest and belly tape measures and device airflow: outcome of protocol version 1

Technical edition, 2 December 2026. [Simple edition](OUTCOME-SIMPLE.md) · [Deviations](DEVIATIONS.md) · [Protocol](PROTOCOL.md) · [Machine-readable protocol](PROTOCOL.json) · [Data credit](NOTICE.md)

Protocol version 1 ended at stage S2. Two gates of section 14 failed on the fitting people, and in that case sections 14 and 19 return the track to the lead with the test people unopened. The lead decided that this stop is the outcome of version 1: no rule is changed and S2 is not run again. No model was frozen, seal C2 was not made, no test person's file was fetched, and neither verdict, V1 or V2, was reached.

Every result on this page was computed on the 48 fitting people. The fold errors come from the choice step inside the fitting people (section 13). They are not test results, and they do not estimate the error for anybody outside the 48.

Times are in UTC, and in UTC every stage below took place on 1 December 2026. The date 2 December 2026 in this page's heading and in the protocol's marks "S1 completion (2 December 2026)" is the date in UTC+11, the time zone in which the commits were made.

## 1. What version 1 set out to test

Section 1 asks how well a chest tape and a belly tape, which read circumference in mm, tell the airflow in the breathing device at the face mask at the same moment, for a seated adult whom the model has never seen and with no calibration on that person.

The data are the 80 adults of the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, on PhysioNet (CC BY 4.0). Each sat with a full-face mask for one recording of nominally 1,200 s while a CPAP machine raised the mask pressure in steps. The allocation of section 7 made 48 people fitting people and 32 test people, whose files were to be fetched once, after the freeze, and used only for scoring.

Two comparisons were to carry verdicts, both scored once on the 32 test people:

- **V1 (primary).** The chosen model M* against R1, two fixed gains applied to each tape's change over 20 rows (0.2 s), the same two gains for everybody. Threshold: 10% lower error.
- **V2.** M* against C-stale, the same model refitted with every tape input 4.0 s older. Threshold: 30% lower error. V2 asks whether the skill comes from the present breath or from rhythm alone.

The error of an arm for one person is the mean absolute error on that person's common rows, the issue rows that pass every quality rule for every arm (section 10), in L/s. The effect for one person is d = 1 - E(M*) / E(R1). M* was to be chosen in the folds from three candidates: A1, a linear model with a ridge penalty; A2, a small network; A3, a sequence network over the tape steps of the last 5.0 s in their order in time. Before any freeze, section 14 runs gates on the fitting people: a causality test, a sensitivity gate, the expected half-widths, the detectable effect for V1 and the fit times.

## 2. What was done

| Step | Time (UTC, 1 December 2026) | What happened |
|---|---|---|
| Allocation | 08:38:34 | `allocate.py` computed the split once (`ALLOCATION.json`). |
| C0 seal | pushed at 12:21 | Commit 7057236: the protocol in both editions and in `PROTOCOL.json`, the allocation, the pins and the downloader. A separate reviewer had admitted the protocol and recomputed the allocation with code of their own. |
| D1 | 12:22:54 to 12:37:48 | `fetch.py` fetched the 96 count and unit files of the 48 fitting people, 789,114,719 bytes, in 199 logged requests. Each file equalled its SHA-256 in `ALLOCATION.json`. |
| S1 | about 12:55 to 13:54; the admission review and the lead's decisions followed before C1 | The numbers of section 17 were set from those files; the pipeline code and its tests on invented data were written; fit times were measured. A separate reviewer admitted S1, and the lead's eight decisions were written in, marked "S1 completion". |
| C1 seal | pushed at 15:05:48 | Commit 2691f44: the protocol re-issued with the S1 numbers. |
| S2 | 16:48:40 to 17:27:13 | `run_s2.py` (commit 7d5bd64) ran three stages on the fitting people: `folds` (16:48:40 to 16:55:40), `final` (16:57:00 to 17:07:43) and `gates` (17:08:29 to 17:27:13). Two gates failed, and S2 stopped. |
| Freeze review | two rounds, the second ending at 18:22 | A separate reviewer who did not run S2 recomputed the common rows, the fold errors, the choices, the final gains, the gates and the causality test with code of their own. Every number agreed. The reviewer confirmed that the stop is correct and that seal C2 must not be made. |
| Lead's decision | after the second round | The stop is the outcome of version 1. |

Three deviations are recorded under section 18 in [DEVIATIONS.md](DEVIATIONS.md). None changes a rule, a number or the code.

1. CPUs 8 to 15 were not kept free of other work during S2, and no stage waited for a quiet machine. The only rule whose outcome depends on load, the slow-fit rule of section 19, was never near its limit.
2. Sections 12 and 13 count 40 people in a fold fit and 48 in a final fit. Section 10 allows only the 41 fitting people with at least 15,000 common rows to be fitted, and the fits used 33 to 35 people and 41.
3. On 2 December 2026, after this outcome, one line of `PROTOCOL.json` was reworded to remove a private quotation. It covers the same downloads as before.

## 3. Gate results

All gates ran on the fitting people. 41 of the 48 have at least 15,000 common rows (600 s at the nominal rate), the minimum section 10 sets for a person to be fitted or scored; persons 31, 33, 37, 43, 44, 47 and 53 have fewer. Where a result below has n = 41, it is over those 41 people.

| Gate or check | Rule | Result on the fitting people | Outcome |
|---|---|---|---|
| Causality test (section 14) | For up to 200 drawn common rows per person, with every later row replaced by noise or cut off: inputs change by at most 0.000000001 in their own units, outputs by at most 0.000001 L/s, for every arm | 46 people (persons 43 and 44 have no common rows), 9,200 rows: largest input change 0, largest output change 0 L/s | Passed |
| Sensitivity gate (section 14) | R1 by the folds, and U1, each beat R0 in at least 40 of the 48 | R1 in 38, U1 in 41 | **Failed** |
| Expected half-width, V1 (section 14) | 1.96 x s / sqrt(32), with s from the fold values of d; recorded | s = 0.519, n = 41: 0.180, above the threshold of 0.10 | Recorded |
| Expected half-width, V2 (section 14) | The same, with d from the final M* and the final C-stale; in-sample; recorded | s = 0.209, n = 41: 0.072, below the threshold of 0.30 | Recorded |
| Detectable effect, V1 (section 14) | 0.545 x s; above 0.20 returns the track to the lead | 0.545 x 0.519 = 0.283 | **Failed** |
| Fit time (sections 14 and 19) | No A2 fit above 120 s, no A3 fit above 240 s | 36 network fits, 10.9 to 27.8 s; none stopped | Passed |
| Forward-pass check (section 12) | NumPy forward pass within 0.00001 L/s of the library | Largest difference 4.1e-15 L/s against the 64-bit library, 1.7e-6 L/s against the 32-bit model | Passed |

**Sensitivity gate.** R0 always answers 0 L/s. U1 is fitted on each person's own rows 1 to 6,000, which lie before any mask pressure. With R1, ten people count as not beating R0: the seven with fewer than 15,000 common rows, who count so by the rule of section 14, and persons 6, 42 and 62 among the 41 scored. U1 beat R0 in all 41 scored people. Because S1 had found only 41 eligible people, the gate could tolerate one failure among them (section 14, S1 completion); R1 had three. R0's error for a person is the mean size of the target itself, and persons 6, 42 and 62 are three of the four people with the lowest R0 fold error, that is, the smallest swings of airflow about its running mean.

**Detectable effect.** d was computed for each of the 41 people from their fold errors of M* (A3) and of R1. Its sample standard deviation is s = 0.519, so the detectable effect is 0.545 x 0.519 = 0.283, above the limit of 0.20. d is at most 1 and has no lower bound, so a person for whom M* has a much larger error than R1 has a large negative d. Persons 62 and 71 have d below -1, and together they make up 64% of the sum of squared differences from the mean from which s is computed. Over the 41 people the mean of d is 0.117, the median 0.263, and 30 of the 41 values are above zero. These values describe the spread that the gate uses. They come from the same folds that chose M*, they carry no interval, and they are not an estimate of V1.

**Expected half-widths.** Section 14 says that if an expected half-width is above its verdict's threshold, the verdict is unlikely to separate its threshold from no difference. V1's, at 0.180 against 0.10, is above. V2's, at 0.072 against 0.30, is below, but it is in-sample: the final M* and C-stale were scored on the people they were fitted on.

## 4. Results of the choice step inside the fitting people

Each fitting person's fold error comes from models fitted on the other five folds. The fold error of an arm is the mean, over the 41 people, of each person's mean absolute error on common rows. The same folds chose every setting and M*. These are fold errors on fitting people. They are not test results, and they do not estimate the error for people outside the 48.

| Arm | Setting chosen in the folds | Fold error (L/s, mean over 41 fitting people) |
|---|---|---|
| R0 | none | 0.5664 |
| R1 | none | 0.3603 |
| R1d | D = 0 rows | 0.3603 |
| A1 | k = 0.1 | 0.3500 |
| A2 | 50 tape steps (2.0 s) | 0.3261 |
| A3 | one setting | 0.2998 |

Each setting was chosen by the lowest fold error (section 13, item 1), and M* by the rule of item 2.

- **A1's k.** k sets the strength of A1's ridge penalty (section 12). k = 0.1, 1, 10, 100 and 1000 gave fold errors of 0.3500, 0.3568, 0.4091, 0.5243 and 0.5614 L/s; 0.1 is the lowest.
- **A2's history.** 50 tape steps gave 0.3261 L/s and 25 gave 0.3470 L/s.
- **R1d's delay.** R1d is R1 with the tape change taken D rows earlier, D from 0 to 25 chosen in the folds; it is descriptive (section 11). The fold error rose with D, from 0.3603 L/s at D = 0 to 0.4079 L/s at D = 25. With D = 0, R1d is R1.
- **M\*.** M* is the simplest candidate, in the order A1, A2, A3, whose fold error is at most 1.01 times the lowest of the three (section 13). The lowest was A3's, so the limit was 1.01 x 0.29980 = 0.30280 L/s. A1 (0.34998) and A2 (0.32605) are above it, so M* is A3.

**Final fits.** The final models were fitted on the 41 fitting people with at least 15,000 common rows (deviation 2). R1's final gains are 0.7319 (chest) and 0.2530 (belly) L/s per mm of change over 20 rows; R1d, with D = 0, has the same gains. A2 and A3 were each fitted three times, once per seed, and so was each of the four twins of M*, which are M* refitted with one change: C-stale (tape inputs 4.0 s older), C-nosize (no size block), chest-only and belly-only (one tape only). With the 12 A2 and 6 A3 fold fits, that makes 36 network fits, the full budget of section 12. U1 was fitted on each of the 48 fitting people's own rows 1 to 6,000 and was available for all 48.

## 5. What this outcome shows and what it does not show

**It shows** that the comparison fixed in advance could not be run with the sensitivity the protocol required. Two gates, written before any recording was opened, failed on the fitting people, and the protocol's rule for that case is to stop with the test people unopened. The rule was followed.

**It does not show** that the tapes cannot estimate airflow, and it does not show that they can. No test person was scored, neither V1 nor V2 has a verdict, and no label of section 15 applies. The fold errors of section 4 are not evidence for or against either verdict: the same fitting people chose the settings and M*, and the numbers carry no interval.

**What the failed gates mean under the protocol.** Section 14 reads a failed sensitivity gate as a fault of the pipeline, not of the question. A detectable effect of 0.283 means that, with the spread of d seen in the folds, the smallest mean effect that V1 could detect on 32 test people with 80% power is 0.283: nearly three times V1's threshold of 0.10, and above the protocol's limit of 0.20, above which sections 14 and 19 return the track to the lead. The separate reviewer recomputed both gates with code of their own and found the same results, so neither failure is a difference between two implementations of the written rules. Which step of the pipeline, or which rule, each failure traces back to was not examined further, because the lead decided against changing or re-running anything under version 1. The facts on record are those of section 3: 7 of the 10 people who do not beat R0 with R1 count so by rule; persons 6, 42 and 62 have small airflow swings; U1 beats R0 in all 41 scored people; and two people with large negative d make up most of the spread behind s.

## 6. The test people and any later version

The 32 test people's 64 files (530,384,910 bytes) have not been fetched or opened. The private request log has had no entry since the end of D1, at 12:37:48 UTC on 1 December 2026. The D2 stage of `fetch.py` stays closed, because it needs a `FREEZE.json` that names this protocol; in offline dry runs after S2 it refused with "seal C2: there is no FREEZE.json in this folder".

The test people are reserved. Any later use of them needs a new protocol version, sealed on the public main branch before any of their files is fetched. The rules of version 1, including the D2 gate of section 20, stay as sealed at C1.

Section 23 of version 1 ("No reserve") says that after this track the 80 people are spent for confirmatory tests and that any later method tried on them is exploratory. The 48 fitting people's recordings have been read at S1 and S2, and the results on this page are known to anybody who writes a later version. How a later version labels its results is for its own protocol to state.

## 7. Where the records are

**In this folder, on the branch `chest-belly-airflow`.** The protocol as sealed at C1 and unchanged since, except for one reworded line of `PROTOCOL.json` (deviation 3) ([Technical](PROTOCOL.md), [Simple](PROTOCOL-SIMPLE.md), [machine-readable](PROTOCOL.json)); the allocation; the deviations ([Technical](DEVIATIONS.md), [Simple](DEVIATIONS-SIMPLE.md)); the S2 runner `run_s2.py` and its tests (commit 7d5bd64); this page and its [Simple edition](OUTCOME-SIMPLE.md).

**The data credit.** [NOTICE.md](NOTICE.md) stays as sealed at C1, because `PROTOCOL.json` lists its SHA-256 among its companion files and a change would make that value fail. Its list of our changes names the steps that the protocol fixes, among them estimates and error summaries for the 32 test people; under version 1 none was computed for any test person. It also says that it is brought up to date with the results; for version 1, this page and the deviations pages take the place of that update. The values on these pages were computed from the recordings of the 48 fitting people, and the dataset's CC BY 4.0 attribution in `NOTICE.md` applies to them.

**In the track's private records, outside the repository.** `S2-STOP.json` (the stop and the deviations); `S2-RECORD.json` (every S2 number with its command and source file); `FOLD-TABLES.json`; the run outputs `run/FOLDS.json`, `run/FINAL.json` and `run/GATES.json`; the CPU-load log and the command log, with the helper script `run_stage.sh` that started each stage, wrote the CPU-load log and entered each stage's command and exit status in the command log; the notes and code of both rounds of the freeze review.

**Not published.** The fitted weights, 513 files of NumPy arrays (246 from the fold fits, 267 from the final fits), and the fold tables stay private. Section 22 lists both among the files published at the seals of section 18 and names no seal for them before C2, which was not made. The SHA-256 of every weight file is in the private records. The files that hold the fold tables, the gate results and those weight hashes have these SHA-256 values, so that any later publication can be checked against this page:

| Private file | SHA-256 |
|---|---|
| `FOLD-TABLES.json` (fold tables) | 7aaae9d65db15e3f100b64b442fc8ae6fe54e2f8dacce6732a7d9e09201a2dd2 |
| `run/FOLDS.json` (fold fits, with the SHA-256 of each fold weight file) | e2ab0237de12ec88c9d35f4d558687f09dccc0c66adb0c6a2b177f3f1d8cec5b |
| `run/FINAL.json` (final fits, with the SHA-256 of each final weight file) | 97f1f9cf3213af8bbcff13ae42b3e2ad0be843e2ee9f41adb8bc0d66fbc305c4 |
| `run/GATES.json` (gate results) | b6f95e04d4caff3d9c6f37dbbf26fcb5701582ee958d6f9e14f483a45108b8f5 |

No recording, waveform, per-sample estimate or subject table is in this folder.
