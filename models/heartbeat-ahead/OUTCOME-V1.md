# Heartbeat ahead: what a chest belt and an eye tracker add to a 2-second heart-period forecast: outcome of protocol version 1

Technical edition, 5 December 2026. [Simple edition](OUTCOME-V1-SIMPLE.md) · [S2 record, second run](S2-RECORD-RUN2.json) · [S2 record, first run](S2-RECORD-RUN1.json) · [Members received at D1](MEMBERS-D1.json) · [Deviations](DEVIATIONS.md) · [Protocol](PROTOCOL.md) · [Machine-readable protocol](PROTOCOL.json) · [Allocation](ALLOCATION.json) · [Data credit](NOTICE.md)

## 1. Outcome: pipeline not sensitive

Stage S2 stopped at the sensitivity gate, and a search for a fault with development data only found none. By the protocol's rule (protocol sections 14, gate 1, and 22) the outcome is **pipeline not sensitive**, and no test person is fetched.

**The gate in one line.** On mask M1, the Hodges-Lehmann estimate (HL) of the 42 development people's fold values of L = ln(RMSE(arm 1) / RMSE(arm 2)) was **0.0032955**; the gate needed at least T_ref = ln(1/0.98) = **0.0202027**. As a typical error ratio, exp(−HL) = 0.99671: with the chest belt, the typical development person's error in forecasting the heart period 2 s ahead was 0.33% lower than with heart timing alone, where the gate needed 2%. The mean of the people's RMSE was 60.198 ms for arm 1 and 60.003 ms for arm 2.

**What the label says.** The pipeline was checked and found correct on every point the search covered (section 6). Three investigators working separately, and a synthesiser who checked their work, found no bug, no misreading of the data and no rule applied against the protocol's own text that bears on the gate (section 6.8, item 5, reports a difference between code and text in a development fact that does not enter the gate); code written separately from the protocol text reproduced the gate value. "Not sensitive" therefore does not describe a broken method. It records that the track's premise did not hold in these 42 development people. The premise was that the belt, which follows breathing, would lower the 2 s forecast error by at least 2%, so that the belt step could show that the method detects a known effect before the eye tracker is asked about. With every input ending 0.60 s before the forecast is made, the sealed method found 0.33%.

**What follows.** No file of a test, transfer-test or reserve person was fetched, and none will be fetched under protocol version 1: 102 people (section 11). The chest-belt question (P1), the eye-tracker question (P2) and the transfer check (S1) are not answered. Nothing was tested on held-out people, and nothing here is a claim about people in general. The outcome is not a Bounded no, which needs test people (protocol section 15).

| Quantity | Value |
|---|---|
| People | 42 development people: 20 of experiment 4 and 22 of experiment 5 |
| Rows on mask M1 | 128,723 |
| HL of the 42 fold values of L | 0.0032955 (the record: 0.0032955172830382) |
| Typical error ratio, exp(−HL) | 0.99671 |
| Typical lower error with the belt, 1 − exp(−HL) | 0.33% |
| Threshold T_ref | 0.0202027, a 2% lower error |
| Amount to add to every person's L for HL to reach T_ref | 0.0169 |
| People with L > 0 (lower error with the belt) | 28 of 42 |
| People with L ≥ T_ref (error at least 2% lower with the belt) | 5 of 42 |
| People with L ≤ −T_ref (error at least 2% higher with the belt) | 4 of 42 |
| Mean RMSE, arm 0 (the last interval I1, no fit) | 71.53 ms |
| Mean RMSE, arm 1 (heart timing), ridge penalty k = 100 | 60.198 ms |
| Mean RMSE, arm 2 (heart timing and belt), ridge penalty k = 10 | 60.003 ms |

**Terms.** RMSE is the root mean squared error, in ms, of one person's forecasts over that person's rows. A *fold value* is a development person's RMSE from models fitted on the other four of five folds of people, never on that person. L > 0 favours the belt; L = 0.0202 means a 2% lower error. HL is the median of all pairwise averages (L_i + L_j)/2, i ≤ j, over the 42 people (903 averages): the typical person's value, which one or two extreme people move little. The mean RMSE of an arm is its fold error, the mean over people of their fold-value RMSE (protocol section 13). An arm is one forecasting rule or model; arms 3p and 3h split block E into its pupil and head parts, a swapped twin feeds an arm one block of another person watching the same video at the same moment, and arm 7 forecasts from a template of what the video does to everyone's heart period. A block is a group of inputs: H (heart timing), B (belt), E (eye tracker). A mask is the set of rows on which a question's arms are fitted and scored: M1 for the chest-belt question, M2 for the eye-tracker question, M2(h) for M2's rows at horizon h. "Section N" means a section of this page; "protocol section N" means a section of [PROTOCOL.md](PROTOCOL.md).

## 2. What the gate measured

**The question** (protocol, section 1). For a seated adult the models have never met, how much does a chest belt, and then an eye tracker, add to a forecast of the heart period 2 s ahead, beyond the heart's own recent beats? Breathing is known to change the heart period within each breath. The belt step is therefore also the check that the method is sensitive: if the method could not show the belt's effect, a "no" for the eye tracker could not be read. The gate applies this check to the development people, before any test person is fetched.

