# Chest and belly tape measures and device airflow: deviations

Simple edition. [Technical edition](DEVIATIONS.md) · [Outcome, Simple edition](OUTCOME-SIMPLE.md) · [Protocol, Simple edition](PROTOCOL-SIMPLE.md) · [Protocol, Technical edition](PROTOCOL.md) · [Data credit](NOTICE.md)

This page lists the deviations of the study: the points at which the work, after seal C1, differed from the written plan. The Technical edition governs wherever this text differs from it. Times are given in UTC, the world reference time.

## What a deviation is and why it is listed

The study follows a protocol: a plan that was written down and published before any test person's recording was opened, so that nobody can adjust the test after seeing how it turns out. The plan was fixed in steps called seals. A seal is a commit, one recorded set of changes, on the public main branch of the project's repository, the line of versions that the public sees. Seal C1 is commit 2691f44. It fixed the plan together with the numbers measured at stage S1 on the 48 fitting people, the people whose recordings may be used to set numbers and fit models. Stage S1 came before seal C1: in it the numbers that the plan had left open were set from those people's recordings, the program code was written and tested on invented data, and the time of one fit of each model was measured. The other 32 people are the test people. Their recordings stay unopened until the models are frozen, a step explained under "Where the study stands" below, and are then used only for scoring.

After C1, the plan says, every change is a numbered deviation. It is listed on this page with a number, its reason and its time (Technical section 18 of the protocol). A reader can then see each point at which the work differed from the plan, and judge whether it matters.

The plan itself has not changed since C1, except for the wording of one line of its machine-readable form (deviation 3). Its Technical edition, `PROTOCOL.md`, and its Simple edition, `PROTOCOL-SIMPLE.md`, are the same files as at C1, and its machine-readable form, `PROTOCOL.json`, differs from C1 only in that line. `PROTOCOL.json` also lists the fingerprints of ten files that belong with the plan, a fingerprint being the SHA-256 code computed from a file's exact bytes, and each of those files still has its fingerprint. One of them, the page that credits the dataset, `NOTICE.md`, was changed in commit 4df28b9: a paragraph on the outcome, a sentence on the values from stage S2 that this folder holds, and links to both editions of the outcome page were added; stage S2 is explained under "Where the study stands" below. The commit after it put back its exact text of seal C1, before either commit was made public. None of the three deviations below changes a rule, a number or the code. The first records a condition of the run that was not met. The second records how the plan's counts of the people in a fit were read. The third records the reworded line.

## Where the study stands

Stage S2 is the stage in which the models are fitted on the fitting people and checked before they are frozen. Frozen means that the models and every setting are fixed and their fingerprints are published in a file called `FREEZE.json`, seal C2, before the 32 test people's files are downloaded.

Stage S2 ran on 1 December 2026 from 16:48 to 17:27. It used the fitting people only, with the code of seal C1 and one added program, `run_s2.py`, which runs the stage (commit 7d5bd64). It stopped at the checks before the freeze (Technical section 14), because two checks failed. The numbers below come from the fitting people; they are not test results.

- **The sensitivity gate failed.** This check is there to confirm that the code can see breathing at all. Two simple rules have to beat a rule that always answers zero, called R0, in at least 40 of the 48 fitting people. Beating it means having a lower error, the average distance between the estimates and the measured airflow. The first simple rule is R1, which multiplies each tape's change by a fixed number, the same two numbers for everybody; its error for each person is measured in the folds, that is, with numbers fitted on other people. The second is U1, a rule of the same kind, with an added constant, fitted on each person's own first minute of recording. U1 beat R0 in 41 people. R1 beat it in 38, two fewer than needed. Only 41 of the 48 fitting people have at least 15,000 common rows, about 10 minutes of usable recording, and the other 7 count as not beating R0, as the plan says. A row is one line of a recording, and the recording device writes about 100 rows each second; common rows are explained under deviation 2 below.
- **The smallest detectable effect is too large.** For verdict V1, which compares the chosen model with R1, the plan works out in advance the smallest average improvement that the study could detect with 80% power, that is, with an 80% chance of finding it if it is really there. The formula is 0.545 x s. Here s measures how widely the fitting people's values of d spread. Each person's d is 1 minus the chosen model's error divided by R1's error, both measured in the folds, so a d of 0.10 means 10% less error than R1. s is their sample standard deviation: the squared differences from the mean are added up, divided by the number of values minus 1, and the square root is taken. Over the 41 people with enough rows, s is 0.519, so the smallest detectable effect is 0.283. That is above the plan's limit of 0.20, and by the plan's rule the study as planned is then too weak.
- The other checks passed: the causality test, which confirms that no estimate uses a reading from after the moment it is made for, and the time limits, because no fit took too long.

