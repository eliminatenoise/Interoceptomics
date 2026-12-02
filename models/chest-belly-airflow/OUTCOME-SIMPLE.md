# Chest and belly tape measures and device airflow: outcome of protocol version 1

Simple edition, 2 December 2026. [Technical edition](OUTCOME.md) · [Deviations, Simple edition](DEVIATIONS-SIMPLE.md) · [Protocol, Simple edition](PROTOCOL-SIMPLE.md) · [Protocol, Technical edition](PROTOCOL.md) · [Data credit](NOTICE.md)

The Technical edition governs wherever this text differs from it.

This page reports how version 1 of the study's plan ended. The plan, called the protocol, was written down and published before any recording was opened, so that nobody could adjust the test after seeing how it turned out. Version 1 ended at stage S2, the stage in which the models are fitted on the fitting people and checked before they are frozen. The fitting people are the 48 people whose recordings may be used to set numbers and fit models; the other 32, the test people, are kept for scoring. Frozen means that the models and every setting are fixed and recorded in a file called `FREEZE.json`, published as seal C2 before any test person's recording is downloaded; seals are explained below. Two of the checks before the freeze failed. For that case the plan says that work stops and returns to the project lead, and that the test people's recordings stay unopened (Technical sections 14 and 19). The lead then decided that this stop is the outcome of version 1. No rule of the plan will be changed, and stage S2 will not be run again. So no model was frozen, the test people's recordings were never downloaded, and neither of the study's two verdicts, V1 and V2, was reached.

**How to read the numbers.** Every result on this page was computed on the 48 fitting people, the people whose recordings may be used to set numbers and fit models. Some of the numbers are fold errors. Folds are a way of choosing settings inside the fitting people: a model is fitted on some of them and checked on the others (see "How the settings were chosen inside the fitting people" below). Fold errors are part of that choice. They are not test results, and they do not tell how well a model would do for anybody outside these 48 people.

**Times.** Times are given in UTC, the world reference time. In UTC, every stage on this page took place on 1 December 2026. The date 2 December 2026 at the top of this page, and in the protocol's passages marked "S1 completion (2 December 2026)", is the date in the time zone UTC+11, in which the work was committed.

## What version 1 set out to test

A tape measure around the chest and a tape measure around the belly each give a circumference, in millimetres, many times a second. When a person breathes in, the chest and the belly grow; when they breathe out, they shrink. The study asked how well these two readings tell the airflow in a breathing device at the face mask at the same moment, for a seated adult whom the model has never seen, and without any calibration on that person: the model never sees any airflow recorded from them (Technical section 1).

The data are 80 adults from a public dataset, the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, published on PhysioNet under the CC BY 4.0 licence. Each person sat with a full-face mask for one recording of about 20 minutes, while a CPAP machine, a blower that holds a set air pressure in the mask, raised the pressure in steps. A fixed rule, written down before any recording was opened, made 48 of them fitting people and 32 of them test people. The test people's recordings were to be downloaded only once, after the models were frozen, and used only for scoring.

The study had two comparisons that were to get a verdict, both to be scored once on the 32 test people.

- **V1, the main comparison.** The chosen model, called M\*, against a simple rule called R1. R1 multiplies each tape's change over the last 20 rows (0.2 seconds; a row is one line of the recording, and the device writes about 100 rows each second) by a fixed number, called a gain, and adds the two results. The two gains are the same for everybody. M\* had to have at least 10% less error than R1.
- **V2.** M\* against the same model fitted again with every tape reading 4.0 seconds older, called C-stale. M\* had to have at least 30% less error. Breathing is regular, so a model with old readings can still follow the rhythm. V2 asks whether the skill comes from the breath that is happening now, or only from the rhythm.

**Error and effect.** The error of a rule or model for one person is the average distance, in L/s (litres per second), between its estimates and the measured airflow, taken over that person's common rows. Common rows are the rows at which an estimate is made, one in every 4 rows, that pass every quality rule for every rule and model, so that all of them are compared on the same moments. The effect for one person is called d: it is 1 minus the error of M\* divided by the error of R1. So a d of 0.10 means that M\* had 10% less error than R1 for that person, and a negative d means that M\* had more error than R1.

**The candidates.** M\* was to be chosen from three candidates: A1, a linear model, which multiplies each recent tape step (the change of a tape over 4 rows, 0.04 seconds) by its own number and adds the results; A2, a small neural network; and A3, a network that reads the last 5 seconds of tape steps in their order in time.