**The data.** The Brain, Body, and Behavior Dataset (BBBD), version 1.2, experiments 4 and 5: seated adults watching short educational videos, recorded with an ECG, a chest belt and an eye tracker. Each development person has six recordings, 252 in all.

**Forecasts and target.** A forecast is made every 0.5 s, at issue time t. The target is HP(t + 2 s): the length, in ms, of the authors' hand-corrected R-R interval that contains t + 2 s. Models forecast HP(t + 2 s) − I1, where I1 is the last interval between detected beats, and the forecast is I1 plus the model's output. Every input uses only samples stamped at or before t − g. Check C-reach set the guard gap g at S2: g = 0.60 s. The first issue time is t0 = 33.0 s.

**The two arms.**

- **Arm 1** reads block H: 12 numbers from the track's own causal beat detector on the released ECG. They are the last 8 intervals between detected beats, their mean, SD and least-squares slope, and the time since the last available beat.
- **Arm 2** reads H and block B: 34 numbers from the belt, band-passed 0.05 to 1 Hz with forward-only filters and divided by its SD over the first 16 s of the recording. They are the means of 32 bins of 0.25 s over the last 8 s, the SD over the last 16 s, and the mean absolute difference between consecutive samples over the last 16 s, times 128 (per second).

**Fitting.** Protocol section 13's rule chose ridge regression as the family (section 5). Each person weighs equally in a fit. Each arm takes the penalty k from {0.1, 1, 10, 100, 1000} with the lowest fold error. The five folds hold whole people. Fold numbers are assigned within each experiment, so each fold takes 4 people of experiment 4 and 4 or 5 of experiment 5 (9, 9, 8, 8 and 8 people), as fixed in `ALLOCATION.json`.

**The rule** (protocol sections 14, gate 1, and 22). On M1, the HL of the development people's fold values of L must be at least T_ref. If it is not, a fault is looked for with development data only; if none is found, the outcome "pipeline not sensitive" is published and no test person is fetched.

## 3. What was done, in order

All times are UTC, on 5 December 2026. The date in the heading is local (UTC+11).

| Step | Time (UTC) | What |
|---|---|---|
| Seal C0 | Commit at 06:50:55 | 0295eb2: protocol version 1 as admitted, with the code, its tests and the fetch plan. |
| Stage A and seal C1 | Allocation run once at 06:54:31; commit at 07:02:23 | 8e72901: `ALLOCATION.json`, with 42 development, 30 test, 24 transfer-test and 48 reserve people. A separate reviewer recomputed every group and fold with code of their own. |
| Stage D1 | 07:35:52 to 08:16:26 | One run, no resume. 803 requests to zenodo.org, as planned (bound 823): 798 member ranges, 433,630,180 member bytes. 2,272 members received: 2,268 of the 42 development people and 4 root members (`.bidsignore` and `dataset_description.json` of experiments 4 and 5). A separate check (08:18 to 08:25) found every request inside the lease. |
| Stage S2, first run | 08:30:56 to 08:31:40 | Stopped by rule before any fit (section 4). A separate review (08:33 to 08:50) agreed. |
| Revision 1 | Decided about 08:50; files changed 08:54 to 09:20; admitted again 09:22 to 09:40; commit 39a6323 at 09:40:40 | R1 to R5 (section 4). |
| Stage S2, second run | 09:45:16 to 09:54:24 | Stopped at the sensitivity gate (section 5). |
| Separate review of the second run | 09:59 to about 10:16 (file times) | Rebuilt the reading, the checks, the rows and every ridge fit with code of its own; the same gate value. |
| Fault search | 10:22 to 11:08 | Investigators A, B and C, then the synthesis. No fault found (section 6). |
| The lead's decision | About 11:15 | Outcome "pipeline not sensitive"; no test person fetched; the fit-time rule left open with its bound (section 9). |

`MEMBERS-D1.json` gives the SHA-256 of each of the 2,272 members. Its field `"transfer_part": "fetched"` is the downloader's starting value, which changes only if the transfer part of stage D2 is stopped. Stage D1 has no transfer part: its lease holds no transfer-test person, and no such member is listed.

## 4. Stage S2's first run, and revision 1

S2 first ran under the protocol as sealed at C0 and stopped before any model was fitted ([S2-RECORD-RUN1.json](S2-RECORD-RUN1.json)). Its checks found three properties of the raw files that the rules had not foreseen.

1. **File lengths.** 168 of the 252 recordings were dropped: their eye-tracker files were 3 samples (40 recordings) or 4 samples (128 recordings) longer than their ECG and belt files, and the integrity rule allowed at most 2. The excess was the same for every person and grew with the video's length, about 86 ppm, while the ECG and belt files had exactly 128 × D samples. Every person kept 2 recordings, one fewer than the person rule needs.
2. **The pupil.** The median blink rate was 0.0 per minute, so C-code treated the raw pupil file as filled. Blinks are runs of zeros with filter ringing at their edges. The ringing set the plausible range's lower end at −381.3, so tiny positive values below 1 counted as valid and cut each blink into runs of 1 to 3 missing samples. With values below 1 counted as missing, the first run's reviewer found a median blink rate of 6.5 per minute.
3. **The head.** C-interp's noise test could not decide in 40, 23 and 35 of the 42 people (head x, y and z). The level term of the fill level, 1.5 × 10^(−5) times the median absolute value, grew with the coordinates' large offsets (medians of about 5,000 px, 2,630 px and 650 mm).