When either of these two checks fails, the plan says the work returns to the lead. That means work stops, the facts are reported to the project lead, nothing changes without the lead's decision, and the test people's files stay unopened. So there is no `FREEZE.json`, no seal C2 has been made, and no test person's file has been downloaded. A separate reviewer, who did not run stage S2, recomputed these checks with code of their own and found the same results. The lead then decided that this stop is the outcome of version 1 of the plan. No rule will be changed, and stage S2 will not be run again. The 32 test people's files stay unopened and are kept back: any later use of them needs a new version of the plan, sealed in public before any of their files is downloaded. The page [Outcome](OUTCOME-SIMPLE.md) reports what version 1 did and what it found.

## Deviation 1: CPUs 8 to 15 were not kept free of other work during stage S2

**Time.** 1 December 2026, during the whole of stage S2, from 16:48:40 to 17:27:13. Other work was measured on these CPUs at 16:48:30, just before the first part started, and in every measurement from 16:56:30 to 17:27:13.

**What the plan says.** The computer's processor is divided into units of work that the operating system numbers as CPUs. The study runs its fits on CPUs 8 to 15. The plan says: "Stage S2 runs with CPUs 8 to 15 kept free of other work" (Technical section 17, item 12, in the passage marked "S1 completion (2 December 2026)"). Other programs on these CPUs can make a fit take longer, and the plan has a rule about fits that take too long (see "Effect on the results" below).

**What happened.** `run_s2.py` runs stage S2 in three parts:

1. `folds`, from 16:48:40 to 16:55:40: the models are fitted six times, each time on five of the six folds (sets of eight fitting people) and checked on the sixth;
2. `final`, from 16:57:00 to 17:07:43: the final models are fitted on all the fitting people with enough rows, together with the twins, which are the chosen model fitted again with one thing changed;
3. `gates`, from 17:08:29 to 17:27:13: the checks before the freeze.

Before each part, the program that started it, a small helper script called `run_stage.sh`, which is kept in the private records and is not part of `run_s2.py`, measured how busy CPUs 8 to 15 were, three times for 10 seconds each. After each part it measured once more for 10 seconds. These measurements were made while no part of stage S2 was running, so any load they found came from other programs. Each number below is the share of the 10 seconds in which a CPU was working rather than idle, read from the operating system's counters, and averaged over the eight CPUs. A free CPU reads close to 0%.

| Part | Three measurements before it | One measurement after it |
|---|---|---|
| `folds` | 0.3%, 0.3%, 7.8% (one CPU at 17%) | 0.1% |
| `final` | 9.8%, 11.2%, 7.9% | 19.8% |
| `gates` | 15.4%, 15.7%, 19.9% | 9.4% |

The program wrote these measurements down, but it did not wait for the load to fall before it started a part. So no part of stage S2 waited for the CPUs to be free. (At stage S1, the second timing run had waited until three measurements in a row found the CPUs less than 15% busy on average.)

Other work, which was not part of stage S2, was therefore already using CPUs 8 to 15 in the ten seconds just before the part `folds` started, and it used them from before the part `final` started until after the part `gates` ended. Nothing was measured while a part was running, so whether other work also ran during the part `folds` is not known.

**Reason.** The computer is shared with other work. That work ran on CPUs 8 to 15 while stage S2 ran, and the program that started each part wrote the load down but did not wait for it to fall before starting.

**Effect on the results.** No effect on the results was found, for these reasons.

- The only rule of the plan whose outcome depends on how busy the computer is, is the slow-fit rule (Technical section 19). It says that a fit of the small network A2 that runs longer than 120 seconds, or a fit of the sequence network A3 that runs longer than 240 seconds, is stopped, and that network's number of training steps is halved. A busy computer could make a fit slower and so trigger this rule.
- No fit came near its limit. All 36 network fits of stage S2 took 10.9 to 27.8 seconds each. The fits of A2 took 10.9 to 14.7 seconds, against a limit of 120 seconds. The fits of A3, which was the chosen model, and of its four twins took 16.9 to 27.8 seconds, against a limit of 240 seconds. The longest fit of each kind took less than one eighth of its limit. The 18 network fits of the part `final`, 6 final fits and 12 twin fits, took 12.8 to 26.7 seconds each. No fit was stopped and no number of training steps changed. The part `gates` fitted no model at all.
- The separate reviewer took the saved weights of the networks, the fitted numbers inside them, and computed the networks' estimates again with code of their own. The errors came out the same as in the run, to within 0.00000000000000011 L/s, a difference of the size of the rounding in the computer's 64-bit numbers.
- One thing was not checked: whether the load changed the very last digits of any network weight. Checking it would need to fit the networks again, and the plan allows only 36 network fits, all of which were used.

