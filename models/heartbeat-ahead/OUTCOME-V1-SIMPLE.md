# Heartbeat ahead: what a chest belt and an eye tracker add to a 2-second heart-period forecast: outcome of protocol version 1

Simple edition, 5 December 2026; the Technical edition governs wherever the two differ. [Technical edition](OUTCOME-V1.md) · [Record of the second run of step S2](S2-RECORD-RUN2.json) · [Record of the first run of step S2](S2-RECORD-RUN1.json) · [List of downloaded files](MEMBERS-D1.json) · [Deviations](DEVIATIONS.md) · [Plan, Simple edition](PROTOCOL-SIMPLE.md) · [Groups of people](ALLOCATION.json) · [Data credit](NOTICE.md)

This page gives the same facts and the same numbers as the Technical edition, in everyday words. Each term is explained where it first appears.

## The result in short

**The method is not sensitive enough.** These are the fixed words that the study's plan chose, before any data were seen, for this outcome. The Technical edition uses the plan's technical words for it, "pipeline not sensitive".

**What was checked.** The study wanted to know how much a breathing belt helps a computer model forecast the heartbeat. Before any new person could be downloaded, the plan required a check, called the gate, on the development people: the 42 people used to build the models ("The groups of people" below explains all the groups). With the belt, the typical person's forecast error had to be at least 2% lower than without it. The check's number came out at **0.0033** (more exactly 0.0032955). It needed at least **0.0202** (more exactly 0.0202027: the natural logarithm of 1/0.98, explained below). In everyday terms, the belt lowered the typical person's error by 0.33%, not 2%. Put as a ratio, the typical person's error with the belt was 0.99671 times their error without it. The average error was 60.198 milliseconds without the belt and 60.003 milliseconds with it.

**What the result means.** The method was checked and found correct, on every point the checkers looked at. Three investigators, each working on their own, searched for a fault, and a fourth checker, separate from all three, went over their work. A fault here means a mistake in the program, a misreading of the data files, or a rule applied against the plan's own words. They found none that bears on the gate. They reported a difference between the program and the plan's words in a fact about the belt that does not enter the gate (see "Things found that are not faults", point 5). A program written separately, from the plan's words alone, gave the same number as the study's own program.

So "not sensitive enough" does not mean the method is broken. It means that the study's starting assumption did not hold in these 42 people. The assumption was that the belt, which follows breathing, would lower the error of a 2-second forecast by at least 2%. That would have shown that the method can see an effect that is known to exist, before it is used to ask about the eye tracker. Here, with every signal stopping 0.60 seconds before the forecast is made, the plan's method found 0.33%.

**What follows.** As the plan says, the files of the other 102 people were never downloaded, and none will be under this version of the plan. The study's three questions stay unanswered: what the belt adds (the plan calls it P1), what the eye tracker adds (P2), and whether a model carries over to other people without a belt (S1). Nothing was tested on people kept apart for testing, and nothing here is a claim about people in general. This outcome is also not the plan's answer "Bounded no" (the signal adds less than 2%), which needs the test people.

| What | Value |
|---|---|
| People | 42 development people: 20 from experiment 4 and 22 from experiment 5 |
| Forecasting moments used for the belt question | 128,723 |
| The typical person's L (explained below) | 0.0032955 (the record gives 0.0032955172830382) |
| The typical error ratio, with the belt against without | 0.99671 |
| The typical person's error was lower with the belt by | 0.33% |
| The plan's threshold | 0.0202027, which means a 2% lower error |
| How much every person's L would have had to rise for the gate to pass | 0.0169 |
| People whose error was lower with the belt (L above 0) | 28 of 42 |
| People whose error was at least 2% lower with the belt | 5 of 42 |
| People whose error was at least 2% higher with the belt | 4 of 42 |
| Average error when simply repeating the last heartbeat interval (arm 0, nothing learned) | 71.53 milliseconds |
| Average error of arm 1, heart timing alone (penalty k = 100) | 60.198 milliseconds |
| Average error of arm 2, heart timing and belt (penalty k = 10) | 60.003 milliseconds |

The parts below explain each line of this table.

## What the study set out to check

**The heart period.** A heart does not beat like a metronome. Each heartbeat shows as a sharp spike, the R peak, in the ECG (electrocardiogram: the small voltage of the heart, measured on the skin). The time from one R peak to the next is the heart period. It is measured in milliseconds (thousandths of a second) and changes from beat to beat. Part of that change follows breathing: the heart speeds up a little as a person breathes in and slows as they breathe out.

**The question.** A computer model already knows a person's last few heartbeats. The study asks how much better it can forecast the heart period 2 seconds later when it is also given two further signals, one after the other: first a breathing belt around the chest, which measures how the chest wall moves, and then an eye tracker's measures of pupil size, blinks and head movement. A forecast here is a statement about the coming heart period made from earlier signals of the same person. It says nothing about what causes what.

**Why the belt is also a check.** Breathing is known to change the heart period within each breath. So a method that works should find that the belt helps. If the method could not see the belt's help, a "no" for the eye tracker would mean little: the method might simply be unable to see anything. The plan therefore made the belt step a gate: a check, on the people used to build the models, that must pass before anyone new is downloaded.

**The data.** The recordings come from a public collection of recordings (a dataset), the Brain, Body, and Behavior Dataset (BBBD), version 1.2. In its experiments 4 and 5, adults sat and watched short educational videos while an ECG, a chest belt and an eye tracker recorded them. Each person here has six recordings, 252 in all.

**When forecasts are made, and what is forecast.** Within each recording, a forecast is made every half second (0.5 seconds). Each forecast is of the heart period that contains the moment 2 seconds later. The true value comes from the dataset authors' R peaks, which they corrected by hand. The model actually forecasts the change from the last heartbeat interval (I1, the time between the two most recent heartbeats it may use), and its forecast is that interval plus the change.

**The safety gap.** A model may only use signal samples from at least 0.60 seconds before the moment of forecasting. A sample is one stored value of a signal; all signals here are stored at 128 samples a second. The plan calls this 0.60 seconds the safety gap (the Technical edition says guard gap). It leaves room for the way the dataset's authors smoothed the signals, which can smear a later sample slightly backwards in time. A check at step S2 (below) set the gap from the data. With it, the first forecast in each recording is made 33.0 seconds in.