With both the pupil and the head out of block E, protocol section 14 returns the stage to the lead. The record's stop message is the general one, "C-interp: the belt is interpolated or cannot be checked, or neither pupil nor head can stay in block E"; its second half applied, and the belt passed. The record also lists plausible ranges for the ECG and the belt, which the protocol does not define and the code did not use.

**Revision 1** (`DEVIATIONS.md`, entry 1). R1: an eye-tracker file may be longer than the amplifier's files by at most 2 + ⌈n/10,000⌉ samples, and is cut to their length, the files aligned at their first sample. R2: pupil values below 1 count as missing. R3: C-interp takes the head's level about its median, as for the ECG and the belt. R4: `run.py` records each fit's own time, so that protocol section 22's fit-time rule can be judged from the record. R5: three wording points, among them that the C-code record lists no range for the ECG and the belt. A separate reviewer admitted the revision again (`PROTOCOL.json` SHA-256 41787d32…39a9); TAG and the allocation are unchanged. The revision rests only on properties of the development files; no model was fitted and no forecast error was computed before it.

## 5. Stage S2's second run, up to the gate

S2 ran once more under revision 1 ([S2-RECORD-RUN2.json](S2-RECORD-RUN2.json)). Every check before the sensitivity gate passed.

| Check (protocol section 14) | Result | Consequence |
|---|---|---|
| Integrity (R1) | 0 of 252 recordings dropped | All 42 people keep 6 recordings |
| C-code | One further code for the pupil, 0.0; median blink rate 6.79 per minute; median missing share 9.34% | The pupil is not treated as filled. The code 0.0 changes no sample, because values below 1 are already missing |
| C-interp | ECG, belt and pupil: not interpolated, checkable. People with filled stretches over 1% of valid samples: head x 7, head y 7, head z 9 (the bar is more than a fifth of 42, 8.4) | Head z counts as interpolated, so the head inputs leave block E. E is the pupil part; arms 3p and 3h are dropped |
| C-reach | Reaches: head x 0.451 s, head y 0.470 s, head z 0.482 s, pupil 0.291 s; ECG and belt not measurable. R = 0.48203 s | g = max(0.25 s, R + 0.10 s), rounded up to a multiple of 0.05 s: 0.60 s; t0 = 33.0 s |
| C-detect | 0 of 42 people with more than 2% of beats missed or extra. Detected beats lie a median 25.0 ms before the reference peaks (22.9 to 26.8 ms over people); the difference drifts a median −1.15 ms per minute over the 252 recordings | No repair; offset and drift reported, not corrected |
| C-length | 0 recordings off | The swapped twins and arm 7 stand |
| C-mask | M1: share 1.0 (42 people); M2: share 0.929 (39 people) | No warning and no return |
| Rows | M1: 128,723; M2: 94,801 | |
| Family (arm 3 on M2) | Ridge 58.829 ms (k = 10); small network 58.727 ms, 0.99827 of ridge's, where the rule needs 0.99 or below; sequence model 59.539 ms | Ridge |
| Causality test | 42 people, 200 rows each; largest input and forecast differences 0 | Passed |
| Export check and tests | Export difference 0.0 ms; tests OK | Passed |
| **Sensitivity gate** | **HL = 0.0032955, n = 42** | **Failed** |

**Development facts.** The record gives the belt's autocorrelation at a lag of 16 s as −0.0024, the median over the 252 recordings. Protocol sections 11 and 14 word it as the median over development people, which gives −0.0096 from each person's median and −0.0137 from each person's mean (the separate review). On M2, arm 3 (heart timing, belt and the pupil part) had a fold error of 58.829 ms and arm 2 had 58.826 ms. This is a fold error on development people, not an answer to P2.

**What the record does not hold.** On a stop at gate 1 the sealed `run.py` writes no fold tables, no per-person fold values and no fold errors other than those of the family choice. The per-person values and fold errors on this page come from the separate review's own fit, which reproduces the gate value to a relative 1.6 × 10^(−12), and from the investigators' code (section 6). There is no `FREEZE.json`: S2 stopped before the freeze.

**Fit times.** The record times all 721 fits: 650 ridge fold fits, 30 small-network fold fits, 15 sequence-model fold fits and 26 final ridge fits. 15 took more than twice their family's probe time in `TIMING-PROBE.json`: all 15 sequence-model fits of the family choice, at 2.001 to 2.169 times its 49.29 s. Protocol section 22's fit-time rule was therefore triggered; section 9 gives what was done.

## 6. The fault search

### 6.1 How it was run