**For any later run.** There will be none: the lead decided that stage S2 is not run again under version 1 of the plan (see the [Outcome](OUTCOME-SIMPLE.md) page).

## Deviation 2: the plan counts 40 people in a fold fit and 48 in a final fit; the fits used 33 to 35 and 41

**Time.** Applied throughout stage S2, on 1 December 2026, from 16:48 to 17:27.

**What the plan says.** Before a model is fitted, its inputs are scaled: from each input its mean is taken away and the result is divided by its standard deviation, so that all inputs have a similar size. The plan says where these means and standard deviations come from: they "come from the people of the fit: 40 in a fold fit, 48 in a final fit" (Technical section 12). The Simple edition of the protocol and `PROTOCOL.json` give the same counts, and the Simple edition also says that five folds are 40 people.

The plan says the same about the final models in three more places. Technical section 13, item 3, says: "Final models of every arm are then fitted on all 48 fitting people." `PROTOCOL.json` says, under `fitting.final_models`: "Every arm is fitted on all 48 fitting people." And the Simple edition of the protocol says, in item 3 of "How settings and the final model are chosen": "The final models of every arm are then fitted on all 48 fitting people."

The plan also says, in another place, that a person needs at least 15,000 common rows to be fitted or scored (Technical section 10). Common rows are the rows at which an estimate is made, one in every 4 rows, that pass every quality rule for every rule and model. Stage S1 found that 41 of the 48 fitting people have that many. The other 7, persons 31, 33, 37, 43, 44, 47 and 53, have fewer and are never fitted.

**What was done.** Every fit that is made on a group of people used only those people of the fit who have at least 15,000 common rows. This applies to the scaling numbers, to the weight each person gets in a fit, and to the way the networks draw people while they are trained. Each fold fit leaves out one fold of eight people, and the fold fits that left out folds 1 to 6 used 34, 35, 35, 33, 34 and 34 people. The final fits of R1, R1d, A1, A2 and A3, and of the four twins of the chosen model (C-stale, C-nosize, chest-only and belly-only), each used the 41 people. U1, the rule calibrated on the person, is not fitted on a group of people: each person's U1 is fitted on that person's own first 6,000 rows, and it was fitted for every one of the 48 fitting people. R0, which always answers zero, has nothing to fit.

**Reason.** The rule of 15,000 common rows decides who is fitted. The counts 40 and 48, and the words "all 48 fitting people", would hold only if every fitting person had at least 15,000 common rows, which 7 of them do not. The words "the people of the fit" were followed, and "all 48 fitting people" was read as all the fitting people whom that rule allows to be fitted. The method is the one the plan sealed at C1, and the code was not changed. The separate reviewer computed the scaling numbers from the same people with code of their own and got exactly the numbers that were written.

## Deviation 3: one line of the machine-readable plan was reworded after the outcome

**Time.** 2 December 2026, after the outcome of version 1 was published. The change is in the same commit as this entry.

**What the plan says.** After seal C1, every change is a numbered deviation, listed with its reason and time (Technical section 18).

**What was done.** One line of `PROTOCOL.json`, the machine-readable form of the plan, was reworded. The line says which downloads are allowed. It now begins "The instruction of 27 November 2026, with the admission, covers"; before, it said whose instruction it was. Nothing else in the file changed.

**Reason.** To remove a private quotation from a public file.

**Effect.** None on the study. The line allows the same downloads as before, and no rule, number or result changed. The Technical and Simple editions of the plan did not change, so the fingerprints that `PROTOCOL.json` lists for them still hold. No file records the fingerprint of `PROTOCOL.json`, and there is no `FREEZE.json`. The downloader, `fetch.py`, compares the plan with the public main branch byte for byte, so once this change is public it opens stage D1 as before. The 32 test people stay unopened.