**The checks before the freeze.** Before the models could be frozen, the plan required a set of checks, called gates, on the fitting people (Technical section 14). They are explained, with their results, under "The checks before the freeze and their results" below.

## What was done, step by step

The work goes through stages. Between some of the stages lies a seal: a commit, one recorded set of changes, on the public main branch of the project's repository, the line of versions that the public sees. A seal fixes in public what the next stage may not change. The table lists each step in order.

| Step | Time (UTC, 1 December 2026) | What happened |
|---|---|---|
| Allocation | 08:38:34 | The program `allocate.py` split the 80 people into fitting people and test people, once, by the fixed rule. The result is in `ALLOCATION.json`. |
| Seal C0 | made public at 12:21 | Commit 7057236 put the plan in its Technical and Simple editions and in its machine-readable form, `PROTOCOL.json`, on the public main branch, together with the split, the fingerprints of the dataset's files (a fingerprint is the SHA-256 code computed from a file's exact bytes) and the downloader. Before that, a separate reviewer, who had not written the plan, had checked and admitted the plan and had recomputed the split with code of their own. |
| D1 | 12:22:54 to 12:37:48 | The downloader, `fetch.py`, downloaded the 96 recording files of the 48 fitting people (two files for each person, 789,114,719 bytes in all) in 199 requests, each written into a private log. Every file matched its fingerprint listed in `ALLOCATION.json`. |
| S1 | about 12:55 to 13:54; the review and the lead's decisions came after that, before seal C1 | The numbers that the plan had left open were set from those files, each by the rule written in the plan: for example, how noisy the pressure sensors are. The program code was written and tested on invented data, and the time of one fit of each model was measured. A separate reviewer admitted this stage. The lead's eight decisions after that review were written into the plan, marked "S1 completion". |
| Seal C1 | made public at 15:05:48 | Commit 2691f44 published the plan again, with the numbers from S1 filled in. |
| S2 | 16:48:40 to 17:27:13 | The program `run_s2.py` (commit 7d5bd64) ran stage S2 on the fitting people in three parts: `folds`, from 16:48:40 to 16:55:40, in which the settings and M\* were chosen; `final`, from 16:57:00 to 17:07:43, in which the final models were fitted; and `gates`, from 17:08:29 to 17:27:13, in which the checks before the freeze were run. Two of the checks failed, and stage S2 stopped there. |
| Freeze review | two rounds, the second ending at 18:22 | A separate reviewer, who did not run stage S2, recomputed the common rows, the fold errors, the chosen settings, the final gains, the checks and the causality test with code of their own. Every number agreed. The reviewer confirmed that stopping was correct and that the models must not be frozen. |
| The lead's decision | after the second round | The stop is the outcome of version 1. |

After seal C1, the plan says, every point at which the work differs from the plan is a numbered deviation, listed with its reason and time (Technical section 18). Three deviations are listed on the [deviations page](DEVIATIONS-SIMPLE.md). None changes a rule, a number or the code.

1. CPUs 8 to 15, the part of the computer's processor that the study uses for its fits, were not kept free of other programs during stage S2, as the plan required, and no part of the stage waited for the CPUs to be free. The only rule whose outcome depends on how busy the computer is, the rule on fits that take too long, was never near its limit.
2. The plan counts 40 people in a fold fit and 48 in a final fit. Another rule of the plan says that a person needs at least 15,000 common rows to be fitted, and only 41 of the 48 fitting people have that many. The fits therefore used 33 to 35 people in the folds and 41 in the final fits.
3. On 2 December 2026, after this outcome, one line of the plan's machine-readable form, `PROTOCOL.json`, was reworded to remove a private quotation. It allows the same downloads as before.

## The checks before the freeze and their results

All checks were run on the fitting people. 41 of the 48 have at least 15,000 common rows, which is about 10 minutes of usable recording and the minimum the plan sets for a person to be fitted or scored. The other 7, persons 31, 33, 37, 43, 44, 47 and 53, have fewer. Persons are named by the dataset's own subject numbers. Where a result below says n = 41, it is computed over those 41 people.

**The causality test: passed.** This test confirms that no estimate uses a reading from after the moment it is made for. For each person, up to 200 of their common rows were drawn at random. For each drawn row, the recording was changed in two ways: every later row was replaced by random numbers, and every later row was cut off. If the code is correct, nothing about the estimate at the drawn row can change. The plan allowed the inputs to change by at most 0.000000001 in their own units and the estimates by at most 0.000001 L/s, for every rule and model. The test covered 46 people (persons 43 and 44 have no common rows at all) and 9,200 rows. The largest change of any input was 0, and the largest change of any estimate was 0 L/s.