- **What counted as a fault.** A bug in the code, a misreading of the data, or a rule applied against the protocol's own text. "The belt adds less than hoped" is not a fault. Each investigator was told both.
- **Who.** Three investigators worked separately: A compared the code with the protocol; B examined the belt signal and how breathing relates to the heart period; C wrote a new implementation of arms 1 and 2 from the protocol text alone. A synthesiser, separate from all three, checked their findings and recomputed the main numbers. Before them, the separate reviewer of the second run had rebuilt the reading, the checks, the rows and every ridge fit with code of their own.
- **When.** A from 10:22 to 10:29 UTC, B from 10:33 to 10:42, C from 10:45 to 10:57 and the synthesis from 11:01 to 11:08, as their command logs show.
- **Data.** The files of the 42 development people as received at D1, and nothing else: no file of any other person exists in the track's data, and no D2 folder exists. Nothing was fetched.
- **Rules.** Nothing was tuned to make the gate pass, and no gate was computed on a changed pipeline. Every variant in this section is descriptive. The sealed folder (public commit 39a6323) and the S2 records were not changed. No network was refitted.
- **Where the numbers come from.** Values marked "record" are in the published S2 records. All other values in this section come from the code and outputs of the separate review, the three investigators and the synthesiser, kept privately with the project's stage records; they are summary values of development people only.

### 6.2 The gate value, reproduced

| Computation | Code | HL of L on M1, n = 42 |
|---|---|---|
| S2's second run (record) | The sealed `run.py` | 0.0032955172830382 |
| The separate review | Own code from the protocol text, written after reading the sealed modules | 0.003295517283033 |
| Investigator A | Own ridge fits; every person's RMSE equals the sealed code's within 5.6 × 10^(−12) ms | 0.0032955172830325 |
| Investigator C | Own code from the protocol text alone, importing nothing from `run.py` or `pipeline/`; every person's L within 3.3 × 10^(−6) of the review's | 0.0032952780 |
| Investigator C, two detector details set as in the sealed code | As above; every person's L within 8.2 × 10^(−14) of the review's | 0.0032955172830395 |

The two details are how the forward-only Butterworth filters are run (as second-order sections or as one transfer function, which differ in rounding) and whether the parabola step is applied only where the parabola has a maximum. Protocol section 9 allows either reading; together they move HL by 2.4 × 10^(−7). Investigator B, as a variant, read the heart timing from the reference R peaks instead of detected beats, with code of B's own: HL 0.0029, L > 0 in 27 of 42.

### 6.3 The penalties

By protocol section 13, item 2, each arm takes the k with the lowest fold error. The separate review's fold errors (ms), which A and C reproduce:

| k | 0.1 | 1 | 10 | 100 | 1000 |
|---|---|---|---|---|---|
| Arm 1 | 60.208 | 60.207 | 60.198 | 60.198 | 61.255 |
| Arm 2 | 60.024 | 60.015 | 60.003 | 60.027 | 60.970 |

For arm 1, k = 100 (60.1976 ms) is 0.0005 ms below k = 10 (60.1981 ms), so arm 1 takes k = 100 and arm 2 takes k = 10. Over all 25 pairs of penalties for arms 1 and 2, HL runs from −0.0081 to 0.0168. With both penalties between 0.1 and 100 it is at most 0.0058. The largest value, 0.0168, needs arm 1 at k = 1000, its worst penalty, with arm 2 at k = 100. No reading of the penalty rule reaches T_ref.

### 6.4 The people behind HL

L > 0 in 28 of the 42 people, L ≥ T_ref in 5 and L ≤ −T_ref in 4. The median L is 0.00324, the mean 0.00121, and L runs from −0.0737 to 0.0351. HL moves one for one with an amount added to every person's L, so every person would need 0.0169 more for the gate to pass. If people are raised to an extreme gain one at a time, starting from the lowest L, the gate is reached only when 11 people have been raised.