**The two forecasters compared.** The study calls each forecaster an arm. A group of inputs is called a block.

- **Arm 1** uses only the heart's own timing (block H): 12 numbers from the study's own heartbeat detector, which runs on the ECG and uses only past samples. They are the last 8 intervals between detected heartbeats, their average, their spread, their trend (the slope of a straight line through them), and the time since the last heartbeat.
- **Arm 2** uses the same 12 numbers plus 34 from the belt (block B). The belt signal is first filtered to keep only its slow breathing part, between 0.05 and 1 cycle per second (hertz, Hz). The filter runs forward only, so it never uses a later sample. The signal is then divided by its spread over the first 16 seconds of the recording. The 34 numbers are: the average over each of 32 slices of a quarter second (0.25 seconds) in the last 8 seconds; the spread over the last 16 seconds; and how much the belt changed from one sample to the next on average over those 16 seconds, given per second (times 128).

"Spread" here is the standard deviation (SD), a common measure of how far values typically lie from their average.

**The kind of model.** Ridge regression: a straight-line formula in which each input is multiplied by a weight and the results are added up, with large weights discouraged. How strongly they are discouraged is set by a number called the penalty, k, picked from 0.1, 1, 10, 100 and 1000. The plan picks the kind of model, and each arm's penalty, by fixed rules on the development people (below); its rule picked ridge regression. Every person counts equally, however many forecasting moments they have.

**Folds: scoring people the model never saw.** The 42 development people were split into five groups called folds, of 9, 9, 8, 8 and 8 people, as the plan's file of groups (`ALLOCATION.json`) fixes. The fold numbers are given out within each experiment, so each fold takes 4 people of experiment 4 and 4 or 5 of experiment 5. A model is trained on four folds and makes forecasts for the people of the fifth. This is repeated so that every person is forecast by a model that never saw them. A person's result from this is called a fold value.

**A person's error.** For each person, the study takes the size of each forecast's error, squares it, averages the squares and takes the square root. This is the RMSE (root mean squared error): the typical size of that person's errors, in milliseconds. The average of the 42 people's RMSE is the arm's "fold error". Each arm takes the penalty with the lowest fold error.

**Comparing the arms for one person.** For each person, the study takes L, the logarithm of the ratio of arm 1's error to arm 2's: L = ln(RMSE of arm 1 / RMSE of arm 2). The logarithm (here the natural logarithm, ln) turns a ratio into a number that is 0 when the two errors are equal, positive when the belt helps and negative when it hurts. An L of 0.0202 means that arm 2's error is 2% lower than arm 1's; an L of −0.0202 or below means that it is at least 2% higher.

**The typical person.** With 42 people, one or two extreme people could drag an average a long way. So the plan uses a measure of the typical value called the Hodges-Lehmann estimate (HL). Take every pair of people, and each person paired with themselves, and average their two L values: for 42 people that gives 903 averages. The typical value is the middle one of these.

*Example (made-up numbers, not results).* Three people have L values of 0.04, −0.01 and 0.10. The pairwise averages are 0.04, −0.01 and 0.10 (each person with themselves) and 0.015, 0.07 and 0.045 (each pair). The middle value of these six numbers lies halfway between 0.04 and 0.045, so the typical L is 0.0425: a typical error about 4% lower with the belt.

**The gate's rule.** The typical development person's L, on the set of forecasting moments used for the belt question, had to be at least 0.0202. The plan calls such a set of moments a mask; this one is mask M1, and the eye-tracker question has mask M2. If the gate fails, the plan says to look for a fault using the development people only. If none is found, the study publishes "the method is not sensitive enough" and downloads no test person.

## What was done, step by step

Times are in UTC (Coordinated Universal Time, the world's reference clock), all on 5 December 2026. The date at the top of this page is the local date, 11 hours ahead of UTC (UTC+11).

Some words used in the table. The project keeps its files in a public repository: a collection of files with a dated history of every change. A commit is one saved change in that history, named by a short code such as 0295eb2. A seal is a commit that fixes something publicly before the next step. Zenodo is the public archive that holds the dataset. A fingerprint (SHA-256) is a 64-character code worked out from a file's exact contents; it changes if any byte changes.

| Step | When (UTC) | What happened |
|---|---|---|
| Seal C0 | Commit at 06:50:55 | Commit 0295eb2 made the plan public, with the program, its tests and the download plan, after a separate reviewer had admitted (approved) the plan. |
| Groups, and seal C1 | Groups made once at 06:54:31; commit at 07:02:23 | Commit 8e72901 made the groups public: 42 development, 30 test, 24 transfer-test and 48 reserve people ("The groups of people", just below this table, explains them). A separate reviewer worked out every group and fold again with their own program. |
| First download (D1) | 07:35:52 to 08:16:26 | One run, not restarted. 803 requests to Zenodo, exactly as planned (the limit was 823), for 798 pieces of the archive files, 433,630,180 bytes in all. 2,272 files arrived: 2,268 of the 42 development people and 4 small description files of experiments 4 and 5. A separate checker (08:18 to 08:25) found every request inside what the plan allowed. |
| Step S2, first run | 08:30:56 to 08:31:40 | Stopped by the plan's rules before training any model (next part). A separate reviewer (08:33 to 08:50) agreed. |
| Revision 1 | Decided at about 08:50; files changed 08:54 to 09:20; admitted again 09:22 to 09:40; commit 39a6323 at 09:40:40 | Five changes to the plan, numbered R1 to R5 (next part). |
| Step S2, second run | 09:45:16 to 09:54:24 | Stopped at the gate. |
| Separate review of the second run | 09:59 to about 10:16 (from the times its files were last saved) | A reviewer rebuilt the reading of the files, the checks, the forecasting moments and every ridge model with their own program, and got the same gate number. |
| Fault search | 10:22 to 11:08 | Three investigators, then a fourth checker who put their work together. No fault found. |
| The project lead's decision | About 11:15 | The outcome is "the method is not sensitive enough"; no test person is downloaded; the training-time rule (below) is left open with a stated limit. |

**The groups of people.** Before any recording was opened, a fixed rule split the people into groups. Development people (42) are used to build and check the models. Test people (30) were to be downloaded only after the models were fixed, and used once to score them. Transfer-test people (24, from experiments 2 and 3, which have no belt) were for a separate, secondary check. Reserve people (48) are never downloaded by this study; they are kept for a later study.

**The list of downloaded files.** `MEMBERS-D1.json` gives the fingerprint of each of the 2,272 downloaded files. It also has a field reading `"transfer_part": "fetched"`. That is the download program's starting value; it changes only if the transfer-test part of the second download is stopped. The first download had no transfer-test part: it was not allowed to ask for any transfer-test person's files, and the list holds none.

## The first run of step S2, and revision 1

Step S2 is the step that reads the development people's files, checks them, and then trains and checks the models. Its first run stopped before training any model. Its record is `S2-RECORD-RUN1.json`. The checks found three things about the files that the plan had not foreseen.

1. **The eye tracker's files were slightly longer.** In 168 of the 252 recordings, the eye tracker's files were 3 samples (40 recordings) or 4 samples (128 recordings) longer than the ECG and belt files, and the plan allowed at most 2. The extra length was the same for every person and grew with the video's length: about 86 samples per million (86 ppm). The ECG and belt files had exactly 128 samples for each second of video (128 × D samples, D being the video's length in seconds). The long recordings were left out, so each person kept only 2 recordings, one fewer than a person needs to count.
2. **Blinks did not show as gaps.** During a blink the eye tracker writes zeros. The dataset's smoothing leaves a small ripple ("ringing") around each blink. The plan's range of believable pupil values, its plausible range, reached down to −381.3, so tiny positive values below 1 from the ringing counted as real pupil sizes and cut every blink into pieces of 1 to 3 samples. The check counted a typical 0.0 blinks per minute and, by its rule, treated the pupil file as if it had been filled in (interpolated). With values below 1 counted as missing, the first run's reviewer counted a typical 6.5 blinks per minute.
3. **The head could not be checked.** One check (C-interp) looks for stretches that were filled in with straight lines. It compares the signal's roughness with a "fill level". For the three head values (left-right, up-down and distance), this check could not decide in 40, 23 and 35 of the 42 people. The reason: the fill level included a term of 1.5 × 10^(−5) times the values' typical size, and the head values sit far from zero (typically about 5,000 camera pixels, 2,630 pixels and 650 millimetres). The term therefore grew too large. (A number like 1.5 × 10^(−5) means 1.5 with the decimal point moved five places to the left: 0.000015.)

