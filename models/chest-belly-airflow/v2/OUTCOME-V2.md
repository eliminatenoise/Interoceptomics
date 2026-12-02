# Chest and belly tape measures and device airflow: outcome of protocol version 2

Technical edition, 3 December 2026. [Simple edition](OUTCOME-V2-SIMPLE.md) · [Results](results.json) · [Per-person errors](ERRORS-PER-PERSON.json) · [Quality report](QUALITY-REPORT.json) · [Score lock](SCORE-LOCK.json) · [Deviations](DEVIATIONS.md) · [Protocol](PROTOCOL-V2.md) · [Machine-readable protocol](PROTOCOL-V2.json) · [Outcome of version 1](../OUTCOME.md) · [Data credit](NOTICE.md)

## 1. The result under both rules, and the change of question

Version 2's rule and version 1's own rule agree: the main question reads Supported under both, and the question about the present breath reads Supported under both. **V1 under version 2's rule: Supported.** The model fitted on other people beat two fixed gains by at least the 10% that counts, and the test found a difference. For the typical seated adult like these, on this device, the model had an estimated 35% lower error than two fixed gains (95% interval 20% lower to 45% lower); it helped 22 of 29 people, was at least 11% worse for 4, and was worse than answering zero for 3. **Version 1's statistic under version 1's rule: Supported.** Under version 1's own rule, the model beat two fixed gains: the average improvement was at least 10%, the test found a difference, and the model helped at least two thirds of the people. Averaged over 28 people with at least 15,000 usable rows, the model's error was 24% lower than that of two fixed gains (95% interval 11% lower to 35% lower); it helped 21 of them, and version 1's rule needs 19.

**The change of question, and its effect.** The two rules do not ask the same question, and version 2's question was chosen late. Section 1 of the protocol states this in the words that follow, with its two tables. The section numbers inside these words are the protocol's.

Version 1's V1 asks whether the mean over people of the relative improvement, d = 1 − E(M\*)/E(R1), is at least 0.10. Version 2's V1 asks whether the typical person's error is at least 10% lower: whether the pseudo-median of L = ln(E(R1)/E(M\*)) is at least T1 = ln(1/0.9). These are different quantities, and the second was chosen after version 1's fitting results had been seen. The numbers 10% for V1 and 30% for V2 are kept, but they now apply to the typical person's error ratio, not to the mean relative improvement, so they are not the thresholds of version 1. On the fitting people's fold values the two quantities differ by about a factor of two:

| Fold values of the fitting people | Mean relative improvement, mean d (version 1's quantity) | Typical person's lower error, 1 − exp(−θ) (version 2's quantity) |
|---|---|---|
| The 41 with at least 15,000 common rows, whom version 1 would score | 12% (0.117) | 24% (θ = 0.271) |
| The 46 with at least 3,000 common rows, whom version 2 scores | 14% (0.140) | 26% (θ = 0.295) |

On the same fold values, with no shift, each complete rule gives Supported with this chance (32 test people drawn from the fold values as in section 13; Holm with V2 left out, which can only lower each chance):

| Rule applied to the fitting people's fold values | P(Supported) |
|---|---|
| Version 1's own V1 rule (version 1, sections 10 and 15): at least 15,000 common rows, so that the number of assessable test people is Binomial(32, 41/48) and below 26 with chance 0.18; mean d ≥ 0.10; version 1's sign-flip p < 0.05; d > 0 in two thirds of the people, rounded up | 0.27 |
| The same rule on the 46 people with at least 3,000 common rows | 0.43 |
| Version 2's rule (sections 5 to 9), on the 46 | 0.86 |

Most of the step from 0.27 to 0.86 therefore comes from the redesign, not from new evidence: a model that does much worse for two people pulls the mean relative improvement down, but hardly moves the typical person. The detectable effects of the two versions measure different quantities, version 1's 0.283 on the scale of mean d and version 2's (section 13) on the scale of the typical person's log error ratio, and they are not compared here as if on one scale. So that a reader can see what version 1's own rule says, version 1's statistic is computed on the test people and reported beside version 2's verdict, with its own label under version 1's rule and with equal prominence, and both editions of the outcome restate this change of question and its effect (section 9).

Here the protocol's words end. The Simple edition gives the same disclosure in the protocol's fixed sentence, which puts the two chances as about 27 and about 86 times in 100.

**Each rule in numbers.** Both rules were fixed and public before any test person's file was fetched. Sections 5 and 7 give each in full.

| | V1 under version 2's rule | Version 1's statistic under version 1's rule |
|---|---|---|
| Label | Supported | Supported |
| What is estimated | The typical person's log error ratio: the Hodges-Lehmann estimate (HL) of L = ln(E(R1)/E(M\*)) | The mean over people of d = 1 − E(M\*)/E(R1) |
| People scored | 29, each with at least 3,000 common rows | 28, each with at least 15,000 common rows |
| Estimate | HL = 0.4358, a typical error ratio of 0.6468: 35.3% lower error | Mean d = 0.2374: on average 23.7% lower error |
| 95% interval | 0.2292 to 0.5905 (exact Walsh interval), as lower error 20.5% to 44.6% | 0.1101 to 0.3493 (version 1's bootstrap within cells) |
| Threshold | T1 = ln(1/0.9) = 0.1054, which is 10% lower error | 0.10 |
| Test | Exact Wilcoxon signed-rank test: p = 0.00027, Holm-adjusted 0.00027 | Version 1's sign-flip test: p = 0.0061, Holm-adjusted 0.0061 |
| People helped | 22 of 29; the rule needs 20 | 21 of 28; the rule needs 19 |

## 2. What the labels mean, and what stands beside them

**The label of the results.** `results.json` carries this label, which stage S4 copied from `FREEZE.json` and did not write itself: "held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1".

**What Supported means for V1.** The protocol fixed the meaning in advance (its section 9): for seated adults like these, on this device, the typical person's error with the frozen model is estimated at least 10% below that of two fixed gains, the test finds a difference, and the model helps at least two thirds of them. It is not "at least 10% with 95% confidence".

**The whole interval.** Whether the whole interval lies above the threshold is not part of the label. The protocol has it reported beside the label, and here it does lie above: the lower end of V1's interval is 0.2292 and T1 is 0.1054. As lower error, the lower end is 20.5% against the threshold of 10%.

**Holm's adjustment.** Each rule adjusts its two p-values, for V1 and V2, by Holm's method. The smaller p-value is doubled; the larger keeps its value unless the doubled one is greater. Under version 2's rule V2 has the smaller p-value, so V1's stays at 0.00027. Under version 1's rule the same holds, and V1's stays at 0.0061.

**V2 under version 2's rule: Supported.** Its meaning, as the protocol fixed it: the skill comes from the present breath; the model's typical error is estimated at least 30% below that of the same model fed tape readings 4.0 s old. In numbers: the typical person's error with M\* is 52.5% below that of C-stale (HL = 0.7448; 95% interval, as lower error, 44.3% to 58.7%), and M\* had the lower error for 27 of 29 people. The whole interval lies above the threshold: its lower end is 0.5846 and T2 is 0.3567. Under version 1's rule the second question also reads Supported (mean d = 0.4491, interval 0.3607 to 0.5254, d > 0 for 26 of 28 people). Sections 6 and 7 give the details.

**The rows that stand beside V1 (protocol, section 10).** These carry no label, and the protocol gives them the same prominence as the verdict.

Counts. Each interval is an exact Clopper-Pearson 95% interval for the share.

| Count | People | Share | 95% interval of the share | Subjects |
|---|---|---|---|---|
| Helped: L > 0 | 22 of 29 | 75.9% | 56.5% to 89.7% | All but 7, 48, 50, 65, 67, 70 and 75 |
| At least 11% worse: L ≤ −T1, that is E(M\*) ≥ 1.111 × E(R1) | 4 of 29 | 13.8% | 3.9% to 31.7% | 7, 50, 65 and 67 |
| Worse than answering zero: E(M\*) > E(R0) | 3 of 29 | 10.3% | 2.2% to 27.4% | 7, 50 and 65 |

So the model had the higher error for 7 of the 29 people. For subjects 70 and 75 the two errors are close (L = −0.0098 and −0.0450).

Errors. The mean and the median, over the 29 assessable people, of each person's error. U1 was available for all 29; it was "not available" for 0. The intervals are those of row J6 (section 8).

| Arm | People | Mean error (L/s) | Median error (L/s) | 95% interval of the mean (L/s) |
|---|---|---|---|---|
| R0 | 29 | 0.498 | 0.539 | 0.437 to 0.557 |
| R1 | 29 | 0.322 | 0.309 | 0.289 to 0.357 |
| M\* | 29 | 0.219 | 0.192 | 0.196 to 0.244 |
| C-stale | 29 | 0.441 | 0.438 | 0.401 to 0.480 |
| U1 | 29 | 0.341 | 0.349 | 0.304 to 0.375 |

Size in L/s. The HL of E(R1) − E(M\*) is 0.110 L/s, with the exact Walsh interval 0.058 to 0.156 L/s (k = 127).

**The flags.** Neither flag is raised (section 9). Flags never change a label.

**Three more facts to read with the labels.**

- Three of the 32 test people could not be scored: subjects 22, 27 and 28 (section 10). The verdicts rest on 29 people.
- None of the 5 people with small airflow swings was helped (row J5, section 8).
- The chance of Supported on the fitting people's values was 0.86 under version 2's rule against 0.27 under version 1's, as the tables of section 1 say.

## 3. What was tested, and on whom

**The question.** The protocol (section 3) asks about a seated adult of this dataset whom no model has seen, with no calibration on that person. V1: is the typical person's error with the frozen model M\* at least 10% below the error with two fixed gains, R1? V2: does M\*'s skill come from the present breath? V2 compares M\* with C-stale, the same model fed tape readings 4.0 s older, with a threshold of 30%. The reason for V2, as the protocol's Simple edition gives it: breathing is regular, so a model fed old readings can still follow its rhythm, and if the old readings did almost as well, the model's skill might be rhythm alone.

**What the answer may claim.** The answer is only for people like these, on this device. A tape reads circumference, not airflow or lung volume. The target is the device's airflow at the face mask, leak included. The estimate is for the same moment, not a forecast. U1 is not an upper reference. Nothing here is a medical device or a diagnosis.

**The data.** The 80 adults of the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, on PhysioNet (CC BY 4.0). Each sat upright with a full-face mask for one recording, nominally 1,200 s long, while a CPAP machine raised the mask pressure in steps. Two tape measures gave the circumference of the chest and of the belly in mm. The device between machine and mask gave the airflow, which the dataset authors' formula works out from the pressure drops in the device's two limbs. The file holds about 100 rows a second. Version 1's allocation made 48 fitting people and 32 test people, 4 test people in each of eight cells of sex and group. No file of a test person had been fetched before seal C0v2.

**The arms.** Every arm was frozen before seal C0v2. Version 2 fitted no network.

| Arm | What it is | Role |
|---|---|---|
| M\* | Version 1's sequence network A3 (five causal convolutions over the tape steps of the last 5.0 s, joined with the level and size blocks; 5,825 weights). The size block holds each tape's mean length over rows 1 to 500, height, weight, sex, chest depth and chest width; no airflow value is an input. M\* is the mean of the outputs of its three final fits, seeds 20261128 to 20261130, fitted on the 41 fitting people with at least 15,000 common rows | Carries V1 and V2 |
| R1 | Two fixed gains, 0.7318526045166256 L/s per mm (chest) and 0.25301913976066076 L/s per mm (belly), applied to each tape's change over 20 rows. Version 1's final least-squares fit on the same 41 people | Baseline of V1 |
| C-stale | M\* with every tape input 4.0 s older | Comparator of V2 |
| R0 | Always 0 L/s | Floor |
| A1, A2, R1d, C-nosize, chest-only, belly-only | Version 1's other final fits. R1d has the delay 0 and so equals R1 | Descriptive |
| U1 | Two gains and an offset fitted on the test person's own rows 1 to 6,000, before any mask pressure. Not an upper reference: it is calibrated without mask pressure and applied under it | Descriptive, and the pipeline-doubt flag |
| C-swap | The frozen M\* fed another test person's complete input: the next test person in key order in the same cell, wrapping round | The schedule-leak flag |

**The error.** The error E of an arm for one person is the mean absolute error over that person's common rows, in L/s, against the primary target. The primary target is the device's airflow averaged over the last 20 rows, relative to its own running mean. The issue rows are every 4th row from 9,000 to 100,000, which makes 22,751 for each person. The common rows are the issue rows that pass all four common-row rules of version 1's section 10 (section 10 below lists them).

**Who is assessable.** A person with at least 3,000 common rows, files that pass the checks before use, and errors of R1, M\* and C-stale that are finite and above zero. A verdict needs at least 26 assessable people of the 32.

**The statistic.** For V1, each person has L = ln(E(R1)/E(M\*)); positive values favour M\*. HL is the median of the Walsh averages of L. The test is the exact Wilcoxon signed-rank test, two-sided, and the interval is the exact Walsh interval. No random number is used in either. T1 = ln(1/0.9) = 0.10536. V2 takes the same steps on L2 = ln(E(C-stale)/E(M\*)), with T2 = ln(1/0.7) = 0.35667. The labels are tried in the order Supported, Harmed, Practically no change, Inconclusive, after Not assessable. Supported needs HL at or above the threshold, a Holm-adjusted p below 0.05, and a value above 0 for at least two thirds of the assessable people, rounded up. For V1 the protocol declared Practically no change out of reach in advance.

## 4. What was done, in order

**Times and dates.** Times on this page are in UTC, as the records are stamped. In UTC every step below took place on 2 December 2026. Dates in the text are local (UTC+11): the heading of this page says 3 December 2026, and the protocol's dates are local too. The deviations page gives its dates and times in UTC: its "2 December 2026" is the UTC date of events that fell on 3 December in local time.

| Step | When (UTC, 2 December 2026) | What happened |
|---|---|---|
| Seal C0v2 | Freeze written 15:32:11; commit made 15:32:57 | Commit c87211e on the public main branch added this folder: the protocol in three files, the allocation, the downloader, the code and its tests, the frozen weights, the planning values, and `FREEZE.json` with the lead's four answers and the label of the results. |
| Fetch D2 | 15:38:23 to 15:46:45, then 15:48:56 to 15:51:00 | The 64 files of the 32 test people, in two runs of the sealed downloader (deviation 1, section 12). All 64 files are present, 530,384,910 bytes together, and each equals its SHA-256 in `ALLOCATION.json` and in `pins/SHA256SUMS.txt`. |
| Stage S3 | 15:58:54 to 17:02:05 | The checks before use; the quality report, written and hashed before any estimate; the causality test; the estimates of every arm, kept privately. No error was computed. |
| Separate check | Record written 17:17:02 | A separate check recomputed the request counts from the log, the SHA-256 of all 64 files, every field of the quality report with code of its own, and every hash in the score lock. All were equal. |
| Seal C3v2 | Commits made by 17:20:13; seen at the tip of the public main branch at 17:22:15 | `QUALITY-REPORT.json`, `SCORE-LOCK.json` and deviation 1, at commit 669dec3. That commit merges the seal's three commits (012cfad, deviation 1; 077666e, the quality report and the score lock; ed5e193, the wording of deviation 1) with the main branch as it had moved on (174f167, eleven files outside this track's folder). |
| Stage S4 | 17:24:57 to 17:25:01 | Run once. S4 asked the public repository for the tip of its main branch and found seal C3v2 there. It checked `FREEZE.json` and every estimate file against the score lock, then wrote `results.json` and `ERRORS-PER-PERSON.json`. |
| Replay | Record saved at about 17:35 | A separate replay with code of its own agreed with every error, label and flag (section 13). |

**Run once.** `results.json` was written once. It has not been edited, issued again or made again; the copy in this folder is that file, byte for byte (section 15 gives its SHA-256). No statistic, threshold, subset or model outside the protocol's rows was tried on the test people.

**No earlier output.** Before the run the operator searched for an earlier S4 output on the test people and found none. The search did find two files named `results.json` from a reviewer's rehearsal of S4 on invented subjects, numbered 101 to 132. They were written at 08:09, more than seven hours before the first request for a test person's file, and they name other score locks and freezes. They are not results of this study.

**The machine.** S4 ran on CPUs 8 to 15 with 8 threads and no GPU, with Python 3.14.8 and NumPy 2.5.5, the versions the freeze records. The folder it read was the public main branch at commit 669dec3, with no uncommitted change.

**Requests.** No request went to the data host after the fetch. The stages and checks made these requests to the code host, which holds no data: at stage S4, S4's own `git ls-remote` and one by the operator as a check before it (17:22:15); earlier, one by the downloader in each of its two runs and two by the operator as checks, before the fetch (15:37:42) and after it (15:55:51); later, one by the separate check of the first draft of this seal, shortly before 19:30:05. The lead's pushes and fetches of the main branch also went to the code host and are not in this list.

## 5. V1 under version 2's rule

**Label: Supported.**

| Quantity | Value |
|---|---|
| Assessable people | 29 of 32 (floor 26) |
| HL of L = ln(E(R1)/E(M\*)) | 0.4358 |
| Typical error ratio E(M\*)/E(R1), exp(−HL) | 0.6468 |
| Typical person's lower error, 1 − exp(−HL) | 35.3% |
| Exact 95% Walsh interval of HL (k = 127) | 0.2292 to 0.5905 |
| The interval as lower error | 20.5% to 44.6% |
| Threshold T1 | 0.1054 (10% lower error) |
| W+, the sum of the ranks of the people with L > 0 | 377; no zero and no tie among the 29 |
| Exact two-sided p | 0.00027 |
| Holm-adjusted p | 0.00027 |
| People with L > 0 | 22 of 29; Supported needs 20 |
| Whole interval above T1 (beside the label) | Yes: the lower end, 0.2292, is above 0.1054 |

**What the label does not say.** The estimate is for the typical person. It is a pseudo-median of person-level log error ratios, not the mean error over people. It does not say that the model helps every person: it did not help 7 of the 29 (section 2). The comparison is with two fixed gains as least squares gives them, and those are not the best two gains for the error that is scored (section 14).

## 6. V2 under version 2's rule

**Label: Supported.** The coupling statement about the present breath is made.

| Quantity | Value |
|---|---|
| People | The same 29 |
| HL of L2 = ln(E(C-stale)/E(M\*)) | 0.7448 |
| Typical error ratio E(M\*)/E(C-stale) | 0.4748 |
| Typical person's lower error | 52.5% |
| Exact 95% Walsh interval of HL (k = 127) | 0.5846 to 0.8834 |
| The interval as lower error | 44.3% to 58.7% |
| Threshold T2 | 0.3567 (30% lower error) |
| W+ | 427 |
| Exact two-sided p | 9.3 × 10⁻⁸ |
| Holm-adjusted p | 1.9 × 10⁻⁷ |
| People with L2 > 0 | 27 of 29; Supported needs 20 |
| Whole interval above T2 (beside the label) | Yes: the lower end, 0.5846, is above 0.3567 |

For two people, subjects 7 and 65, the model fed tape readings 4.0 s old had the smaller error. Both are among the 5 people with small airflow swings (row J5).

## 7. Version 1's statistic under version 1's rule

Version 1's rule scores the people with at least 15,000 common rows. Here that is 28 people: the 29 assessable people without subject 3, who has 4,352 common rows. Every cell has at least one of the 28. S4 computed the statistic with version 1's code: its bootstrap within cells, its sign-flip test with version 1's own matrices, and Holm over its two p-values.

| Quantity | V1 under version 1's rule | V2 under version 1's rule |
|---|---|---|
| People | 28 | 28 |
| d | 1 − E(M\*)/E(R1) | 1 − E(M\*)/E(C-stale) |
| Mean d | 0.2374 | 0.4491 |
| 95% interval (bootstrap within cells) | 0.1101 to 0.3493 | 0.3607 to 0.5254 |
| Threshold | 0.10 | 0.30 |
| Sign-flip p | 0.0061 | 0.000010 |
| Holm-adjusted p | 0.0061 | 0.000020 |
| People with d > 0 | 21 of 28; the rule needs 19 | 26 of 28; the rule needs 19 |
| Label | Supported | Supported |

The two rules agree on V1 and on V2. Two cautions go with this column, both from the protocol.

- Version 1's interval draws people again inside each cell. With 4 test people in a cell, that understates the variance by a quarter: the variance, not the spread. In a cell of 3 people it understates the variance by a third, and some cells here hold only 3 (section 8 gives the size of each group among the 29 assessable people). The interval is therefore somewhat too narrow.
- On the fitting people's fold shape, version 1's sign-flip test rejected 0.101 of the time (0.097 towards M\*) at a true mean d of zero, against 0.05 nominal.

The same two cautions hold for row J1 (section 8), which uses the same interval and test.

## 8. The descriptive rows, J1 to J6

No row here carries a label, and none changes a verdict. The intervals in J2 and J6 come from drawing the 29 people again without regard to cells: 10,000 draws, seed 20261128, from the 2.5th to the 97.5th percentile.

**J1. Version 1's statistic on version 2's assessable people.** Mean d over the 29 people is 0.2419, with version 1's interval within cells 0.1192 to 0.3500 and sign-flip p = 0.0043; d > 0 for 22 of 29. Its fixed label: "version 1 statistic on version 2's assessable people, no verdict (version 1's own rule is reported beside V1); its test rejects about 10% of the time at a true mean d of zero on the fitting shape". Read with section 7, it shows what the scoring minimum alone does. It adds one person, subject 3, and mean d is 0.2419 where it was 0.2374.

**J2. Trimmed mean of L.** With 5 people dropped at each end, the 20% trimmed mean of L is 0.4612, with the interval 0.2673 to 0.6057.

**J3. The primary statistic on long recordings.** On the 28 assessable people with at least 15,000 common rows: HL = 0.4291, a typical error ratio of 0.6511 and 34.9% lower error. The exact interval is 0.2090 to 0.5915 (k = 117), as lower error 18.9% to 44.6%. W+ = 350, p = 0.00042 (not adjusted), and L > 0 for 21 of the 28. The whole interval lies above T1. Listed apart, as the one person with 3,000 to 14,999 common rows: subject 3, with 4,352 common rows and L = 0.4575.

**J4. Two-person stability.** The V1 label worked out again without two people, with Holm against V2's unadjusted p and without the floor of 26.

| Left out | People | HL | Typical ratio | Lower error | Exact interval of HL (k = 108) | As lower error | W+ | p, Holm-adjusted | L > 0 | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| The two largest L (subjects 76 and 80) | 27 | 0.3858 | 0.6799 | 32.0% | 0.1708 to 0.5557 | 15.7% to 42.6% | 320 | 0.0010 | 20 of 27; 18 needed | Supported |
| The two smallest L (subjects 7 and 50) | 27 | 0.4933 | 0.6106 | 38.9% | 0.3326 to 0.6256 | 28.3% to 46.5% | 357 | 0.0000067 | 22 of 27; 18 needed | Supported |

In both rows the whole interval lies above T1. `results.json` gives the numbers of these rows; the subject numbers come from the per-person values of L (section 11).

**J5. The airflow-swing hypothesis, declared in advance.** The protocol recorded this about the fitting people: M\* helped less, or harmed, where airflow swings were small. Spearman's ρ of L with E(R0) was 0.45; the HL of L was −0.43 for the 5 of 46 people with E(R0) below 0.30 L/s and +0.36 for the 41 at or above. On the test people:

| | People | HL of L | People with L > 0 |
|---|---|---|---|
| E(R0) below 0.30 L/s (subjects 7, 48, 50, 65 and 67) | 5 | −0.379 | 0 |
| E(R0) at or above 0.30 L/s | 24 | 0.557 | 22 |

Spearman's ρ of L with E(R0) over the 29 is 0.697. The test people show the pattern of the fitting people. All 5 people with small swings had a higher error with the model than with two fixed gains, and they are 5 of the 7 people who were not helped. This row tests nothing; a confirmatory test of the hypothesis would need new people.

**J6. Version 1's section 16, unchanged.** The error of every arm over the 29 assessable people:

| Arm | People | Mean error (L/s) | Median error (L/s) | 95% interval of the mean (L/s) |
|---|---|---|---|---|
| R0 | 29 | 0.498 | 0.539 | 0.437 to 0.557 |
| R1 | 29 | 0.322 | 0.309 | 0.289 to 0.357 |
| R1d | 29 | 0.322 | 0.309 | 0.289 to 0.357 |
| A1 | 29 | 0.310 | 0.288 | 0.277 to 0.345 |
| A2 | 29 | 0.249 | 0.232 | 0.223 to 0.277 |
| M\* | 29 | 0.219 | 0.192 | 0.196 to 0.244 |
| C-stale | 29 | 0.441 | 0.438 | 0.401 to 0.480 |
| C-nosize | 29 | 0.229 | 0.203 | 0.200 to 0.264 |
| chest-only | 29 | 0.238 | 0.220 | 0.216 to 0.262 |
| belly-only | 29 | 0.283 | 0.280 | 0.255 to 0.313 |
| U1 | 29 | 0.341 | 0.349 | 0.304 to 0.375 |

R1d equals R1 for every person, because the delay version 1 chose is 0. The share of the gap between R1 and U1 that M\* closes reads "not defined", as the protocol expected. U1's mean error (0.341 L/s) is above R1's (0.322 L/s), so there is no gap of that kind to close.

*Errors by pressure step.* Each value is the mean, over the people who have at least one common row at that step, of each person's mean absolute error there, in L/s.

| Step (cmH2O) | People | R0 | R1 | M\* | C-stale | U1 |
|---|---|---|---|---|---|---|
| no mask pressure | 29 | 0.470 | 0.319 | 0.269 | 0.417 | 0.320 |
| 2.0 | 29 | 0.496 | 0.302 | 0.200 | 0.436 | 0.320 |
| 2.5 | 29 | 0.491 | 0.296 | 0.179 | 0.435 | 0.312 |
| 3.0 | 29 | 0.494 | 0.314 | 0.185 | 0.425 | 0.318 |
| 3.5 | 29 | 0.503 | 0.317 | 0.190 | 0.431 | 0.336 |
| 4.0 | 29 | 0.498 | 0.319 | 0.195 | 0.424 | 0.334 |
| 4.5 | 28 | 0.517 | 0.330 | 0.199 | 0.444 | 0.345 |
| 5.0 | 26 | 0.547 | 0.347 | 0.220 | 0.472 | 0.377 |
| 5.5 | 26 | 0.564 | 0.357 | 0.237 | 0.474 | 0.386 |
| 6.0 | 23 | 0.547 | 0.352 | 0.234 | 0.478 | 0.385 |
| 6.5 | 18 | 0.565 | 0.372 | 0.238 | 0.458 | 0.417 |
| 7.0 | 13 | 0.621 | 0.366 | 0.259 | 0.479 | 0.419 |
| 7.5 | 8 | 0.656 | 0.382 | 0.277 | 0.586 | 0.487 |
| 8.0 | 2 | 0.560 | 0.244 | 0.314 | 0.462 | 0.430 |
| 8.5 | 1 | 0.917 | 0.196 | 0.481 | 0.653 | 0.429 |

At 8.0 and 8.5 cmH2O only 2 people and 1 person have common rows, and there R1's value is below M\*'s. At every other step M\*'s value is the lowest of the five. Pressure rises with time in every session, so this table cannot separate the two (section 14).

*Errors inside and outside the two flags that remove no row.* Each value is the mean over people of each person's mean error on that side, in L/s.

| Flag | Side | People | R0 | R1 | M\* |
|---|---|---|---|---|---|
| Shutter | inside | 0 | no value | no value | no value |
| Shutter | outside | 29 | 0.498 | 0.322 | 0.219 |
| Movement | inside | 25 | 0.545 | 0.332 | 0.234 |
| Movement | outside | 29 | 0.482 | 0.331 | 0.219 |

The shutter flag marked no common row of any test person, as it had marked none of any fitting person under version 1. This rule cannot show whether closures happened. 25 of the 29 people have common rows inside the movement flag.

*Errors by sex and by group.* These are group means of the persons' errors, in L/s. A cell holds at most 4 test people, so the values are rough.

| Sex | People | R0 | R1 | M\* | C-stale | U1 |
|---|---|---|---|---|---|---|
| Men | 15 | 0.487 | 0.320 | 0.248 | 0.415 | 0.326 |
| Women | 14 | 0.510 | 0.324 | 0.189 | 0.467 | 0.356 |

| Group | People | R0 | R1 | M\* | C-stale | U1 |
|---|---|---|---|---|---|---|
| Asthmatic Female | 3 | 0.505 | 0.318 | 0.153 | 0.403 | 0.356 |
| Asthmatic Male | 3 | 0.393 | 0.236 | 0.181 | 0.327 | 0.265 |
| Normal Female | 4 | 0.585 | 0.342 | 0.179 | 0.582 | 0.377 |
| Normal Male | 4 | 0.623 | 0.360 | 0.193 | 0.446 | 0.399 |
| Smoker Female | 3 | 0.420 | 0.266 | 0.208 | 0.428 | 0.298 |
| Smoker Male | 4 | 0.540 | 0.393 | 0.302 | 0.451 | 0.360 |
| Vaper Female | 4 | 0.507 | 0.355 | 0.212 | 0.431 | 0.377 |
| Vaper Male | 4 | 0.369 | 0.271 | 0.298 | 0.416 | 0.267 |

In one group, Vaper Male, the group mean of M\* is above those of R1 and U1. In the seven others M\* has the lowest group mean of the five arms.

*The raw target form.* This is the device's airflow without taking away its running mean. R1 and A1 are fitted in closed form on the 41 fitting people, R0 is 0 L/s, U1 is fitted again on the person's own rows for this form, and the frozen M\* is scored without a refit.

| Arm | People | Mean error (L/s) | Median error (L/s) | 95% interval of the mean (L/s) |
|---|---|---|---|---|
| R0 | 29 | 0.725 | 0.633 | 0.627 to 0.884 |
| R1 | 29 | 0.578 | 0.483 | 0.458 to 0.755 |
| A1 | 29 | 0.498 | 0.400 | 0.382 to 0.689 |
| M\* (frozen, not refitted) | 29 | 0.496 | 0.366 | 0.362 to 0.690 |
| U1 | 29 | 0.548 | 0.439 | 0.437 to 0.731 |

*Each person's own sensor zero.* The zero of each sensor is the smallest of the person's most frequent counts in rows 1 to 6,000. The arms are the same.

| Arm | People | Mean error (L/s) | Median error (L/s) | 95% interval of the mean (L/s) |
|---|---|---|---|---|
| R0 | 29 | 0.517 | 0.556 | 0.456 to 0.575 |
| R1 | 29 | 0.332 | 0.318 | 0.299 to 0.366 |
| A1 | 29 | 0.320 | 0.314 | 0.287 to 0.355 |
| M\* (frozen, not refitted) | 29 | 0.219 | 0.210 | 0.196 to 0.243 |
| U1 | 29 | 0.345 | 0.345 | 0.310 to 0.379 |

In the raw form the frozen M\*, which was not fitted for that form, has a mean error (0.496 L/s) about equal to A1's (0.498 L/s) and a lower median. With each person's own sensor zero its mean error is 0.219 L/s, as with the primary target.

*The horizon ladder.* These rows are forecasts: the target window ends 20, 50 or 100 rows after the row of the estimate. They say nothing about the estimate for the same moment.

| Target window ends | Arm | People | Mean error (L/s) | Median error (L/s) | 95% interval of the mean (L/s) |
|---|---|---|---|---|---|
| 20 rows later | R0 | 29 | 0.498 | 0.540 | 0.437 to 0.557 |
| 20 rows later | R1 | 29 | 0.362 | 0.384 | 0.327 to 0.398 |
| 20 rows later | A1 | 29 | 0.339 | 0.336 | 0.303 to 0.375 |
| 50 rows later | R0 | 29 | 0.498 | 0.540 | 0.437 to 0.557 |
| 50 rows later | R1 | 29 | 0.435 | 0.461 | 0.389 to 0.478 |
| 50 rows later | A1 | 29 | 0.394 | 0.382 | 0.349 to 0.439 |
| 100 rows later | R0 | 29 | 0.498 | 0.540 | 0.437 to 0.557 |
| 100 rows later | R1 | 29 | 0.500 | 0.537 | 0.440 to 0.555 |
| 100 rows later | A1 | 29 | 0.454 | 0.437 | 0.397 to 0.512 |

*The count of issue rows each quality rule removes.* These are sums of the per-person counts in `QUALITY-REPORT.json`, over all 32 test people. Rule 1 removes 0 and rule 2 removes 0. Rule 3 removes 12,481 and rule 4 removes 109,524. The 32 people have 728,032 issue rows, and 606,027 of them are common rows. Section 10 says what the rules are and whom they touch.

A method tried after a test result has been seen is a new method and would be labelled exploratory. None was tried.

## 9. The flags

Flags never change a label. Each is reported whether it is raised or not.

| Flag | Rule | Result | Raised |
|---|---|---|---|
| Pipeline doubt | U1 beats R0 in fewer than ceil(0.8 n) assessable people; here, fewer than 24 of 29 | U1 beats R0 in 28 of 29 | No |
| Schedule leak | The lower end of the exact Walsh interval of ln(E(R0)/E(C-swap)) is above 0, over the assessable people with at least 3,000 rows in common with their partner | 26 people; HL = −0.251; interval −0.474 to −0.187 (k = 99) | No |

**Pipeline doubt.** The one person for whom U1 does not beat R0 is subject 65. "U1 not available" would count as not beating R0. It applies to nobody here. For the record, its exact form: U1 is not available when fewer than 500 of the person's issue rows 24, 28 and so on up to 6,000 are target-valid and free of fault zones and of splits.

**Schedule leak.** The whole interval is below zero. For the typical person among the 26, the model fed another test person's input had a higher error than always answering zero. `results.json` gives this typical value and its interval, not each person's value. A model that had learned the common pressure schedule of the sessions, and not the person's own breathing, would show the opposite sign.

**Who enters the schedule-leak flag.** Each person's partner is the next test person in key order in the same cell, wrapping round. The three people who are not assessable still serve as partners, as section 20 of the protocol says (item 7 of its completed rules): subject 27 for subject 49, subject 22 for subject 70, and subject 28 for subject 38. Those three pairs have 88, 830 and 1,881 rows in common, fewer than 3,000, so subjects 49, 70 and 38 fall out of this flag and 26 people remain. Subject 3 and its partner, subject 59, have 3,526 rows in common. Subject 20, whose partner is subject 3, has 4,352.

## 10. The recordings: quality report and causality test

`QUALITY-REPORT.json` was written and hashed 366 s before the first estimate file. It applies version 1's frozen rules with version 2's scoring minimum of 3,000 common rows.

**Checks before use.** Nobody was excluded. All 64 files equal their pinned SHA-256. The unit check passed for all 32 people, with every share at 1.0 and equal time stamps. That check has two parts. The pressures in the unit file equal those worked out from the counts. And the tape steps agree: the check compares the step between consecutive rows within the same turn of the barrel in the unit file with the step worked out from the counts. It compares steps, not positions. Chest depth and chest width in row 1 equal the subject table for all 32.

**The four common-row rules** (version 1, section 10). An issue row i is a common row if all four hold.

1. Rows i − 19 to i are all target-valid.
2. Rows i − 5,999 to i hold no split, and at least 3,000 of them are target-valid.
3. Rows i − 3,399 to i hold no row of a fault zone. A tape fault is a row at which either tape changes by more than 1 mm from the row before; its fault zone is that row and the next 100 rows.
4. Each tape's highest minus lowest length is at least 1 mm over rows i − 2,999 to i, and also over rows i − 3,399 to i − 400.

**How many are assessable.** By rows, 29 of the 32 test people have at least 3,000 common rows. That is above the floor of 26. Being assessable also needs finite errors above zero, which could only be decided at S4: all 29 had them. So 29 people are assessable.

**Who is not, and why.** Subjects 22 (830 common rows), 27 (88) and 28 (1,881). All three fall to rule 4: for long stretches a tape's range stayed below 1 mm. No error was computed for them. Nothing is known here about how the model would do for them.

**What each rule removed.**

- Rules 1 and 2 remove no issue row for anybody.
- Rule 3, tape fault zones, removes issue rows for eight people: subjects 10 (3,595), 66 (1,946), 59 (1,750), 30 (1,750), 25 (904), 55 (875), 70 (875) and 65 (786). Tape faults that reach no issue row exist for subjects 21, 22, 48, 49, 61, 67 and 76.
- Rule 4, tape range, removes issue rows for 15 people: subjects 3, 9, 18, 22, 27, 28, 38, 48, 50, 56, 59, 60, 67, 70 and 78. Section 11 gives each count.

**Subject 3.** Assessable with only 4,352 common rows: rule 4 removes 18,399 of its 22,751 issue rows. The next fewest is subject 9 with 15,714. Subject 3's error rests on fewer rows and is noisier; row J3 gives the primary statistic without subject 3.

**Subject 67.** Its recording is shorter. T, the number of filled rows, is 106,353 of the 120,000 rows in the file, at 99.091 rows per second; all other people run at 100.021 to 100.025. It has one split, one row at a sensor rail and one tape fault. None of these removes an issue row, and the subject has 19,684 common rows. Subject 28 also has one split that removes no issue row.

**The causality test on the test people.** This is version 1's test (its section 14), repeated at S3 before any error was computed. For each drawn common row the recording is changed in two ways: every later row is replaced by noise, and every later row is cut off. The inputs and the estimate at the row must stay the same, within 0.000000001 for inputs and 0.000001 L/s for estimates. The test passed for all 32 people on 6,288 rows: 200 for each person, and 88 for subject 27, who has only 88 common rows. The three people who are not assessable were tested too. The largest change of an input was 0.0, and the largest change of an estimate was 0.0 L/s. The record is private; the score lock holds its SHA-256.

**What S3 wrote.** 1,392 private arrays, 48 for each of the 29 people, 220,671,144 bytes together: each person's rows and targets and the estimates of every arm. `SCORE-LOCK.json` lists the SHA-256 of each array, of the quality report, of the causality record and of the freeze, and the C-swap partners. S3 computed no error, and S4 was not run until seal C3v2 was public.

## 11. Each person's errors

The per-person errors are published as the protocol has them: under the dataset's subject numbers, with no group beside any of them. The file is [ERRORS-PER-PERSON.json](ERRORS-PER-PERSON.json), as S4 wrote it. For each of the 32 test people it holds the number of common rows. For each of the 29 assessable people it also holds the error in L/s of R0, R1, R1d, A1, A2, M\*, C-stale, C-nosize, chest-only, belly-only and U1. For subjects 22, 27 and 28 the errors are left empty, because no error was computed for them.

The table repeats part of that file under the same rule, in ascending order of subject number. The counts of removed rows are from the quality report, and L and L2 are from `results.json`. Errors are in L/s, to four decimals.

| Subject | Common rows | Removed by rule 3 | Removed by rule 4 | E(R0) | E(R1) | E(M\*) | E(C-stale) | E(U1) | L | L2 |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 4,352 | 0 | 18,399 | 0.6809 | 0.2969 | 0.1879 | 0.6212 | 0.3464 | 0.4575 | 1.1958 |
| 4 | 22,751 | 0 | 0 | 0.6948 | 0.3581 | 0.1716 | 0.4928 | 0.4005 | 0.7359 | 1.0552 |
| 5 | 22,751 | 0 | 0 | 0.6112 | 0.3192 | 0.2107 | 0.5007 | 0.3919 | 0.4154 | 0.8654 |
| 7 | 22,751 | 0 | 0 | 0.1565 | 0.1970 | 0.3716 | 0.2510 | 0.1114 | −0.6349 | −0.3924 |
| 9 | 15,714 | 0 | 7,037 | 0.5649 | 0.3868 | 0.1862 | 0.5687 | 0.4480 | 0.7308 | 1.1163 |
| 10 | 19,156 | 3,595 | 0 | 0.5516 | 0.3993 | 0.1773 | 0.3196 | 0.4031 | 0.8118 | 0.5892 |
| 18 | 16,084 | 0 | 6,667 | 0.5213 | 0.3500 | 0.1692 | 0.4286 | 0.3868 | 0.7270 | 0.9296 |
| 20 | 22,751 | 0 | 0 | 0.5725 | 0.2996 | 0.1533 | 0.4614 | 0.3492 | 0.6696 | 1.1016 |
| 21 | 22,751 | 0 | 0 | 0.6411 | 0.5475 | 0.2567 | 0.6164 | 0.5030 | 0.7573 | 0.8758 |
| 22 | 830 | 0 | 21,921 | not assessable | no value | no value | no value | no value | no value | no value |
| 25 | 21,847 | 904 | 0 | 0.6334 | 0.3640 | 0.2118 | 0.4708 | 0.3984 | 0.5413 | 0.7985 |
| 27 | 88 | 0 | 22,663 | not assessable | no value | no value | no value | no value | no value | no value |
| 28 | 1,881 | 0 | 20,870 | not assessable | no value | no value | no value | no value | no value | no value |
| 30 | 21,001 | 1,750 | 0 | 0.5433 | 0.2338 | 0.1610 | 0.3845 | 0.3238 | 0.3731 | 0.8704 |
| 35 | 22,751 | 0 | 0 | 0.5395 | 0.2601 | 0.1799 | 0.4148 | 0.3150 | 0.3684 | 0.8351 |
| 38 | 21,740 | 0 | 1,011 | 0.4433 | 0.2978 | 0.1919 | 0.3712 | 0.3008 | 0.4395 | 0.6597 |
| 48 | 22,553 | 0 | 198 | 0.2818 | 0.2232 | 0.2448 | 0.2743 | 0.2275 | −0.0921 | 0.1140 |
| 49 | 22,751 | 0 | 0 | 0.4465 | 0.2913 | 0.1597 | 0.4205 | 0.3338 | 0.6011 | 0.9683 |
| 50 | 21,873 | 0 | 878 | 0.2298 | 0.1628 | 0.3072 | 0.4103 | 0.1403 | −0.6348 | 0.2896 |
| 55 | 21,876 | 875 | 0 | 0.6219 | 0.5003 | 0.2761 | 0.5056 | 0.5087 | 0.5946 | 0.6052 |
| 56 | 22,125 | 0 | 626 | 0.5623 | 0.4142 | 0.1846 | 0.4470 | 0.4549 | 0.8083 | 0.8845 |
| 59 | 19,436 | 1,750 | 1,565 | 0.5232 | 0.3845 | 0.1866 | 0.6763 | 0.3654 | 0.7229 | 1.2875 |
| 60 | 18,893 | 0 | 3,858 | 0.5185 | 0.3956 | 0.2932 | 0.4870 | 0.3740 | 0.2995 | 0.5074 |
| 61 | 22,751 | 0 | 0 | 0.5129 | 0.2782 | 0.2199 | 0.4418 | 0.3228 | 0.2351 | 0.6975 |
| 65 | 21,965 | 786 | 0 | 0.1931 | 0.2536 | 0.3843 | 0.3049 | 0.2268 | −0.4156 | −0.2314 |
| 66 | 20,805 | 1,946 | 0 | 0.8642 | 0.4792 | 0.2678 | 0.5585 | 0.4467 | 0.5818 | 0.7350 |
| 67 | 19,684 | 0 | 3,067 | 0.1955 | 0.1504 | 0.1702 | 0.1965 | 0.1793 | −0.1234 | 0.1438 |
| 70 | 21,579 | 875 | 297 | 0.3310 | 0.2220 | 0.2242 | 0.4147 | 0.2185 | −0.0098 | 0.6152 |
| 75 | 22,751 | 0 | 0 | 0.3739 | 0.2684 | 0.2808 | 0.4378 | 0.2861 | −0.0450 | 0.4441 |
| 76 | 22,751 | 0 | 0 | 0.5546 | 0.3089 | 0.1190 | 0.4323 | 0.3889 | 0.9537 | 1.2897 |
| 78 | 22,284 | 0 | 467 | 0.5395 | 0.3886 | 0.2809 | 0.5070 | 0.3766 | 0.3244 | 0.5904 |
| 80 | 22,751 | 0 | 0 | 0.5473 | 0.3115 | 0.1290 | 0.3613 | 0.3471 | 0.8814 | 1.0295 |

Reading the table: L is at or below 0 for subjects 7, 48, 50, 65, 67, 70 and 75. L2 is below 0 for subjects 7 and 65.

**What the order of the files gives away.** In `QUALITY-REPORT.json` and `ERRORS-PER-PERSON.json` the 32 people stand in the order of the public cell list, four to a cell. The lists of people in `results.json` follow the same order (the verdicts' people, the values of L and L2, the people of version 1's rule, and the people who are not assessable, 27, 28 and 22), and the partner cycles in `SCORE-LOCK.json` follow the cells too. A reader can therefore work out each test person's cell from those files, although no group stands beside a subject number in any of them. The sealed code writes the files in that order, and they are left as written. The quality report also gives chest depth and width under each subject number.

## 12. The deviation

One deviation is recorded in [DEVIATIONS.md](DEVIATIONS.md). It changes no rule, no number and no code.

**Deviation 1: the 64 files were fetched in two runs.** The first run made 114 requests to the data host and halted at the 54th of the 64 files. The storage address dropped the connection for the unit file of subject 67: no status came back and no byte was kept. The sealed downloader asks again only after status 429 or 5xx, so it halted, as written. The lead decided to run the same sealed downloader once more, and the decision was logged at 15:48:49, before the second run began. One empty directory left by the halted request was removed by hand before the second run. The second run made 28 requests and received the 11 missing files.

| | First run | Second run | Both |
|---|---|---|---|
| Requests to the data host | 114 | 28 | 142 |
| To the files address | 58 | 15 | 73 |
| To the storage address | 56 | 13 | 69 |
| Without a response | 1 | 0 | 1 |
| Asked again after status 429 or 5xx | 0 | 0 | 0 |
| Files received and checked | 53 | 11 | 64 |

One undisturbed run would have made 134 requests. The two runs together made 142. That is 7 over the bound of 135 for one run and under 203. The 8 requests beyond 134 are the four pins read again before the second run (6 requests) and both addresses asked again for the failed file (2 requests). The pins read before each run equal their pinned values.

**Between the two runs.** The operator computed the SHA-256 of each of the 53 files already received and compared it with the pinned list. All were equal. No recording was parsed, displayed or looked at before stage S3. `DEVIATIONS.md` says this exactly since commit ed5e193. That commit changed three sentences of deviation 1 before the seal was public, and the entry records the change itself, under "Wording".

**What it means for reading the result.** Nothing in the result depends on it. The list of files comes from the allocation alone. Every one of the 64 files equals its pinned SHA-256. Nothing in a recording had been looked at when the run halted, so nothing seen in the data could have caused the halt or the decision to run again.

**Subject 67, to avoid a wrong link.** The request without a response was for subject 67's unit file. Subject 67's shorter recording, T = 106,353, comes from its count file. That file was received normally in the first run and equals its sealed SHA-256. The dropped request and the shorter recording are not connected.

## 13. How the result was checked

**The score lock.** Stage S3 wrote every estimate before any error existed. `SCORE-LOCK.json`, public at seal C3v2, fixes each of those 1,392 files by its SHA-256. S4 refuses to run until the seal is on the public main branch, and it checked every file against the lock before it computed an error. The estimates that were scored are therefore the estimates that existed before anybody could know an error. `results.json` names the score lock and the freeze it was computed under (section 15 gives both SHA-256 values).

**The replay.** A separate replay of S4 was written from the protocol's text, with code of its own. It did not use the sealed code or version 1's pipeline. It read the same 1,392 private files, each checked against the score lock. It read no recording and made no request to any host. It worked out the C-swap partners and the table of k anew, and it made the random matrices again from the published seeds. It changed neither `results.json` nor the per-person file.

| Compared | Number | Tolerance | Largest difference |
|---|---|---|---|
| Errors (29 people × 11 arms) | 319 | 1e-9 L/s, the protocol's | 1.1e-16 L/s |
| p-values | 16 | 1e-12 | 0 |
| Other numbers | 410 | 1e-9 in their own unit | 3.7e-16 |
| Whole numbers, texts and lists, among them the 7 labels and the 2 flags | 386 | identical | 6 entries differ, all from the two differences of presentation below: the list of people who are not assessable (its three positions and the whole list), which the two codes put in another order, and two filled Simple sentences. No label, flag or other entry differs |

That makes 1,131 quantities. Another 11, fixed texts and stamps, were not worked out again. The protocol's rule of agreement is met: every person's error is within 1e-9 L/s, and every label and flag is identical.

**Two differences of presentation.** The replay listed the people who are not assessable in ascending order (22, 27, 28); S4 lists them in version 1's order (27, 28, 22). And the replay first filled the two Simple sentences as "20% to 45%" and "11% to 35%", where S4 writes "20% lower to 45% lower" and "11% lower to 35% lower". The numbers are the same. S4's form, which gives each end of an interval its own word, is the sealed code's reading of the protocol's rule that "higher" replaces "lower" in a filled sentence when a value goes the other way. Here every value is "lower".

**Where the protocol's text left a reading open.** The replay reported 15 such places, each with the reading the sealed code took. With the same reading the replay agrees in every one.

1. The order of the list of people who are not assessable. The code uses version 1's order. No number depends on it.
2. The form of the 95% interval in the two filled Simple sentences, as just described.
3. How a person's mean absolute error is summed. The code takes the mean as NumPy sums it; against an exactly rounded sum the difference is at most 1.1e-16 L/s.
4. The step "no mask pressure". The code treats it as a step of its own, beside the steps written with one decimal.
5. Who counts at a pressure step. Each person with at least one common row there counts, and the value is the mean over those people; 75 values agree. A mean pooled over rows would give other numbers and is not what the text says.
6. Which arms each table of version 1's section 16 carries. By step, sex and group: R0, R1, M\*, C-stale and U1. Inside and outside the flags: R0, R1 and M\*. Raw form and own zero: R0, R1, A1, the frozen M\* and U1. Ladder: R0, R1 and A1.
7. Errors by sex and by group. They are group means of the persons' errors.
8. "U1 not available". In the code it means that S3 stored no U1 estimate for the person. That is nobody here.
9. "The whole interval above the threshold". The code reads it as strictly above: the lower end is greater than the threshold.
10. The intervals of mean errors and of J2. The statistic is worked out again on each of the 10,000 draws.
11. J4. V2's p is taken from all 29 people, and no values tie at either cut.
12. Agreement of the two rules when a label reads "Not assessable". Labels are compared without regard to capital letters. The case did not arise.
13. Schedule leak. The person must be assessable; the partner need not be. The code also requires both errors to be finite and above zero. Either way, 26 people.
14. Version 1's statistic "with version 1's code". S4 used version 1's own functions; the replay wrote the statistic anew from version 1's section 15 and got the same values.
15. Clopper-Pearson "by bisection". The code takes 200 steps of bisection; the ends agree to 1e-16.

None of these readings moves a label, a flag or any digit shown on this page.

**The two editions.** Each edition of this outcome was written as a first draft and then written again by a second writer, who took every number anew from `results.json`, the per-person file, the quality report, the protocol and the records.

## 14. Limits, and what the result does not show

**What the result is.** A held-out test, run once, of models fixed beforehand, on 29 seated young adults of one dataset. The statistic, the thresholds and the people to be scored were fixed and public before any of their files was fetched.

**What it does not show.**

- Nothing about another device, another tape or another laboratory. Nothing about another posture, speech or sleep. Nothing about children, older people or patients, and nothing about asthma, smoking or vaping, although results by group are given in section 8. It is not a medical device or a diagnosis, and it is no basis for clinical use.
- The tapes are measured. The airflow they are compared with is the device's own flow value at the face mask, leak included. It is not airway flow and not lung volume.
- The estimate is for the same moment as the readings. It is not a forecast.
- V1 compares M\* with two fixed gains as least squares gives them. R1's gains were fitted by squared error, and every arm is scored by absolute error. Two gains fitted by absolute error could score slightly better than R1 does. The 35% is therefore not a margin over the best two gains for the scored error.
- U1 is not an upper reference. It is calibrated in the first minute, without mask pressure, and applied under it. M\* has a lower mean error than U1, but that does not show that the model beats a careful calibration on the person.
- The model did not help everybody. It had the higher error for 7 of 29 people. For the 5 with small airflow swings it had a higher error than two fixed gains every time. For 3 people, always answering zero would have been better.
- Three of the 32 test people could not be scored, because a tape hardly moved for long stretches. The result says nothing about people whose recordings look like theirs.

**Version 1's limits (its section 23), which section 20 of the protocol applies.**

- One laboratory, one device, one session each. Every person was recorded once, with the same home-built device, by the same group. Nothing here shows that a model carries over to another device, tape or laboratory.
- Young adults: ages 21 to 58, median 23. They sat upright with a full-face mask and a CPAP machine, with an impedance belt around the chest below the chest tape.
- The pressure order is tied to time. The mask pressure rises in the same order in every session, so an effect of pressure cannot be told apart from an effect of time in the session.
- The target is the device's own flow value. In the dataset authors' own test the device read flow about 9% high against a reference meter, and no correction is applied. The value includes any leak at the face mask.
- Flow through both limbs. The authors' formula takes one square root of the difference of the two pressure drops. If air passes through both limbs at once, that is not the difference of the two limb flows. The primary target removes a steady part of such a flow, not its change within a breath.
- R1 is fitted by squared error and scored by absolute error, as said above.
- Zero and small flows. Near zero flow one count of pressure is 0.11 L/s, and the two sensor offsets are fixed values from the authors' script.
- 32 test people, 29 of them scored. People are the unit; the rows of one person are not independent. A cell holds at most four test people, so results by group are rough.
- The size values rest on self-report and hand measurement.
- What was known before the split. The designer who wrote the salt had seen the subject table, the file sizes and the authors' alignment seconds.
- The schedule is partly unclear. The dataset gives the top pressure as 12 cmH2O in one place and 20 in another.
- "No reserve", read as the lead's decision L1 reads it. Version 1 ended before any test person's file was fetched, so version 2 could use the 32 test people once. That use is now made.

**The six further limits of section 20.**

1. The estimand is the typical person, a pseudo-median of person-level log error ratios. It is not the mean error over people.
2. On the fitting people the failures of M\* fell mainly on people with small airflow swings. The test people show the same pattern (row J5), which is described and not tested.
3. The planning values are optimistic, because they come from the folds that chose A3. The test estimate of HL, 0.4358, lies above the planning value θ = 0.295, and its interval, 0.2292 to 0.5905, includes that value.
4. People with few common rows have noisier errors. Subject 3 is the one such person here, with 4,352 rows; row J3 shows the statistic without that person.
5. The frozen weights carry version 1's deviations 1 and 2. They were fitted while other work shared CPUs 8 to 15, and on 33 to 35 people per fold and 41 in the final fits.
6. The question was changed after version 1's fitting results had been seen. On the fitting people's fold values the redesign raises the chance of Supported from 0.27 under version 1's rule to 0.86 under version 2's. That is why version 1's statistic and label stand beside version 2's in section 1.

**The sensitivity that was accepted.** Version 2 had 80% power for a typical 24% lower error and 50% power for 16%. Version 1's aim of a detectable effect of at most 20% was not met, and the lead accepted that before the seal (decision L2). The protocol's robustness paragraph gives a leave-one-out range of HL of 0.260 to 0.291, against 0.103 to 0.172 for mean d, and says that the two most extreme people carry 64% of the squared deviation of d and 37% of that of L. Those ranges and shares are facts about the 41 fitting people with at least 15,000 common rows. They are not facts about the test people.

**All 80 people are now spent.** The 48 fitting people were used to fit and to choose. The 32 test people have now been fetched and scored. No untouched person of this dataset remains. Any later method tried on any of the 80 is exploratory. A confirmatory test of anything this page suggests, the airflow-swing pattern among it, needs new people.

## 15. The files of this seal, and the data credit

**Seal C4v2 adds four files to this folder.** [results.json](results.json) and [ERRORS-PER-PERSON.json](ERRORS-PER-PERSON.json), as stage S4 wrote them, and this page with its [Simple edition](OUTCOME-V2-SIMPLE.md). No file of seal C0v2 or C3v2 is changed.

| File | Seal | SHA-256 |
|---|---|---|
| `results.json` | C4v2 | 9e146012976bd16b94a1396644f4a71b49755918e0a9f7e916c1544d506484eb |
| `ERRORS-PER-PERSON.json` | C4v2 | 293cc5e2a61ce784a889c3bb2d00c0732968c6d30599a6a705ddea318688f42a |
| `QUALITY-REPORT.json` | C3v2 | e98f182fa5ee591ae8ddd52c0da94f4d35d28c480fd7de83290a757c62f8a1d5 |
| `SCORE-LOCK.json` | C3v2 | 14f7aeede620094ca65dc147033abdce5f9a64f29567eb7c00f2586f69be514a |
| `FREEZE.json` | C0v2 | 786cf2edfeabf3064742453637fb944998a8ad8fc0f427c069cfe0927183f062 |

**Already in this folder.** From seal C0v2: the protocol ([Technical](PROTOCOL-V2.md), [Simple](PROTOCOL-V2-SIMPLE.md), [machine-readable](PROTOCOL-V2.json)); `ALLOCATION.json` and `pins/SHA256SUMS.txt`; the downloader `fetch.py`; the code `run_v2.py` and `v2lib/` with its tests `tests_v2/`; the frozen weights (`weights/`, `fold-weights/`, `WEIGHTS-SHA256.json`); `PLANNING-VALUES.json`; `FREEZE.json`; [NOTICE.md](NOTICE.md); and [DEVIATIONS.md](DEVIATIONS.md), then with no deviation. From seal C3v2: [QUALITY-REPORT.json](QUALITY-REPORT.json), [SCORE-LOCK.json](SCORE-LOCK.json) and deviation 1 in `DEVIATIONS.md`.

**The data credit.** Every number on this page was computed from recordings of the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, by Ella Frances Sophia Guy, Jaimey Anne Clifton, Trudy Caljé-van der Klei, Rongqing Chen, Jennifer Knopp, Knut Moeller and James Geoffrey Chase (University of Canterbury, Furtwangen University and University of Freiburg). It is published on PhysioNet under the Creative Commons Attribution 4.0 International licence ([dataset](https://doi.org/10.13026/d767-e709)). [NOTICE.md](NOTICE.md) gives the full credit, the licence and the list of our changes. Its attribution stays with the results, the per-person errors, the weights and the planning values, which are derived from the dataset. `NOTICE.md` is as sealed at C0v2 and is not changed here. The project's own code is under the repository's CC0 1.0 dedication.

**Kept privately, outside the repository.** The 64 recording files of the test people; the request log of both runs of the downloader and the commands logs; the 1,392 estimate arrays of stage S3 and the causality record (SHA-256 0f026eba278c1a79609138aadbe67c159f38616e8c04df6dd4507326136f72a0, as the score lock lists it); the record of the separate check before seal C3v2; the console record of stage S4; the replay's code, values and record; the lead's decisions. A few counts on this page are taken from the project's stage records (of stage S3, of the separate check before seal C3v2 and of the replay), which are kept privately and not published: the rows each person shares with the C-swap partner (section 9), the splits, the rail row and the tape faults that remove no issue row (section 10), and the 366 s between the quality report and the first estimate file (section 10).

**Not published.** No recording, no waveform, no per-sample estimate, no request log and no copy of the dataset's subject table is in this folder. The per-person files carry the dataset's subject numbers and no group beside them. Results by group are given for groups only.