**The sensitivity gate: failed.** This gate is there to confirm that the code can see breathing at all. It compares two simple rules with R0, a rule that always answers zero. Beating R0 means having a lower error than R0 for a person. The two rules are R1, with its error for each person measured in the folds, that is, with gains fitted on other people, and U1, the rule calibrated on the person: two gains and a constant fitted on that person's own first 6,000 rows, about the first minute, before any mask pressure. Each of them had to beat R0 in at least 40 of the 48 fitting people. U1 beat R0 in 41. R1 beat R0 in 38, two fewer than needed.

Ten people count as not beating R0 with R1. Seven of them are the people with fewer than 15,000 common rows, who count as not beating R0 by the plan's rule. The other three are persons 6, 42 and 62, among the 41 people who were scored. U1 beat R0 in all 41 people who were scored. Because stage S1 had already found only 41 people with enough rows, the plan had noted that the gate could allow only one failure among them (Technical section 14, in the passage marked "S1 completion"); R1 had three. R0's error for a person is simply the average size of the airflow's swings about its running mean, the average airflow of the last minute. Persons 6, 42 and 62 are three of the four people with the smallest such swings.

**The expected half-widths: recorded.** A verdict's result comes with a 95% interval, a range that expresses how uncertain the result is. Half of the width of that range is the half-width. The plan records in advance the half-width that each verdict's interval is expected to have, computed as 1.96 x s divided by the square root of 32. Here s is the sample standard deviation of the values of d over the fitting people, a measure of how widely those values spread. If an expected half-width is larger than the verdict's threshold, the verdict is unlikely to tell its threshold apart from no difference at all.

- For V1, d comes from the fold errors of M\* and R1. With s = 0.519 and n = 41, the expected half-width is 0.180. That is above V1's threshold of 0.10.
- For V2, d comes from the final M\* and the final C-stale, scored on the same fitting people they were fitted on. A number computed this way is called in-sample, because the models had already seen these people. With s = 0.209 and n = 41, the expected half-width is 0.072, below V2's threshold of 0.30.

**The smallest detectable effect for V1: failed.** The plan works out the smallest average effect that V1 could detect with 80% power, that is, with an 80% chance of finding the effect if it is really there. The formula is 0.545 x s. With s = 0.519, the smallest detectable effect is 0.545 x 0.519 = 0.283. The plan's limit is 0.20. Above that limit, the plan says, the study as planned is too weak, and the work returns to the lead. In plain terms: with the spread of d that the folds showed, a test on 32 people would have an 80% chance of finding an average improvement over R1 only if it were about 28% or more, nearly three times the 10% that V1 was set up to look for.

The spread comes mostly from two people. A value of d can never be above 1, because an error cannot be below zero, but it has no lower limit: a person for whom M\* had a much larger error than R1 gets a large negative d. Persons 62 and 71 have values of d below -1. Together they make up 64% of the sum of squared differences from the mean that s is computed from. Over the 41 people, the mean of d is 0.117, the median, the middle value, is 0.263, and 30 of the 41 values are above zero. These values only describe the spread that the check uses. They come from the same folds that chose M\*, they have no interval, and they are not a result for V1.

**The time limits: passed.** A fit of the small network A2 may take at most 120 seconds, and a fit of the sequence network A3 at most 240 seconds (Technical section 19). All 36 network fits of stage S2 took between 10.9 and 27.8 seconds each. No fit was stopped.

**The forward-pass check: passed.** The final models are to be used later by a short program that needs only NumPy, the standard Python package for arrays of numbers, and not the network library. The plan requires this program's estimates to agree with the network library's within 0.00001 L/s (Technical section 12). The largest difference was 0.0000000000000041 L/s against the library computing with 64-bit numbers, and 0.0000017 L/s against the model computing with 32-bit numbers.

| Check | Result on the fitting people | Outcome |
|---|---|---|
| Causality test | 46 people, 9,200 rows, largest change 0 | Passed |
| Sensitivity gate | R1 beat R0 in 38 (40 needed); U1 in 41 | **Failed** |
| Expected half-width, V1 | 0.180, above the threshold of 0.10 | Recorded |
| Expected half-width, V2 (in-sample) | 0.072, below the threshold of 0.30 | Recorded |
| Smallest detectable effect, V1 | 0.283, above the limit of 0.20 | **Failed** |
| Time limits | 36 fits, 10.9 to 27.8 seconds | Passed |
| Forward-pass check | largest difference 0.0000017 L/s | Passed |