**Other horizons** (descriptive; the separate review's fold errors of arms 1 and 2 on each mask, each arm at its own chosen penalty):

| Mask and horizon | People | Arm 1 (ms) | Arm 2 (ms) | Arm 2 lower by |
|---|---|---|---|---|
| M1, 2 s (the gate's rows) | 42 | 60.198 | 60.003 | 0.32% |
| M2(1 s) | 39 | 55.962 | 55.501 | 0.82% |
| M2, 2 s | 39 | 58.998 | 58.826 | 0.29% |
| M2(4 s) | 39 | 61.776 | 61.481 | 0.48% |
| M2(8 s) | 39 | 63.073 | 62.688 | 0.61% |

### 6.5 Investigator A: the code against the protocol

- **The belt window, on invented data.** With impulses at 2,640 positions around the read end E, the 34 belt numbers equal protocol section 9's windows at every position. An impulse at E − 2,048, just outside the 16 s window, leaves all 34 numbers at zero.
- **No later sample, on a development recording.** Changing every raw belt sample after E, or only sample E + 1, moves none of the 34 numbers. Changing sample E moves exactly the three that should move: the last bin, the SD and the mean absolute difference.
- **The read end.** E = floor((t − g) × 128) at all 4,408 read times tested, for g = 0.25, 0.40 and 0.60 s; t0 = 33.0 s at g = 0.60 s, as protocol section 9 gives.
- **The rows and the target.** 128,723 rows on M1, all on the 0.5 s grid. In every row the target is the reference interval that contains t + 2 s. That interval starts after t in every row (at least 0.72 s after, median 1.59 s) and at least 1.32 s after the read end. No beat confirmed after E is used, and the belt has no non-finite or exactly zero sample in these rows.
- **Recomputed inputs.** A's own block B equals the sealed code's within 3.4 × 10^(−11) (relative 1.1 × 10^(−8)), and block H within 1.3 × 10^(−13). The targets are identical.
- **The arms.** Arms 1 and 2 use the same rows, folds and fitting code; whole people are held out, and every row is forecast once.
- **The guard gap.** Protocol section 14 says "R is the largest reach found" and sets g = max(0.25 s, R + 0.10 s), rounded up to a multiple of 0.05 s. The largest reach was head z's 0.482 s (record), so g = 0.60 s. C-interp's consequence for the head removes only the head inputs from block E; neither that rule nor the reach rule limits R to the streams that stay in E. The code follows the text. With the pupil's reach alone (0.291 s), g would be 0.40 s, where investigator C finds a lower value for arm 2 (section 6.7).
- **One corner case.** In C-reach a sample of a gap can enter 1 of the 64 baseline second differences. This can change a reach estimate, never a forecast.
- **The belt's sign against the heart period.** The median correlation between the belt and the heart period 0.375 s later is −0.469. 242 of the 252 recordings have that sign, and 40 of the 42 people have it in most of their recordings. The two exceptions are experiment 4's sub-39 (section 8) and sub-43.

### 6.6 Investigator B and the synthesiser: the belt signal

- **Which signal.** The belt's sidecar names the column `rawRespiration`, "raw respiration signal - tension on a belt worn around the chest of the subject", in mV. The belt's spectrum peaks at a median 0.28 Hz, and a median 95.3% of its power lies between 0.05 and 1 Hz. Breaths last a median 3.34 s (coefficient of variation 0.21); per recording, 60 divided by the median breath length runs from 8.2 to 24.7 breaths a minute.
- **Clock.** Averaged on the reference R peaks, the belt carries a small cardiac pulse whose group median peaks 0.117 s after the R peak (the synthesiser); 243 of the 252 recordings have the group's sign there. A pulse at a fixed delay is consistent with the data descriptor's statement that the belt and the ECG share the amplifier's clock.
- **Clipping and held values.** In each of the 252 recordings the belt's largest and smallest values each occur once, and no two consecutive samples are equal.
- **Units.** The sidecars give mV for the ECG and the belt. The ECG's R waves measure a median 1,271 file units (405 to 2,643 over recordings; the synthesiser), which fits µV, not mV. The belt, recorded through the same amplifier, may be in the same unit. No input depends on the unit: the belt is divided by its own SD, and the detector's thresholds are relative.
- **The filter's delay.** The protocol's forward-only belt band-pass delays a 0.28 Hz breath by 0.086 s.
- **Breathing and the heart period** (medians over the 42 people). Coherence between the belt and the heart period at the belt's peak frequency: 0.82. Gain: 20.5 ms of heart period per belt SD. The part of the heart period that a two-sided linear filter of the belt explains (the breathing-locked part, fitted leave one recording out) has an SD of 22.9 ms, against 55.4 ms for the heart period within a recording.
- **Breathing 2.6 s ahead.** From block B ending at t − 0.60 s, a person's own linear fit, scored on a recording left out of the fit, explains a median 19.8% of the variance of the zero-phase band-passed belt at t + 2 s (R² = 0.198).

B's per-person models (section 7) read the heart timing from the reference R peaks.

### 6.7 Investigator C: a separate implementation

- **Independence.** C's code imports nothing from `run.py` or `pipeline/`. Its target is HP(t + 2 s) − I1, and its forecast is I1 plus the model's output, as protocol section 9 says.
- **Same rows, folds, penalties and value.** C gets the same 128,723 rows and folds, k = 100 for arm 1 (60.198 ms) and k = 10 for arm 2 (60.003 ms), the values of section 6.2, and a mean RMSE of 71.53 ms for arm 0.
- **Other forms of the belt** (descriptive; pooled ridge over the 42 people, g = 0.60 s, each added to block H):

  | Belt inputs added to H | HL | L > 0 |
  |---|---|---|
  | Arm 2: the 34 numbers of block B | 0.0033 | 28 of 42 |
  | Raw or filtered belt samples at a few lags | −0.0010 to −0.0002 | 18 to 21 of 42 |
  | The 32 bins of the last 8 s alone | −0.0002 | 20 of 42 |
  | The 16 s SD and the mean absolute difference alone | 0.0033 | 27 of 42 |

  In the pooled model, all of arm 2's gain comes from the two slow numbers, which reflect how strongly and how fast the person breathes over 16 s; the bins of the last 8 s add nothing.
- **A smaller guard gap.** At g = 0.40 s, arm 2's HL is 0.0023, lower than at 0.60 s.

### 6.8 Points found that are not faults

1. **Experiment 4, sub-39's belt has the opposite sign in the released files.** Protocol section 6 fixes the belt as released, with the authors' sign, and the code applies none of its own. This is a property of the data; section 8 gives the evidence and its effect.
2. **Protocol section 22's fit-time rule was triggered and its step was not taken.** `run.py` records the times, as revision 1 requires; the halving is the lead's step, so the code has no fault. Section 9.
3. **The family choice was applied as written** (protocol section 13, item 1): the small network reached 0.99827 of ridge's fold error and the rule needs 0.99 or below (58.241 ms); the sequence model reached 1.0121 of ridge's (record). The small network's code follows protocol section 12: two hidden layers of 64 ReLU units; Adam with learning rate 0.001 and the L2 penalty added to the gradient for weights only; batch 512; 4,000 updates; inputs and target standardised by their person-weighted mean and SD; batches that draw a person with equal chance; the mean of three seeds.
4. **Units.** The ECG's values fit µV while the sidecars say mV (section 6.6). No input changes.
5. **The belt's autocorrelation at 16 s** is taken over recordings in the record and over people in the protocol's words (section 5 of this page). All values are near 0, and none enters the gate.
6. **The stop record is incomplete for a fault search.** It holds no per-person fold values (section 5). The search used the review's own fit and the investigators' code instead.

## 7. Why the belt adds little at a 2 s horizon

These analyses come from the fault search, on development people only, and were made after the gate result. They describe the outcome; they do not test it. Investigator B's models read the heart timing from the reference R peaks.

- **Breathing does change the heart period in these people.** The coherence between the belt and the heart period at the breathing peak is a median 0.82, and the breathing-locked part of the heart period has an SD of 22.9 ms, against 55.4 ms for the heart period within a recording (section 6.6).
- **The forecast must reach 2.6 s past the last belt sample it may read.** Inputs end at t − 0.60 s, and the target interval contains t + 2 s. A median breath lasts 3.34 s, so 2.6 s is about 0.78 of a breath.
- **The belt's past predicts the breathing at t + 2 s poorly.** Per person, block B explains a median 19.8% of the variance of the band-passed belt at t + 2 s.
- **The breathing-locked part is a small share of the error that remains.** Per person, the breathing-locked part correlates with the error of a heart-only linear forecast at a median 0.33, so it accounts for about a tenth (0.33² ≈ 0.11) of that error's variance.
- **Even the belt around the target time lowers the error by only a few per cent.** This input uses later samples and could never be allowed. With the zero-phase belt at seven times from 1 s before to 1 s after t + 2 s added to block H in the pooled ridge, HL is 0.0369 (a 3.6% lower error; L > 0 in 35 of 42) and the mean RMSE 58.384 ms against arm 1's 60.198 ms (investigator C); with per-person models given the zero-phase belt from t − g to t + 3 s, HL is 0.056 to 0.071 over B's three penalties.
- **The heart's own recent beats carry little of the breathing-locked part.** In per-person linear fits scored on a recording left out of each fit, block H predicts a median 7% of the variance of the breathing-locked part at t + 2 s, and H with the belt's past 26%.
- **Within a person the belt's past helps a little; pooled over people, only its slow numbers do.** People breathe at different rates and phases. Per-person models fitted on a person's other recordings: HL 0.0102 with each model's penalty chosen by its own fold error (B; L > 0 in 28 of 42, L ≥ T_ref in 13; mean RMSE 55.32 ms without the belt and 54.87 ms with it); 0.0090 and 0.0131 at k = 10 and k = 100 (C). B's per-person gain hardly changes with g: 0.0080, 0.0084 and 0.0091 at g = 0.60, 0.40 and 0.25 s (one fixed small penalty). Within a person the 32 bins alone give 0.0117 and 0.0130 (C, k = 10 and 100) and the two slow numbers alone −0.0040 and −0.0015; pooled over people the 32 bins give −0.0002 and the slow numbers 0.0033 (section 6.7).

Taken together: breathing moves the heart period within each breath, but at a 2 s horizon with inputs ending 0.60 s earlier, the belt's past says little about the breathing at the target time, the breathing-locked part is about a tenth of the error a heart-only forecast leaves, and a model pooled over people can use only the belt's slow numbers. The sealed method found a 0.33% lower error.

## 8. Data note: experiment 4, sub-39's belt is inverted

In the released files, the belt of experiment 4's sub-39 has the opposite sign to the group's in all six of the person's recordings. Three markers agree (the synthesiser's check; investigators A and C found the same sign in the belt's correlation with the heart period):

- **The cardiac pulse in the belt is inverted.** Its shape correlates with the group's pulse at −0.86 to −0.97. 243 of the 252 recordings have the group's sign; no other person has the opposite sign in all six recordings, and sub-43 has it in 3 of 6.
- **The breaths have the inverse shape.** In each of the six recordings the median breath rises for 0.67 to 0.72 of its length. Over all recordings the median is 0.43 (5th to 95th percentile 0.36 to 0.54), and 223 of 252 are below 0.5, as for a belt that rises during the shorter inspiration. Sub-40 and sub-43 of experiment 4 sit just above 0.5 in all six of their recordings (0.51 to 0.59); sub-39 lies well beyond the 95th percentile.
- **The belt moves with the heart period instead of against it.** Their correlation at lag 0 is +0.47 to +0.58, against a group median of −0.49.

Investigator B read sub-39 as slow breathing (0.156 Hz) rather than an inversion. The synthesiser's pulse and breath-shape markers, which a phase lag cannot imitate, settle it as an inversion.

**Why it stands.** Protocol section 6 fixes, before any data, that the belt is used as released, with the sign the authors set by their own polarity correction; the code applies no sign of its own. Choosing a sign rule for one person now would be a rule chosen after the gate result. The person was used as released.

**Why it cannot change the outcome.** Sub-39's own L is −0.0028. Leaving the person out gives HL 0.0037; reversing the sign of the person's L gives 0.0036; setting the person's L to an extreme gain gives 0.0042, and sub-39 and sub-43 together 0.0044; flipping sub-39's belt wherever it enters, in fitting and in scoring, gives 0.0049, the largest of these. All are far below 0.0202. The note is reported so that the dataset's authors can be told.

## 9. The fit-time rule of protocol section 22: open and bounded

**The rule.** If a fit at S2 takes more than twice its probe time, that family's updates are halved once for every fit of the family, as a numbered deviation; if still over, the family leaves the choice (protocol section 22). Revision 1's R4 made `run.py` record each fit's time so that the rule can be judged from the record.

**What happened.** All 15 sequence-model fits (arm 3 on M2, five folds and three seeds, fitted only for the family choice) took 2.001 to 2.169 times the probe time of 49.29 s; no ridge fit (at most 1.702 times) and no small-network fit (at most 1.694 times) did (record). The likely cause is load: other work ran on CPUs 24 to 31, which share physical cores with CPUs 8 to 15, throughout the stage, while the probe had run one process on one CPU (the separate review). The rule does not depend on the cause.

**What was not done.** The sequence model was not refitted with 1,500 updates instead of 3,000, and the family choice was not made again. [DEVIATIONS.md](DEVIATIONS.md), entry 2, records this.

**The bound.** The gate compares arms 1 and 2 of the chosen family, so the rule can reach the outcome only through the family choice.

- At its full 3,000 updates the sequence model's fold error for arm 3 on M2 was 59.539 ms, 1.0121 times ridge's 58.829 ms.
- To replace ridge it would need 58.241 ms or less (0.99 times ridge's) with half the updates: 2.2% lower than it reached with twice as many.
- Only then would the gate be computed again, with the sequence model's arms 1 and 2 on M1, and it would pass only if their HL reached 0.0202. The ridge arms gave 0.0033. No sequence-model fit of arms 1 or 2 exists, so this second step has no recorded value.

The refit was not run, so the bound rests on the recorded numbers, not on a measurement.

## 10. What this shows, and what it does not

**It shows:**

- With inputs ending 0.60 s before the forecast, the sealed method, a ridge model pooled over people, did not find a 2% gain from the chest belt at a 2 s horizon in the 42 development people: the typical gain was 0.33% (HL 0.0033 against 0.0202).
- The method does what the protocol says, on every point the search covered, and separate code reproduced its gate value.
- The shortfall is large: every person's L would need 0.0169 more.

**It does not show:**

- That breathing does not affect the heart period. In these people it does (coherence 0.82; section 7).
- That the belt adds nothing. It lowered the error for 28 of 42 people, by at least 2% for 5.
- Anything about the test, transfer-test or reserve people, who were never fetched, or about the eye tracker (P2) or transfer (S1), which were not answered.
- Anything about people in general, a verdict at other horizons, or what other models or guard gaps would give.

The fold values come from the same development people whose folds chose the family and the penalties, so if anything they are optimistic. "Pipeline not sensitive" is not a held-out result.

## 11. The 102 people who were never fetched

No file of a test, transfer-test or reserve person was fetched (`MEMBERS-D1.json` lists only the development people's members and the 4 root members). Stage D2, planned at 1,267 requests for 1,258 member ranges (`ALLOCATION.json`), never ran.

| Group | Experiment 2 | Experiment 3 | Experiment 4 | Experiment 5 | Total |
|---|---|---|---|---|---|
| Test | – | – | 14 | 16 | 30 |
| Transfer test | 12 | 12 | – | – | 24 |
| Reserve | 16 | 14 | 8 | 10 | 48 |
| **All** | 28 | 26 | 22 | 26 | **102** |

None of them will be fetched under protocol version 1. They stay available to a later protocol with its own question, admitted and sealed before any of their files is fetched. The 42 development people have now also been used for the fault search, so any method this page suggests is exploratory on them, and its test needs people it has never seen.

## 12. Limits

- **Development people only.** Every result on this page is a fold value or a description on the 42 development people, who also chose the family and the penalties.
- **One release, one laboratory.** Seated adults aged 18 to 57, many of them students, not screened for health conditions, watching educational videos at one college, recorded with one amplifier and one eye tracker.
- **The threshold is a judgement.** The 2% bar was fixed before any data as the smallest gain that counts.
- **The guard gap.** g = 0.60 s came from the head's reach, although the head later left block E. This follows the text; a smaller g gave a lower value (0.0023 at 0.40 s).
- **What the search covered.** The fault search covered the points of section 6. A fault outside them cannot be excluded.
- **The fit-time rule is open.** Its bound rests on recorded numbers, not on a refit (section 9).
- **Sub-39** was used as released, with an inverted belt (section 8).
- **Units.** The ECG's values fit µV, while the sidecars and the protocol's terms say mV; no input depends on the unit.
- **The explanations of section 7** are descriptive, made after the gate result, and partly use the reference R peaks and inputs that no forecast may use.
- **The belt** is chest-wall movement in voltage, not airflow or lung volume.

## 13. Files and records

**Added to this folder with this outcome.**

| File | What it is | SHA-256 |
|---|---|---|
| `OUTCOME-V1.md` | This page | – |
| [OUTCOME-V1-SIMPLE.md](OUTCOME-V1-SIMPLE.md) | The Simple edition | – |
| [S2-RECORD-RUN1.json](S2-RECORD-RUN1.json) | S2's first run, stopped before any fit, byte for byte | 5826f099c80ee9a0f35b0d2810d2941a37a1b622f77c995f3ff07d3fde4c032a |
| [S2-RECORD-RUN2.json](S2-RECORD-RUN2.json) | S2's second run, stopped at the sensitivity gate, byte for byte | 9a0970996a30291ed95e2c348df487fffef01b89fc471df5574b796d3351fde4 |
| [MEMBERS-D1.json](MEMBERS-D1.json) | The SHA-256 of every member received at D1, byte for byte | b52e3baa9204ef67eea0945ae8d653a88be5058948d7f78ae8d33289e1a71cec |
| [DEVIATIONS.md](DEVIATIONS.md) | Entry 2 added (the fit-time rule) | – |

The records hold summary numbers under the dataset's experiment and subject labels (for example "4/39"), and no sample, waveform or participant table, as protocol section 24 allows.

**Already in this folder.** From seal C0, as changed by revision 1: the protocol in three files, the fetch plan and its script, the downloader, the allocation script, the code and its tests, the timing probe and its record, and [NOTICE.md](NOTICE.md). From seal C1: [ALLOCATION.json](ALLOCATION.json).

**Never made.** `FREEZE.json`, weights, fold tables, `TEMPLATE.json`, `MEMBERS-D2.json`, `QUALITY-REPORT.json`, `SCORE-LOCK.json` and `results.json`. The stages that would make them come after the gate.

**Kept privately, outside the repository.** The 42 development people's downloaded files; D1's request log (SHA-256 74bdb3e3ef18304cf97f8f3a5811eea067e58ab681ebd50545ce663887b2f28b) and fetch state (SHA-256 3709ea577dded1103507034fa21680e868a4104e4f48f6c628a7e9c6302ddd99); the stage command logs; the separate checks and reviews; the fault search's code and outputs; and the lead's dated decisions.

## 14. Data credit

Every number on this page was computed from recordings of **The Brain, Body, and Behavior Dataset (BBBD): Multimodal Recordings during Educational Videos**, version 1.2, by Jens Madsen, Nikhil Kuppa and Lucas C. Parra, recorded at the City College of New York and published on Zenodo under the Creative Commons Attribution 4.0 International licence ([dataset](https://doi.org/10.5281/zenodo.24024314); [data descriptor](https://doi.org/10.1038/s41597-026-07215-1)). [NOTICE.md](NOTICE.md) gives the full credit, the licence and our changes. The records published here derive from the dataset and keep its attribution. The project's own code is under the repository's CC0 1.0 dedication.

## 15. Sources

- **[S2-RECORD-RUN2.json](S2-RECORD-RUN2.json)**: the gate value, every check of section 5, the family's fold errors, the fit times and the belt's autocorrelation over recordings.
- **[S2-RECORD-RUN1.json](S2-RECORD-RUN1.json)**: the first run's dropped recordings, C-code, C-interp and stop message.
- **[PROTOCOL.md](PROTOCOL.md)**, as revised by revision 1: the question, the data, the inputs, the target, the fitting, the gate and the stop rules (sections 1, 2, 6, 9, 12 to 15, 22 and 25).
- **[ALLOCATION.json](ALLOCATION.json)**: the groups, the folds and the planned requests, ranges and bytes of D1 and D2.
- **[MEMBERS-D1.json](MEMBERS-D1.json)**: the 2,272 members received and the 803 requests to the data host.
- **[DEVIATIONS.md](DEVIATIONS.md)** and **[TIMING-PROBE.json](TIMING-PROBE.json)**: revision 1, the fit-time rule and the probe times.
- **The public main branch's history**: the commit times of 0295eb2, 8e72901 and 39a6323.
- **Records kept privately**: the run logs of stage A, D1 and S2; the separate check of D1; the separate reviews of both S2 runs; the outputs and command logs of investigators A, B and C and of the synthesiser; and the lead's dated decisions. They give the other times of section 3 and the per-person, penalty, horizon, belt and breathing values of sections 4 to 9, each named on this page by who computed it.
- **Computed on this page from those values**: exp(−HL), 1 − exp(−HL), the 0.78 of a breath, the 0.11, the 2.2% and the 3.6%.