With both the pupil and the head removed from the eye-tracker inputs (block E), the plan sends the work back to the project lead. The record's stop message is a general one: "C-interp: the belt is interpolated or cannot be checked, or neither pupil nor head can stay in block E". Its second half was the cause; the belt passed its checks. The record also lists believable ranges for the ECG and the belt, which the plan does not define and the program did not use.

**Revision 1.** The lead decided five changes, R1 to R5. A deviation is any change made after the plan was sealed; the list of deviations, `DEVIATIONS.md`, entry 1, gives the fingerprint of every file changed.

- **R1.** An eye-tracker file may be longer than the ECG and belt files by up to 2 samples plus 1 sample per 10,000 samples of the recording, rounded up (2 + ⌈n/10,000⌉, n being the number of samples). The extra samples at the end are cut, with the files lined up at their first sample.
- **R2.** A pupil value below 1 counts as missing: the unit is one pixel of the camera's sensor, and a pupil smaller than one pixel is not a measurement.
- **R3.** For the head, the check's fill level is measured from the values' middle value, as it already was for the ECG and the belt.
- **R4.** The program records how long each model training takes, so that the plan's training-time rule (below) can be judged from the record.
- **R5.** Three wording points; one of them is that the record lists no believable range for the ECG and the belt.

A separate reviewer admitted the revision again; the fingerprint of the machine-readable plan file became 41787d32…39a9. The groups did not change. The revision rests only on properties of the development people's files. No model was trained and no forecast error was worked out before it.

## The second run of step S2: the checks before the gate

Step S2 then ran once more, under revision 1. Its record is `S2-RECORD-RUN2.json`. Every check before the gate passed.