## How the settings were chosen inside the fitting people

**How folds work.** The 48 fitting people are divided into six folds of eight people each, listed in `ALLOCATION.json`. A model is fitted on five folds and then makes estimates for the people of the sixth fold, whom it has not seen. This is done six times, so that each fold is left out once. Each person's fold error is that person's average error from the time their fold was left out. The fold error of a rule or model is the mean of these per-person errors over the 41 people with enough rows. The same folds were used to choose every setting and to choose M\*. So these numbers are fold errors on fitting people. They are not test results, and they say nothing about people outside these 48.

| Rule or model | Setting chosen in the folds | Fold error (L/s, mean over 41 fitting people) |
|---|---|---|
| R0, always zero | none | 0.5664 |
| R1, two fixed gains | none | 0.3603 |
| R1d, two gains with a delay | delay D = 0 rows | 0.3603 |
| A1, linear model | penalty k = 0.1 | 0.3500 |
| A2, small network | 50 tape steps (2.0 seconds) | 0.3261 |
| A3, sequence network | one setting | 0.2998 |

The choices were made by the plan's rules (Technical section 13): each setting by the lowest fold error, and M\* by the rule given in the last item below.

- **A1's penalty.** A1's weights, the numbers by which it multiplies the tape steps, are kept small by a penalty whose strength is set by a number k. The values k = 0.1, 1, 10, 100 and 1000 gave fold errors of 0.3500, 0.3568, 0.4091, 0.5243 and 0.5614 L/s. The weakest penalty, k = 0.1, had the lowest error.
- **A2's history.** A2 could read the tape steps of the last 1.0 second (25 steps) or the last 2.0 seconds (50 steps). 50 steps gave 0.3261 L/s and 25 steps gave 0.3470 L/s, so 50 steps were chosen.
- **R1d's delay.** R1d is R1 with the tape change read up to 25 rows earlier. Its fold error rose steadily with the delay, from 0.3603 L/s with no delay to 0.4079 L/s with a delay of 25 rows. So no delay was chosen, and R1d is then the same as R1.
- **The chosen model M\*.** The plan picks the simplest candidate, in the order A1, A2, A3, whose fold error is at most 1.01 times the lowest of the three. The lowest was A3's, 0.29980 L/s, so the limit was 0.30280 L/s. A1 (0.34998) and A2 (0.32605) are above it, so M\* is A3.

**The final fits.** After the folds, the final models were fitted on the 41 fitting people with enough rows (deviation 2). R1's two final gains are 0.7319 for the chest and 0.2530 for the belly, in L/s for each millimetre of change over 20 rows. R1d, with no delay, has the same gains. A2 and A3 were each fitted three times, once with each of the plan's three starting numbers for the random draws, called seeds. So were the four twins of M\*, which are M\* fitted again with one thing changed: C-stale, with tape readings 4.0 seconds older; C-nosize, without the body-size values; chest-only; and belly-only. Together with the 12 fold fits of A2 and the 6 of A3, that makes 36 network fits, the full number the plan allows. U1 was fitted for each of the 48 fitting people on that person's own first 6,000 rows, and it could be fitted for all 48.

## What this outcome shows and what it does not show

**What it shows.** The comparison that was fixed in advance could not be run with the sensitivity the plan required. Two checks, written before any recording was opened, failed on the fitting people. For that case the plan says to stop and to leave the test people unopened, and that is what was done.

**What it does not show.** It does not show that the tapes cannot estimate airflow, and it does not show that they can. No test person was scored, neither V1 nor V2 has a verdict, and none of the labels that a verdict can carry applies. The fold errors in the previous section are not evidence for or against either verdict: the same fitting people were used to choose the settings and M\*, and the numbers have no interval.

**What the failed checks mean under the plan.** The plan reads a failed sensitivity gate as a fault in the pipeline, the chain of code that turns recordings into estimates, and not as an answer to the study's question. The smallest detectable effect of 0.283 means that, with the spread of d seen in the folds, the smallest average effect that V1 could detect on 32 test people with 80% power is 0.283: nearly three times V1's threshold of 0.10, and above the plan's limit of 0.20, above which the work returns to the lead. The separate reviewer recomputed both checks with code of their own and got the same results, so neither failure comes from a difference between two ways of programming the written rules. Which step of the pipeline, or which rule, each failure traces back to was not examined further, because the lead decided that nothing would be changed or run again under version 1. The facts on record are the ones given above: 7 of the 10 people who do not beat R0 with R1 count so by the plan's rule; persons 6, 42 and 62 have small swings of airflow; U1 beats R0 in all 41 people who were scored; and two people with large negative values of d make up most of the spread behind s.

## The test people and any later version

The 64 recording files of the 32 test people (530,384,910 bytes) have not been downloaded or opened. The private log of requests has had no new entry since the end of stage D1, at 12:37:48 UTC on 1 December 2026. The downloader will not fetch a test person's file without a file called `FREEZE.json`, which records the frozen models and names this plan (Technical section 20). No such file exists. In trial runs after stage S2, made with the network switched off and in a mode that makes no request, the downloader refused with the message "seal C2: there is no FREEZE.json in this folder".

The test people are kept back. Any later use of them needs a new version of the plan, sealed on the public main branch before any of their files is downloaded. The rules of version 1, including the downloader's rule for the test people's files, stay as they were sealed at C1.

The plan of version 1 says, in its list of limits (Technical section 23, "No reserve"), that after this study the 80 people are spent for confirmatory tests, which are tests whose plan is fixed before the data are seen, and that any later method tried on them is exploratory: its results are labelled as coming from a method that was not fixed before the data were seen. The recordings of the 48 fitting people have been read at stages S1 and S2, and the results on this page are known to anybody who writes a later version. How a later version labels its results is for that version's own plan to state.

## Where the records are

**In this folder, on the branch `chest-belly-airflow` of the repository.** The plan as sealed at C1, unchanged since then except for one reworded line of its machine-readable form (deviation 3) ([Technical edition](PROTOCOL.md), [Simple edition](PROTOCOL-SIMPLE.md), [machine-readable form](PROTOCOL.json)); the split of people; the deviations ([Technical edition](DEVIATIONS.md), [Simple edition](DEVIATIONS-SIMPLE.md)); the program that ran stage S2, `run_s2.py`, and its tests (commit 7d5bd64); and this page with its [Technical edition](OUTCOME.md).

**The data credit.** The page [NOTICE.md](NOTICE.md) credits the dataset, gives its licence terms and lists the changes that the plan makes to the data. It stays as it was sealed at C1, because `PROTOCOL.json` lists its fingerprint among the files that belong with the plan, and any change to the page would no longer match that fingerprint. Its list of changes includes estimates and error summaries for the 32 test people; under version 1 none of these was computed for any test person. The page also says that it will be brought up to date with the results; for version 1, this page and the deviations page take the place of that update. The values on these pages were computed from the recordings of the 48 fitting people, and the dataset's attribution under the CC BY 4.0 licence, given in `NOTICE.md`, applies to them.

**In the study's private records, outside the repository.** `S2-STOP.json`, the record of the stop and of the deviations; `S2-RECORD.json`, which gives every number of stage S2 with the command and the file it came from; `FOLD-TABLES.json`, the fold tables; the outputs of the run, `run/FOLDS.json`, `run/FINAL.json` and `run/GATES.json`; the log of how busy the CPUs were and the log of commands, together with the helper script, `run_stage.sh`, that started each part of stage S2, wrote the log of how busy the CPUs were, and entered each part's command and how it ended in the log of commands; and the notes and code of both rounds of the freeze review.

**Not published.** The fitted weights, the numbers inside the fitted models, are 513 files of NumPy arrays: 246 from the fold fits and 267 from the final fits. They stay private, and so do the fold tables. The plan lists both among the files to be published at the seals (Technical section 22), and it names no seal for them before seal C2, which was not made. The fingerprint of every weight file is in the private records. The private files that hold the fold tables, the results of the checks and those fingerprints have the fingerprints below, so that anything published later can be checked against this page.

| Private file | SHA-256 fingerprint |
|---|---|
| `FOLD-TABLES.json` (the fold tables) | 7aaae9d65db15e3f100b64b442fc8ae6fe54e2f8dacce6732a7d9e09201a2dd2 |
| `run/FOLDS.json` (the fold fits, with the fingerprint of each fold weight file) | e2ab0237de12ec88c9d35f4d558687f09dccc0c66adb0c6a2b177f3f1d8cec5b |
| `run/FINAL.json` (the final fits, with the fingerprint of each final weight file) | 97f1f9cf3213af8bbcff13ae42b3e2ad0be843e2ee9f41adb8bc0d66fbc305c4 |
| `run/GATES.json` (the results of the checks) | b6f95e04d4caff3d9c6f37dbbf26fcb5701582ee958d6f9e14f483a45108b8f5 |

No recording, no waveform, no estimate for single rows and no copy of the dataset's subject table is in this folder.