- **File lengths.** No recording was left out (0 of 252): all 42 people kept all 6 recordings.
- **Missing pupil values (check C-code).** The typical blink rate was 6.79 per minute, and a typical 9.34% of pupil samples were missing, so the pupil counted as real data. The check also listed the value 0.0 as a "no data" code for the pupil. This changes nothing, because values below 1 are already missing.
- **Filled-in stretches (check C-interp).** The ECG, the belt and the pupil passed. For head left-right, head up-down and head distance, filled-looking stretches covered more than 1% of the usable samples in 7, 7 and 9 of the 42 people. The limit is more than a fifth of 42, that is 8.4 people. So head distance counted as filled in, and the head left the eye-tracker inputs; only the pupil part stayed. Two extra arms that split the eye tracker into pupil and head (3p and 3h) were dropped.
- **The safety gap (check C-reach).** This check measures how far the dataset's smoothing reaches back in time, for each signal. It found 0.451 seconds for head left-right, 0.470 for head up-down, 0.482 for head distance and 0.291 for the pupil; the ECG and the belt could not be measured this way. The largest, 0.48203 seconds, sets the gap. The rule adds 0.10 seconds, uses at least 0.25 seconds, and rounds up to a multiple of 0.05 seconds, giving 0.60 seconds. The first forecast moment is then 33.0 seconds.
- **The heartbeat detector (check C-detect).** Compared with the authors' R peaks, no person (0 of 42) had more than 2% of beats missed or extra. The study's beats came a typical 25.0 milliseconds before the authors' (from 22.9 to 26.8 milliseconds before, over people). That difference drifted by a typical −1.15 milliseconds per minute within a recording, over the 252 recordings. So the detector needed no repair; the plan reports the difference and its drift and does not correct them.
- **Recording lengths across people (check C-length).** No recording was off (0). So two kinds of comparison that need every recording to start at the start of its video stay in the plan: the swapped twins (the same model fed another viewer's signal at the same moment of the same video) and arm 7 (a forecast from what the video does to everyone's heart period).
- **How many people count (check C-mask).** On the moments used for the belt question, all 42 people counted (a share of 1.0); on the moments used for the eye-tracker question, 39 (a share of 0.929). Both shares are high enough for the plan's rules: no warning, and no return to the lead.
- **Forecasting moments.** 128,723 for the belt question (mask M1) and 94,801 for the eye-tracker question (mask M2).
- **The kind of model.** The plan compares three kinds of model on the eye-tracker arm (arm 3) at 2 seconds. Ridge's fold error was 58.829 milliseconds (with penalty k = 10). A small neural network, a model built from many simple connected units that can learn curved relations as well as straight ones, reached 58.727 milliseconds, 0.99827 times ridge's; the rule needs 0.99 or below. A sequence model, a network that reads the last 16 seconds slice by slice, reached 59.539 milliseconds. So ridge was chosen.
- **The test that no forecast uses the future (causality test).** For each of the 42 people, 200 forecasting moments were drawn. Every sample after the allowed time was replaced by random noise and then removed. No input and no forecast changed at all (largest differences 0). Passed.
- **Other checks.** The saving check (comparing forecasts from the saved model files with the program's own) showed a difference of 0.0 milliseconds, and the program's tests passed.
- **The gate.** The typical person's L was 0.0032955, for 42 people. **Failed.**

**Other facts from this run.** How closely the belt matches itself 16 seconds later (its autocorrelation, from −1 to 1) is −0.0024 in the record: the middle value over the 252 recordings. The plan words it as the middle value over people, which gives −0.0096 using each person's middle value and −0.0137 using each person's average (worked out by the separate reviewer). On the eye-tracker moments, arm 3 (heart, belt and pupil) had a fold error of 58.829 milliseconds and arm 2 (heart and belt) 58.826 milliseconds. This is a fact about the development people, not an answer to the eye-tracker question.

**What the record does not contain.** When step S2 stops at the gate, the program writes no tables of fold errors, no per-person fold values and no fold errors other than those used to choose the kind of model. The per-person numbers on this page come from the separate reviewer's own program, which gives the same gate number to about 12 significant digits (the first 12 digits after the leading zeros agree: a relative difference of about 10^(−12)), and from the investigators' programs. There is no frozen file (the plan's `FREEZE.json`), because step S2 stopped before the freeze, its last part, which fixes the trained models and every setting before any test person is downloaded.

**Training times.** The record gives the time of all 721 model trainings: 650 ridge trainings for the folds, 30 small-network trainings, 15 sequence-model trainings and 26 final ridge trainings. 15 took more than twice as long as the plan's timing test had measured (`TIMING-PROBE.json`). All 15 were the sequence-model trainings used only to choose the kind of model. They took 2.001 to 2.169 times the measured 49.29 seconds. This triggers a rule of the plan; see "The training-time rule" below.

## How the fault search was done

- **What counted as a fault.** A mistake in the program, a misreading of the data, or a rule applied against the plan's own words. "The belt helps less than hoped" is not a fault. Each investigator was told both.
- **Who.** Three investigators worked on their own. Investigator A compared the program with the plan. Investigator B examined the belt signal and how breathing relates to the heart period. Investigator C wrote a new program for arms 1 and 2 from the plan's words alone, without the study's program. A fourth checker, separate from all three, checked their findings and worked out the main numbers again. Before them, the separate reviewer of step S2's second run had rebuilt everything behind the gate number with their own program.
- **When.** A from 10:22 to 10:29 UTC, B from 10:33 to 10:42, C from 10:45 to 10:57, and the fourth checker from 11:01 to 11:08, as their logs of commands show.
- **Data.** Only the 42 development people's files, as downloaded. No file of anyone else exists in the study's data, and the second download never happened. Nothing was downloaded.
- **Rules.** Nothing was adjusted to make the gate pass, and no gate was worked out on a changed method. Every variant below is for description only. The public plan and program (commit 39a6323) and the records of step S2 were not changed. No neural network was trained again.
- **Where the numbers come from.** Numbers marked "record" are in the published records of step S2. All other numbers in this part come from the programs and results of the separate reviewer, the three investigators and the fourth checker. These are kept privately with the project's records and hold summary values of development people only.

## The gate number, worked out again

| Who worked it out | How | Typical L |
|---|---|---|
| Step S2's second run (record) | The study's sealed program | 0.0032955172830382 |
| The separate reviewer | Their own program, written from the plan's words after reading the study's program | 0.003295517283033 |
| Investigator A | Their own ridge models; each person's error equal to the study's within 5.6 × 10^(−12) milliseconds | 0.0032955172830325 |
| Investigator C | A program written from the plan's words alone, using nothing from the study's program; each person's L within 3.3 × 10^(−6) of the reviewer's | 0.0032952780 |
| Investigator C, with two small details set as the study's program sets them | As above; each person's L within 8.2 × 10^(−14) of the reviewer's | 0.0032955172830395 |

The plan's words leave two small details of the heartbeat detector open: how its smoothing filters are run (two equivalent ways that differ only in rounding), and whether a fine-tuning step is used only where it finds a peak. Either reading is allowed. Together they change the gate number by 2.4 × 10^(−7). Investigator B, as a variant, took the heart timing from the authors' R peaks instead of the study's detected beats, with B's own program: the typical L was 0.0029, and the belt helped 27 of 42 people.

## The penalty choice

Each arm's penalty is the one with the lowest fold error. These are the separate reviewer's fold errors in milliseconds; investigators A and C got the same.

| Penalty k | 0.1 | 1 | 10 | 100 | 1000 |
|---|---|---|---|---|---|
| Arm 1, heart timing alone | 60.208 | 60.207 | 60.198 | 60.198 | 61.255 |
| Arm 2, heart timing and belt | 60.024 | 60.015 | 60.003 | 60.027 | 60.970 |

For arm 1, k = 100 (60.1976 milliseconds) is 0.0005 milliseconds lower than k = 10 (60.1981 milliseconds). So arm 1 used k = 100, and arm 2 used k = 10.

**Every way of reading the penalty rule.** Taking every one of the 25 pairs of penalties for the two arms, the typical L runs from −0.0081 to 0.0168. With both penalties between 0.1 and 100, it is at most 0.0058. The highest value, 0.0168, needs arm 1 at k = 1000, its worst penalty, with arm 2 at k = 100. No reading reaches 0.0202.

## The people behind the typical value

- The belt lowered the error for 28 of the 42 people, by at least 2% for 5 of them, and raised it by at least 2% for 4.
- The middle value of L was 0.00324 and the average 0.00121. L ran from −0.0737 to 0.0351.
- The typical value moves one for one when the same amount is added to every person's L. So every person would have needed 0.0169 more for the gate to pass. Put another way: if people are raised to an extreme gain one at a time, starting from the lowest L, the gate is reached only when 11 people have been raised.

**Other forecast distances.** For description only, the reviewer also compared the two arms when forecasting 1, 4 and 8 seconds ahead, on the eye-tracker moments (mask M2, 39 people), each arm with its own chosen penalty:

| Moments and distance | People | Arm 1 (milliseconds) | Arm 2 (milliseconds) | Arm 2 lower by |
|---|---|---|---|---|
| Belt question, 2 seconds (the gate's moments) | 42 | 60.198 | 60.003 | 0.32% |
| Eye-tracker moments, 1 second | 39 | 55.962 | 55.501 | 0.82% |
| Eye-tracker moments, 2 seconds | 39 | 58.998 | 58.826 | 0.29% |
| Eye-tracker moments, 4 seconds | 39 | 61.776 | 61.481 | 0.48% |
| Eye-tracker moments, 8 seconds | 39 | 63.073 | 62.688 | 0.61% |

The belt helped a little at every distance, but nowhere near 2%.

## Investigator A: the program against the plan

- **The belt inputs did not use a later sample in a test on made-up data.** A placed a single spike at 2,640 positions around the last sample a forecast may read (called E). The 34 belt numbers matched the plan's windows at every position. A spike 2,048 samples before E, just outside the 16-second window, left all 34 numbers at zero.
- **The same on a real development recording.** Changing every raw belt sample after E, or only the next one (E + 1), moved none of the 34 numbers. Changing sample E moved exactly the three numbers that should move: the last slice, the spread and the average change.
- **The last allowed sample** was where the plan puts it at all 4,408 moments tested, for safety gaps of 0.25, 0.40 and 0.60 seconds. With the 0.60-second gap the first forecast is at 33.0 seconds, as the plan says.
- **The forecasting moments and the value forecast.** There are 128,723 for the belt question, all on the half-second grid. The value forecast is always the heart period that contains the moment 2 seconds later. That heart period always starts after the moment of forecasting (at least 0.72 seconds after it, typically 1.59 seconds) and at least 1.32 seconds after the last sample a forecast may read. No heartbeat confirmed after that sample is used, and the belt has no missing or exactly zero sample at these moments.
- **The inputs worked out again.** A's own belt numbers matched the study's within 3.4 × 10^(−11) (a relative difference of 1.1 × 10^(−8)), and A's heart-timing numbers within 1.3 × 10^(−13). The values forecast were identical.
- **The arms.** Arms 1 and 2 use the same moments, the same folds and the same fitting program; whole people are kept out of their own training, and every moment is forecast once.
- **The safety gap.** The plan says the gap comes from "the largest reach found": the rule takes that reach, adds 0.10 seconds, uses at least 0.25 seconds and rounds up to a multiple of 0.05 seconds. The largest reach was head distance's 0.482 seconds (record), which gives 0.60 seconds. The head was later removed from the eye-tracker inputs, but the plan's words do not limit the reach to the signals that stay, so the program follows the text. With the pupil's reach alone (0.291 seconds), the gap would have been 0.40 seconds, and investigator C found that this gives a lower number for arm 2 (below).
- **One corner case.** When measuring the reach, one sample of a gap can enter 1 of the 64 values used as a baseline. That can change only a reach estimate, never a forecast.
- **The belt's direction.** The belt and the heart period move against each other. Their typical correlation (a measure from −1 to 1 of how closely two signals move together) is −0.469, taking the heart period 0.375 seconds after the belt. 242 of the 252 recordings have this sign, and 40 of the 42 people have it in most of their recordings. The two exceptions are sub-39 and sub-43 of experiment 4 (see "A note on the data" below).

## Investigator B and the fourth checker: the belt signal

- **It is the chest belt.** The belt file's description file (its "sidecar") names the column `rawRespiration` and describes it as "raw respiration signal - tension on a belt worn around the chest of the subject", in millivolts (mV). The belt's strongest rhythm is at a typical 0.28 cycles per second (0.28 Hz), and a typical 95.3% of its power lies between 0.05 and 1 Hz, the breathing range. A breath lasts a typical 3.34 seconds. Breath lengths vary by about a fifth: their coefficient of variation, the spread divided by the average, is 0.21. Taking 60 divided by each recording's typical breath length, the breathing rate runs from 8.2 to 24.7 breaths a minute over recordings.
- **It runs on the same clock as the ECG.** The belt also picks up a tiny pulse with each heartbeat. Averaged over many heartbeats, the group's pulse peaks 0.117 seconds after the R peak (worked out by the fourth checker), and 243 of the 252 recordings show it with the group's sign. A pulse at a fixed delay fits the dataset description's statement that the belt and the ECG pass through the same amplifier and share its clock.
- **It is not clipped and has no held values.** In each of the 252 recordings the belt's largest and smallest values each occur only once, and no two neighbouring samples are equal. A clipped signal would sit at its limit for many samples, and a held one would repeat a value.
- **Units.** The sidecars say millivolts for the ECG and the belt. But the ECG's R peaks measure a typical 1,271 units in the files (from 405 to 2,643 over recordings; worked out by the fourth checker), which fits microvolts (µV, thousandths of a millivolt) and not millivolts. The belt, recorded through the same amplifier, may be in the same unit. No input depends on the unit: the belt is divided by its own spread, and the heartbeat detector's thresholds are relative.
- **The filter's delay.** The plan's belt filter uses only past samples, so it delays the breathing rhythm slightly: by 0.086 seconds at 0.28 Hz.
- **Breathing and the heart period.** Typical values over the 42 people. The coherence between the belt and the heart period at the belt's main rhythm is 0.82 (coherence measures, from 0 to 1, how closely two signals rise and fall together at one rhythm). At that rhythm, the heart period changes by 20.5 milliseconds for each unit of the belt's spread. B also estimated the part of the heart period that follows breathing, which this page calls the breathing-locked part: the part that a straight-line formula of the belt, using the belt both before and after each moment, can explain, fitted on the person's other recordings. Its spread is 22.9 milliseconds, against 55.4 milliseconds for the heart period within a recording.
- **How predictable breathing is 2.6 seconds ahead.** The forecast may read the belt up to 0.60 seconds before the forecast moment and must reach 2 seconds after it. A straight-line model of each person, fitted on their other recordings and tested on the one left out, used the 34 belt numbers to predict the breathing signal 2 seconds after the forecast moment (here, the belt filtered to its breathing range and smoothed in both directions). It explained a typical 19.8% of that signal's variation (this share is called R², here 0.198).

B's models for one person at a time (used in the parts below) took the heart timing from the authors' R peaks.

## Investigator C: a separate program

- **Independence.** C's program uses nothing from the study's program. Like the plan, it forecasts the change from the last heartbeat interval, and its forecast is that interval plus the change.
- **The same result.** C found the same 128,723 forecasting moments, the same folds, the same penalties (k = 100 for arm 1 at 60.198 milliseconds; k = 10 for arm 2 at 60.003 milliseconds), the gate numbers given above, and an average error of 71.53 milliseconds for simply repeating the last interval (arm 0).
- **Other ways of giving the model the belt** (for description only, one ridge model for all 42 people, 0.60-second gap, each added to the heart-timing numbers):

  | What the model was given beside the heart timing | Typical L | People helped |
  |---|---|---|
  | Arm 2's 34 belt numbers | 0.0033 | 28 of 42 |
  | Raw or filtered belt samples at a few delays | −0.0010 to −0.0002 | 18 to 21 of 42 |
  | Only the 32 slices of the last 8 seconds | −0.0002 | 20 of 42 |
  | Only the 16-second spread and the average change | 0.0033 | 27 of 42 |

  So in a model shared by all people, all of arm 2's small gain comes from the two slow numbers, the belt's spread and its average change over 16 seconds, which reflect how strongly and how fast the person is breathing. The shape of the last 8 seconds of breathing adds nothing.
- **A smaller safety gap.** With a 0.40-second gap (the pupil's reach alone), arm 2's typical L was 0.0023, lower than with 0.60 seconds.

## Things found that are not faults

1. **Experiment 4, sub-39: the belt is upside down in the released files.** The plan fixed, before any data, that the belt is used as the authors released it, with their sign, and the program applies no sign of its own. So this is a property of the data, not a fault. Its own part below gives the evidence and its effect.
2. **The training-time rule was triggered and its step was not taken.** The program records the times, as revision 1 requires. Halving the training is the lead's step, not the program's, so the program has no fault. See "The training-time rule" below.
3. **The choice of the kind of model followed the plan.** The small network reached 0.99827 times ridge's fold error, and the rule needs 0.99 or below (58.241 milliseconds); the sequence model reached 1.0121 times ridge's (record). The small network's program also matches the plan: two layers of 64 simple units each (of the kind called ReLU); the standard training method Adam with a step size of 0.001; a penalty on the weights but not on the offsets; 512 examples per training step and 4,000 steps (the plan calls the steps "updates"); inputs and target scaled with every person counting equally; examples drawn by first picking a person at random; and the average of three runs with different starting numbers (seeds).
4. **Units.** The ECG's values fit microvolts, not millivolts as the sidecars say. No input changes.
5. **How closely the belt matches itself 16 seconds later** was taken over recordings in the record and over people in the plan's words (see "Other facts from this run" above). All values are near 0, and none enters the gate.
6. **The stop record is incomplete for a fault search.** It holds no per-person fold values, so the search used the reviewer's and the investigators' own programs instead.

## Why the belt adds so little 2 seconds ahead

These explanations come from the fault search, on the development people only, after the gate result. They describe the result; they do not test it. B's models took the heart timing from the authors' R peaks.

**Breathing does change the heart period in these people.** The coherence between the belt and the heart period at the breathing rhythm is a typical 0.82. The breathing-locked part of the heart period has a spread of 22.9 milliseconds, against 55.4 milliseconds for the heart period within a recording.

**But the forecast must reach 2.6 seconds past the last belt sample it may read.** The model may read the belt only up to 0.60 seconds before the forecast moment, and it forecasts the heart period that contains the moment 2 seconds after it: 2.6 seconds in all. A typical breath lasts 3.34 seconds, so 2.6 seconds is about 0.78 of a breath.

**Breathing that far ahead is hard to predict from the belt's past.** For each person, the 34 belt numbers explain a typical 19.8% of the breathing signal's variation 2 seconds after the forecast moment.

**The breathing-locked part is only a small share of what the heartbeat forecast gets wrong.** For each person, B compared the breathing-locked part with the errors of a forecast from the heart's own timing alone. Their typical correlation is 0.33, so the breathing-locked part accounts for only about a tenth of the variation of those errors (0.33 × 0.33 ≈ 0.11). Even the belt around the target moment itself would help only a few per cent. This was tried as a ceiling: an input that uses later samples, which no real forecast could have.

- C gave the model shared by all people the belt at seven moments, from 1 second before to 1 second after the target moment, smoothed in both directions. The typical L was 0.0369, a 3.6% lower error, with 35 of 42 people helped. The average error fell to 58.384 milliseconds, against arm 1's 60.198 milliseconds.
- B gave models for one person at a time the belt smoothed in both directions, from the last allowed sample (0.60 seconds before the forecast moment, t − g) to 3 seconds after the forecast moment (t + 3 s). The typical L was 0.056 to 0.071, depending on which of B's three penalties was used.

**The heart's own recent beats carry little of the breathing-locked part.** In models for one person at a time, each tested on a recording left out of its training, the heart-timing numbers predict a typical 7% of the variation of the breathing-locked part 2 seconds ahead. Adding the belt's past raises this to 26%.

**Within a person the belt's past helps a little; in a model shared by all people, only its slow numbers do.** People breathe at different rates, and their heart period follows their breathing with different delays. A model for one person can learn that person's pattern; a model shared by all people cannot.

- B's models for one person at a time, each trained on the person's other recordings, with each model's penalty chosen by its own fold error: a typical L of 0.0102. The belt helped 28 of 42 people, and 13 of them by at least 2%. The average errors were 55.32 milliseconds without the belt and 54.87 milliseconds with it.
- C's models for one person at a time: a typical L of 0.0090 with penalty k = 10 and 0.0131 with k = 100.
- In B's models for one person at a time, the safety gap hardly matters: the typical L was 0.0080, 0.0084 and 0.0091 with gaps of 0.60, 0.40 and 0.25 seconds (with one fixed small penalty).
- Within a person, the 32 slices alone gave 0.0117 and 0.0130 (C, k = 10 and 100), and the two slow numbers alone −0.0040 and −0.0015. In the model shared by all people it was the other way round: the 32 slices gave −0.0002 and the two slow numbers 0.0033.

**Taken together.** Breathing moves the heart period within each breath. But 2 seconds ahead, with signals that stop 0.60 seconds before the forecast, the belt's past says little about the breathing at the target moment. The breathing-locked part is only about a tenth of what a forecast from the heart's own timing gets wrong. And a model shared by all people can use only the slow features of the breathing. The plan's method found a 0.33% lower error.

## A note on the data: experiment 4, sub-39

In the released files, the belt signal of sub-39 of experiment 4 has the opposite sign to the group's in all six of the person's recordings: it rises where the others' falls. Three separate signs point the same way. The fourth checker found them; investigators A and C found the same sign in the belt's correlation with the heart period.

- **The heartbeat pulse in the belt is upside down.** Its shape correlates with the group's pulse at −0.86 to −0.97. 243 of the 252 recordings have the group's sign. No other person has the opposite sign in all six recordings; sub-43 has it in 3 of 6.
- **The breaths have the inverse shape.** For each recording, the share of each breath spent rising was measured and the middle value over the breaths taken. In each of this person's six recordings, that middle value is 0.67 to 0.72 of a breath. Over all recordings the typical value is 0.43; the 5th and 95th percentiles (the values that 5% and 95% of recordings lie below) are 0.36 and 0.54. 223 of 252 recordings are below 0.5, as for a belt that rises during the shorter in-breath. Two other people of experiment 4, sub-40 and sub-43, are just above 0.5 in all six of their recordings (0.51 to 0.59); sub-39 lies well beyond the 95th percentile.
- **The belt and the heart period move together instead of against each other.** Their correlation at the same moment is +0.47 to +0.58 for this person, against a typical −0.49 for the group.

Investigator B read this person as a slow breather (0.156 Hz, that is 0.156 breaths per second) rather than an upside-down belt. The fourth checker's two signs, the heartbeat pulse and the breath shape, cannot be imitated by a slow or delayed breath, and settle it as an inversion.

**Why it was not corrected.** The dataset's authors set the belt's sign themselves, and the plan fixed, before any data, that the belt is used as released, with the authors' sign. The program applies no sign of its own. Choosing a sign rule for this one person now would be a rule chosen after the gate result. The person was used as released.

**Why it cannot change the outcome.** This person's own L is −0.0028. Leaving the person out gives a typical L of 0.0037. Turning the sign of the person's L round gives 0.0036. Counting the person as helped by an extreme amount gives 0.0042, and doing the same for sub-43 as well gives 0.0044. Turning the belt the right way up wherever it enters, in training and in scoring, gives 0.0049, the largest of these. All are far below 0.0202.

The note is reported here so that the dataset's authors can be told.

## The training-time rule: left open, with a limit on what it could change

**The rule.** The plan says: if a training at step S2 takes more than twice as long as the timing test measured, that kind of model is trained again with half as many training steps ("updates"), recorded as a deviation; if it is still too slow, that kind of model leaves the choice. Revision 1's R4 made the program record each training's time, so that the rule can be judged from the record.

**What happened.** All 15 sequence-model trainings (for the eye-tracker arm, five folds and three seeds, used only to choose the kind of model) took 2.001 to 2.169 times the measured 49.29 seconds (record). No ridge training (at most 1.702 times) and no small-network training (at most 1.694 times) did. The likely cause, which the separate reviewer found, is that other work ran on processors 24 to 31 throughout the step. The computer's processors are numbered, and each physical core, one computing unit of the chip, runs two of them: processors 24 to 31 share their cores with processors 8 to 15, where the study ran. The timing test, by contrast, had run one program on one processor. The rule does not depend on the cause.

**What was not done.** The sequence model was not trained again with 1,500 steps instead of 3,000, and the kind of model was not chosen again. `DEVIATIONS.md`, entry 2, records this.

**Why the outcome could change only in one narrow way.** The gate compares arm 1 and arm 2 of the chosen kind of model. The rule touches only the sequence model, so it could matter only if the sequence model would then be chosen.

- With its full 3,000 steps, the sequence model's fold error was 59.539 milliseconds, 1.0121 times ridge's 58.829 milliseconds.
- To be chosen, it would need 58.241 milliseconds or less (0.99 times ridge's) with half the steps: 2.2% better than it did with twice as many.
- Only then would the gate be worked out again, with sequence models for arms 1 and 2, and it would pass only if their typical L reached 0.0202. Ridge gave 0.0033. No sequence model was ever trained for arms 1 or 2, so there is no recorded number for this second step.

The sequence model was not trained again, so this limit rests on the recorded numbers, not on a new measurement.

## What this shows, and what it does not

**It shows:**

- With signals that stop 0.60 seconds before the forecast, the plan's method, a ridge model shared by all people, did not find a 2% gain from the chest belt 2 seconds ahead in the 42 development people. The typical gain was 0.33% (0.0033 against 0.0202).
- The method does what the plan says, on every point the search covered, and separate programs gave the same gate number.
- The shortfall is large: every person's L would have needed 0.0169 more.

**It does not show:**

- That breathing does not affect the heart period. In these people it does (coherence 0.82).
- That the belt adds nothing. It lowered the error for 28 of 42 people, and by at least 2% for 5.
- Anything about the test, transfer-test or reserve people, who were never downloaded, or about the eye tracker or the carry-over to other people, which were not answered.
- Anything about people in general, an answer at other forecast distances, or what other models or other safety gaps would give.

The fold values come from the same development people whose folds chose the kind of model and the penalties, so if anything they flatter the method. "The method is not sensitive enough" is not a result on people kept apart for testing (held-out people).

## The 102 people who were never downloaded

No file of a test, transfer-test or reserve person was downloaded: the list of downloaded files holds only development people's files and the 4 description files. The second download (D2), which would have made 1,267 planned requests for 1,258 pieces of the archive files, never ran.

| Group | Experiment 2 | Experiment 3 | Experiment 4 | Experiment 5 | Total |
|---|---|---|---|---|---|
| Test | – | – | 14 | 16 | 30 |
| Transfer test | 12 | 12 | – | – | 24 |
| Reserve | 16 | 14 | 8 | 10 | 48 |
| **All** | 28 | 26 | 22 | 26 | **102** |

None of them will be downloaded under this version of the plan. They stay available to a later plan with its own question, which would have to be admitted and made public before any of their files is downloaded. The 42 development people have now also been used for the fault search, so any idea this page suggests can only be explored on them; testing it needs people the models have never seen.

## Limits

- **Development people only.** Every result on this page is a fold value or a description on the 42 development people, who also chose the kind of model and the penalties.
- **One dataset, one laboratory.** Seated adults aged 18 to 57, many of them students, not screened for health conditions, watching educational videos at one college, recorded with one amplifier and one eye tracker.
- **The 2% bar is a judgement.** It was fixed before any data as the smallest gain that counts.
- **The safety gap** of 0.60 seconds came from the head's reach, although the head later left the eye-tracker inputs. This follows the plan's words; a smaller gap gave a lower number (0.0023 at 0.40 seconds).
- **What the search covered.** The fault search covered the points listed on this page. A fault outside them cannot be excluded.
- **The training-time rule is open.** Its limit rests on recorded numbers, not on a new training.
- **Sub-39** was used as released, with its belt upside down.
- **Units.** The ECG's values fit microvolts, while the sidecars and the plan's word list say millivolts; no input depends on the unit.
- **The explanations** of why the belt adds little are descriptions, made after the gate result. Some take the heart timing from the authors' R peaks, and the ceilings use later samples that no forecast may use.
- **The belt** measures chest-wall movement as a voltage, not airflow or lung volume.

## Where the files and records are

**Added to this folder with this outcome:**

- this page and the [Technical edition](OUTCOME-V1.md);
- [S2-RECORD-RUN1.json](S2-RECORD-RUN1.json), the record of step S2's first run, copied byte for byte (fingerprint 5826f099c80ee9a0f35b0d2810d2941a37a1b622f77c995f3ff07d3fde4c032a);
- [S2-RECORD-RUN2.json](S2-RECORD-RUN2.json), the record of step S2's second run, copied byte for byte (fingerprint 9a0970996a30291ed95e2c348df487fffef01b89fc471df5574b796d3351fde4);
- [MEMBERS-D1.json](MEMBERS-D1.json), the fingerprint of every file of the first download, copied byte for byte (fingerprint b52e3baa9204ef67eea0945ae8d653a88be5058948d7f78ae8d33289e1a71cec);
- entry 2 of [DEVIATIONS.md](DEVIATIONS.md), on the training-time rule.

The records hold summary numbers under the dataset's experiment and person labels (for example "4/39" for experiment 4, sub-39). They hold no recording, no signal samples and no table of participants, as the plan allows.

**Already in this folder:** the plan in three files, the download plan and the program that made it, the download program, the group-making program and its result `ALLOCATION.json`, the study's program and its tests, the timing test and its record, and the data credit [NOTICE.md](NOTICE.md).

**Never made:** the frozen file, saved models, tables of fold errors, the video template, the list of the second download's files, the quality report, the score lock and the results file. The steps that would make them come after the gate.

**Kept privately, outside the repository:** the 42 development people's downloaded files; the first download's request log (fingerprint 74bdb3e3ef18304cf97f8f3a5811eea067e58ab681ebd50545ce663887b2f28b) and its state file (fingerprint 3709ea577dded1103507034fa21680e868a4104e4f48f6c628a7e9c6302ddd99); the logs of each step; the separate checks and reviews; the fault search's programs and results; and the project lead's dated decisions.

## Data credit

Every number on this page was worked out from recordings of **The Brain, Body, and Behavior Dataset (BBBD): Multimodal Recordings during Educational Videos**, version 1.2, by Jens Madsen, Nikhil Kuppa and Lucas C. Parra, recorded at the City College of New York and published on Zenodo under the Creative Commons Attribution 4.0 International licence ([dataset](https://doi.org/10.5281/zenodo.24024314); [article describing the data](https://doi.org/10.1038/s41597-026-07215-1)). The licence lets anyone use the data if they credit the authors. [NOTICE.md](NOTICE.md) gives the full credit, the licence and the list of our changes. The records published here are derived from the dataset and keep its credit. The project's own program is given to the public domain under the repository's CC0 1.0 dedication.

## Where the numbers come from

- **The records of step S2** (`S2-RECORD-RUN2.json` and `S2-RECORD-RUN1.json`, published here): the gate number, every check of the second run, the fold errors used to choose the kind of model, the training times, the belt's match with itself over recordings, and the first run's left-out recordings, checks and stop message.
- **The plan** (`PROTOCOL.md` and `PROTOCOL-SIMPLE.md`, as changed by revision 1): the question, the data, the inputs, the value forecast, the training, the gate and the rules for stopping.
- **The file of groups** (`ALLOCATION.json`): the groups, the folds and the planned requests, pieces and bytes of both downloads.
- **The list of downloaded files** (`MEMBERS-D1.json`): the 2,272 files and the 803 requests.
- **The list of deviations and the timing test** (`DEVIATIONS.md` and `TIMING-PROBE.json`): revision 1, the training-time rule and the measured times.
- **The public history of the repository**: the times of commits 0295eb2, 8e72901 and 39a6323.
- **Records kept privately**: the logs of the steps; the separate check of the first download; the separate reviews of both runs of step S2; the results and logs of the three investigators and the fourth checker; and the lead's dated decisions. They give the other times and the per-person, penalty, forecast-distance, belt and breathing numbers; this page names who worked out each one.
- **Worked out on this page from those numbers**: the error ratio 0.99671, the 0.33%, the 0.78 of a breath, the 0.11, the 2.2% and the 3.6%.
