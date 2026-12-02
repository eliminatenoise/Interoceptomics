# Chest and belly tape measures and device airflow: protocol version 2

Simple edition, protocol version 2, 2 December 2026, issued again the same day after its first check by a separate reviewer, with corrections after the later checks and readings listed under "Where this version stands", the last of them on 3 December 2026. [Technical edition](PROTOCOL-V2.md) · [Machine-readable protocol](PROTOCOL-V2.json) · [Version 1 protocol, Simple edition](../PROTOCOL-SIMPLE.md) · [Version 1 outcome, Simple edition](../OUTCOME-SIMPLE.md) · [Data credit](NOTICE.md) · [Deviations](DEVIATIONS.md)

The Technical edition and `PROTOCOL-V2.json` govern wherever this page differs from them. Section numbers in brackets point to the Technical edition. "Version 1" means the plan in the folder above this one, as it was sealed (commit 2691f44; a commit is one recorded state of the project's files, named by a short code), with the one reworded line of its machine-readable plan that its third deviation records.

## What this page is

A protocol is a plan that is written down and published before a test is run, so that nobody can adjust the test after seeing how it turns out. This page is the plain-language edition of such a plan. It states every rule of the Technical edition, in the same order, with the terms explained. It is longer than the Technical edition because it explains what the Technical edition only names.

Three kinds of detail are left to other documents on purpose, and each is named where it would stand:

- **The long fingerprint values.** A fingerprint (SHA-256) is a string of 64 characters computed from a file's exact bytes. This page says which files are fixed by a fingerprint. The strings themselves are in the Technical edition and in `PROTOCOL-V2.json`.
- **The full text of version 1's rules for reading a recording, for deciding which rows count, and for downloading.** Version 2 keeps these rules unchanged. This page gives each of them in short form, and version 1's Simple edition gives them in full under the headings "How a recording file becomes readings", "What the model receives and what it has to tell", "Which rows count" and "Downloading".
- **The seeds of the planning simulations**, the fixed starting numbers of their random-number generator. They are in section 13 of the Technical edition and in `PROTOCOL-V2.json`.

Nothing else that binds is left out. Where this page gives a rounded number, the Technical edition gives the same number, sometimes with more digits.

## Where this version stands

This is the second version of the plan. **It was written on 2 December 2026, after the results of version 1 on the 48 fitting people were known**: how well each model did for each of them, which checks failed, and how much people differed from each other. Every choice in this version was made using those 48 people only. The other 32 people, the test people, have never had their recordings downloaded, so nothing in this plan was or could be adjusted to them. The split into fitting people and test people (the file `ALLOCATION.json`) has not changed, and its fingerprint is the same as in version 1. The models tested here are the ones version 1 built, unchanged. Version 2 trains no network (a network is the kind of model that learns from examples in many small steps).

The plan has been checked several times, and each check led to corrections. This is the order of events.

1. **First check: not accepted.** A separate reviewer read the first draft of this version and did not accept it, for four main reasons. The corrected plan says plainly that version 2 asks a different question from version 1, and how much more likely that makes a good result, and it promises to report version 1's own measure, judged by version 1's own rule, right next to version 2's result. It goes back to version 1's rule that the model must help at least two thirds of the people, instead of "more than half", which had been chosen after the fitting results were seen. It says exactly which of version 1's files have changed since version 1's outcome (five, in wording only). And the label that says what kind of result this is will be copied from the freeze file (explained below), not written by the scoring program. Every number of the Technical edition's sections 1 and 13, and every fact about the fitting people in its sections 5, 11 and 12, was worked out again for the corrected plan, with the version 2 code, and with version 1's own code for version 1's rule, from the fitting people only. The headings of this page carry the same section numbers.
2. **Second check: accepted for the checks before the seal.** A second reviewer accepted the corrected plan for the checks that come before the seal (stage P, described below), and those checks passed. That reviewer, and a separate reader of the checks' record, asked for small corrections. The results must repeat how the question changed and what that does. The plan describes the judge's recomputation by what it computed, without the names of its private files. The checks before the seal also record the plan's own files and the version of the training library (PyTorch, the software with which version 1 trained its networks). They take the fingerprints of the code and of the plan's files when they start and again when they end. The freeze file is written only with the code and the plan's files that those checks ran with, and with the software versions that this plan names. And the plan lists every model that the no-peeking check covers (the check that no estimate uses anything from later in the recording).
3. **The checks before the seal were run again and passed again.** Because those corrections changed the code and the plan's files, stage P was reset and started from the beginning. One run was interrupted before it had written its record or copied anything into the study's folder. The next run went through from the start and passed, and the files it put into the folder were the same, byte for byte, as those of the first passed run.
4. **A freeze review and a reading of both editions.** A reviewer who had not written the plan, had not accepted it and had not run stage P repeated the first two checks of stage P with code of their own and agreed with them. That reviewer noted two things. No reviewer who accepts the plan and no reader had yet covered the final text. And the step that writes the freeze file compared the list of the models' files with its fingerprint, but did not compare each file of the list with its own fingerprint. A separate reader then compared this Simple edition with the Technical edition and the machine-readable plan, and found that the Simple edition left out rules that bind: the stop rules, the conditions for scoring a person, the handling of zeros and ties, the details of the extra results and of the warning flags, most of the rules that the writer completed, and most of version 1's limits. The reader also asked for several terms to be explained and for a few statements to be corrected.
5. **Corrections after that reading, and stage P once more.** This page was rewritten so that it carries every rule. The step that writes the freeze file now checks every file of the models against its fingerprint and refuses a file that the list does not name. The Technical edition and the machine-readable plan were corrected in wording. No recording was read for these repairs. Because the code and the plan's three files had changed, stage P was reset and run again from the start. A run that began before a last correction of wording was stopped by the writer after about 40 seconds, before it had written or copied anything. The run on the corrected text passed, and the files it put into the folder were again the same, byte for byte, as those of the first passed run.
6. **A second reading of both editions, on 3 December 2026.** A separate reader compared the rewritten page with the Technical edition and the machine-readable plan, and found one rule that this page stated differently. This page gave the partner of C-swap (the arm that feeds the model another test person's input) in the order of the split's file, where the rule is the order of the people's keys. The reader also found five small points on this page. The breakdown of the downloader's requests did not add up. One sentence said that a flag is reported if it is raised, where each flag is reported whether it is raised or not. One sentence said that version 2 trains no model of the kind that version 1 trained, where the fact is that it trains no network. One sentence said that every number on this page had been worked out again, where that holds for the sections that item 1 now names. And four terms had no explanation. All six points concern this page.
7. **This issue, 3 December 2026.** Those six points are corrected on this page. The writer also read this page once more, sentence by sentence, against the Technical edition and the machine-readable plan, and made a few statements more exact or more complete from them: what this page leaves out; what the checks before the seal record at their start and at their end (item 2); the freeze reviewer's first point (item 4); the seeds, the length and the processor cores of the third designer's planning fits; the size of the differences in the rehearsals; the word "higher" in the sentence for version 1's rule; which of the figures on two people use the planning value; the commit at which version 1's folder stays as it is; and the rule that a redirect of the dataset page is never followed. The Technical edition's list of what will be published now names the deviations page, which its section on the seals and the machine-readable plan already named. All three files record these events. No recording was read, and no code changed. Because the plan's three files changed, stage P is reset and run again from the start on exactly this text. The review by a reviewer who accepts the plan, the freeze review and the reading of both editions are then made again on exactly this text, before the seal. The project lead keeps their records, outside this folder. Seal C0v2 is written only if all three pass, and only with a stage P that passed on exactly these files.

The plan becomes binding when a separate reviewer has checked and accepted it, and the seal that adds this folder (seal C0v2, below) is on the project's public main branch.

## The study in brief

The study asks how well two tape measures, one around the chest and one around the belly, can tell the airflow at a face mask, for a seated adult whom the model has never seen and without any calibration on that person.

The data are 80 adults from a public dataset on PhysioNet, which is available under the licence CC BY 4.0. Each person sat for one recording of about 20 minutes with a full-face mask while a CPAP machine (a blower that holds a set air pressure in the mask) raised the pressure in steps. A home-built device between the machine and the mask measured the airflow, and two tape measures on spring barrels followed the size of the chest and the belly. The device wrote about 100 lines a second. Each line is called a row on this page.

Version 1 split the 80 people by a fixed rule, before any recording was seen. 48 people are **fitting people**: their recordings were used to build and compare models. 32 are **test people**: their recordings may be downloaded only once the models are fixed and published, and used once, to score them. The split keeps four test people in each of eight groups made of sex and health group (normal, asthmatic, smoker, vaper). These eight groups are called cells.

## What happened in version 1 (section 1)

Version 1 never reached the test people. Before fixing its models it ran checks on the fitting people, and two failed:

- **The sensitivity check.** The simple rule with two fixed numbers (R1, described below) had to beat "answering zero" for at least 40 of the 48 fitting people. It did so for 38. Of the 10 people for whom it did not count as beating zero, 7 counted so by rule, because they had too little usable recording (fewer than 15,000 usable rows). The other 3, persons 6, 42 and 62, breathed with small swings of airflow.
- **The check of how small an effect the test could pick up.** On version 1's own measure, the average improvement, the smallest improvement the test could reliably pick up was about 28% (0.283), and 20% or less was required. The main reason is the spread between people. For two people, persons 62 and 71, the model did much worse than the simple rule. Those two people account for most of that spread (64%).

Version 1's rules said: stop, and do not open the test people. That was done, and the project lead made the stop the outcome of version 1. No model was fixed and no test person's file was downloaded. Version 1's outcome also says that any later use of the test people needs a new version of the plan, sealed on the public main branch before any of their files is downloaded. This page is that version.

Version 1 recorded the facts behind the two failures and did not trace them further. Version 2 does not claim to know more about the causes. It relies only on the facts listed in the section "What was looked at and done before this plan was written".

**What version 2 keeps and what it changes.** Version 2 keeps version 1's data, its rules for reading a recording, its quality rules and its models. It changes four things. The reason for each is in the section "What changed from version 1, and why".

1. **The models are fixed.** The model under test (M\*), the simple rule (R1) and the comparison model for the second question (C-stale) are version 1's final fits. Fitting them again after the results were seen would add room for adjustment.
2. **The main measure changes, and with it the question.** Version 1 averaged each person's improvement. That average can be pulled down without limit by one person for whom the model does much worse, and it can never be pulled up by more than 100%. Version 2 asks about the typical person instead, with an exact test and an exact range, all fixed here in advance. The next section says what this change does.
3. **The minimum for scoring a person.** A test person is scored with at least 3,000 usable rows (about 2 minutes) instead of 15,000 (about 10 minutes).
4. **Two checks become written facts.** The two checks that failed in version 1 have outcomes that are already known. In version 2 they are stated facts and recorded figures on how sensitive the test is. They are not checks that could stop version 2.

With the new minimum, the two-number rule beats answering zero for 43 of the 46 fitting people who have any usable row. That removes the first cause of version 1's stop. The new measure limits the weight of the two people behind the second cause.

## The question has changed, and that matters (section 1)

Version 1's main question was whether, **on average over people**, the model's error is at least 10% smaller than the simple rule's. Version 2's main question is whether, **for the typical person**, the model's error is at least 10% smaller.

These two questions sound alike, and they are different. If the model is somewhat better for most people and much worse for two of them, the average improvement can be small while the typical person still gains clearly. The second question was chosen after version 1's results on the fitting people had been seen, and those results show exactly this pattern:

| Results of the fitting people in version 1's checks | Average improvement over people (version 1's measure) | Lower error for the typical person (version 2's measure) |
|---|---|---|
| The 41 people with at least 15,000 usable rows, whom version 1 would score | 12% | 24% |
| The 46 people with at least 3,000 usable rows, whom version 2 scores | 14% | 26% |

So the two measures differ by about a factor of two on the same people. The numbers 10% (for the main question) and 30% (for the second question) are kept, but they now apply to the typical person and no longer to the average improvement. They are not the thresholds of version 1, and this page does not call them unchanged.

The change makes a "Supported" result much more likely. The fitting people's results can be used to imagine many possible sets of 32 test people (the section "How sensitive the test is" says how). On those imagined sets, each complete rule gives "Supported" this often:

| Rule applied to the fitting people's results | Chance of "Supported" |
|---|---|
| Version 1's own rule: at least 15,000 usable rows, the average improvement at least 10%, version 1's test, and help for two thirds of the people. Under this rule there is also a chance of 0.18 that fewer than 26 of the 32 people can be scored at all. | 0.27, or about 27 times in 100 |
| The same rule, but scoring the people with at least 3,000 usable rows | 0.43, or about 43 times in 100 |
| Version 2's rule | 0.86, or about 86 times in 100 |

These three chances look at the main question alone. The correction for asking two questions, described below, can only lower each of them.

Most of the step from 27 in 100 to 86 in 100 therefore comes from the new design, and not from any new evidence. A model that does much worse for two people pulls the average improvement down, but hardly moves the typical person.

The two versions' figures on how small an effect the test can pick up cannot be compared as if they were on one scale either. Version 1's figure of 28% is about the average improvement. Version 2's figures, given below, are about the typical person.

So that a reader can see what version 1's own rule says, version 1's measure is worked out on the test people as well and reported next to version 2's verdict, with its own label under version 1's rule and with the same prominence. Both editions of the results will also repeat this change of question and its effect. The section "Two answers side by side" gives the rules for that.

## What was looked at and done before this plan was written (section 2)

Everything in this section concerns the 48 fitting people. Nobody on this study has downloaded, opened or searched for a file of a test person. The private log of download requests holds no entry since the download of the fitting people's files ended, at 12:37:48 UTC on 1 December 2026. Version 1's gate for downloading the test people's files stays closed.

| Who, and when | What they saw or worked out, on fitting people only |
|---|---|
| Version 1, 1 December 2026 | The numbers that version 1 set from the fitting people's recordings (with every person's count of usable rows), the tables of each model's error for each person, the final fits, and the results of the checks that failed. |
| A first designer, who put the test's sensitivity first, 2 December 2026 | Fixed the minimum of 3,000 usable rows. Only then scored the five fitting people who have between 3,000 and 14,999 usable rows (persons 31, 33, 37, 47 and 53), with models that had never been fitted on them and with version 1's final models, and scored persons 1 and 62 as a check. The scores are kept in a record that is fixed by its fingerprint. Fitted nothing. Ran simulations of candidate measures. |
| A second designer, who put robustness first, 2 December 2026 | Worked out statistics, results with one person left out at a time, and simulations, from version 1's tables, the check results and those five people's values. Fitted nothing. |
| A third designer, who put the question first, 2 December 2026 | Trained 30 further networks on fitting people, for planning only: the chosen kind of network with two more random starting points (the seeds 20261129 and 20261130), and its stale copy with three (the seeds 20261128, 20261129 and 20261130), in each of the six folds (a fold is one of six sets of eight fitting people; a model is fitted on five folds and tried on the sixth). Each was trained for 10,000 updates (steps in which a network's numbers are adjusted), on processor cores 16 to 19. They are kept in a record that is fixed by its fingerprint. They are not among the models compared here. The section on sensitivity uses them for one extra row and for the planning figures of the second question, and says so. |
| The judge, 2 December 2026 | Chose one design and worked out again every planning figure and simulation that the chosen design relies on, in a private computation, from version 1's fingerprinted records and the two designers' records above. The plan describes this recomputation by what it computed, without the names of its private files. Its four records are fixed by fingerprints. |
| The writer of this plan, 2 December 2026 | Ran the version 2 code on fitting persons 1, 62 and 47. Every error equalled the designers' values exactly, and the fast calculation of M\* differed from the training library's by 0.000000000000001 litres per second. Worked out the main sensitivity figures of the first draft again with the version 2 code. Rehearsed stage P on a private copy of this folder, with the no-peeking check shortened to 2 drawn rows per person. All seven checks passed: the two that repeat recorded numbers (checks 2 and 7) with no difference at all, and the one that compares the fast calculation with the training library's (check 4) within 0.0000000000000041 litres per second. The rehearsal is not the real stage P, and its files stay private. |
| The first reviewer, 2 December 2026 | Read the first draft and worked out its numbers again with code of their own, on fitting people only. Did not accept it, for the four reasons given under "Where this version stands". |
| The writer, for the corrected plan, 2 December 2026 | Worked out again every sensitivity figure and the comparison of the two rules, from the fitting people's results only: version 2's rule with the version 2 code, and version 1's rule with version 1's own code. No recording was read for these numbers. Then rehearsed the corrected stage P, the writing of the freeze file and the checks of the freeze file on private copies, again with the shortened no-peeking check. All seven checks passed three times, once after a reset, with files that were the same byte for byte each time, checks 2 and 7 with no difference and check 4 within 0.0000000000000041 litres per second. The rehearsals found one fault: the step that writes the freeze file asked for answers to the notes that the machine-readable plan keeps beside the lead's four decisions. That was fixed. The rehearsals are not the real stage P, and their files stay private. |
| The second reviewer, 2 December 2026 | Read the corrected plan and its code, worked out its numbers again with code of their own on fitting people only, and accepted it for stage P, with two small points: the results should repeat the change of question and its effect, and this section named private design records. |
| Stage P and a separate reader, 2 December 2026 | The real stage P ran on fitting people only, and all seven checks passed. A separate reader of its record repeated checks 1, 2 and 7 and part of check 6 with code of their own and agreed. The reader noted that the record fixed the code but neither the plan's files nor the version of the training library, and that the plan did not list the models of the no-peeking check. |
| The writer, small corrections, 2 December 2026 | Made the corrections of item 2 under "Where this version stands". No recording was read for them. Because they changed the code and the plan's files, stage P was reset and run again from the start. |
| Stage P again, 2 December 2026 | One run was interrupted before it had written a record or copied anything into this folder. The next run went through from the start, on fitting people only, and all seven checks passed. The files it copied into this folder equal those of the first passed run byte for byte. |
| The freeze reviewer, 2 December 2026 | Had not written the plan, accepted it or run stage P. Repeated checks 1 and 2 with code of their own, on fitting people only, and agreed. Tried the step that writes the freeze file on a throwaway copy outside the repository (the project's store of files with their history) and deleted the copy. Noted that the reviews must cover the final text, and that the step that writes the freeze file checked the list of the models' files but not each file. |
| The reader of both editions, 2 December 2026 | Compared the two editions with each other and with the machine-readable plan. Found that the Simple edition left out binding rules, and asked for the corrections listed in item 4 under "Where this version stands". |
| The writer, corrections after that reading, 2 December 2026 | Rewrote the Simple edition, added the check of every file of the models to the step that writes the freeze file, and corrected wording in the Technical edition and the machine-readable plan. No recording was read. Because the code and the plan's three files had changed, stage P was reset and run again from the start. |
| Stage P once more, 2 December 2026 | A run that began before a last correction of wording was stopped by the writer after about 40 seconds, before it had written a record or copied anything into this folder. The run on the corrected text went through from the start, on fitting people only, and all seven checks passed. The files it copied into this folder again equalled those of the first passed run byte for byte. |
| The second reader of both editions, 3 December 2026 | Compared the two editions with each other and with the machine-readable plan, in the text on which that stage P had passed. Found the one rule and the five small points of item 6 under "Where this version stands", all of them on this page. |
| The writer, this issue, 3 December 2026 | Corrected those six points on this page, read it once more against the Technical edition and the machine-readable plan and made the statements that item 7 names more exact or more complete, added the deviations page to the Technical edition's list of what will be published, and recorded these events in the plan's three files. No recording was read, and no code changed. Because the plan's three files changed, stage P is reset and run again from the start on exactly this text, and the three reviews are made again on it before the seal. The lead keeps their records, outside this folder. Seal C0v2 is written only if all three pass, and only with a stage P that passed on exactly these files. |

So version 2 was designed with knowledge of every fitting person's errors in version 1's checks, of which fitting people the model helps and harms, and of the five extra people's values. Each person's count of usable rows had been public since version 1's protocol was sealed, before the minimum of 3,000 was fixed.

## The questions (section 3)

The questions are about a seated adult of this dataset whom no model has seen, with no calibration on that person.

1. **The decision.** Whether, for the typical person, the error of the fixed model (called M\*) is at least 10% smaller than the error of the simple rule with two fixed gains (called R1). A gain is a number that a tape's change is multiplied by. R1 has two gains, one for each tape, and they are the same for everybody. This decision is called V1, short for verdict 1. It is not version 1's question, which was about the average improvement over people.
2. **The size.** How large each rule's and each model's error is, in litres per second (L/s), and how it compares with always answering zero (called R0).
3. **The failures.** For how many people the model is worse than the simple rule, for how many it is at least 11% worse, and for how many it is worse than answering zero.

A second decision, called V2, asks whether the model's skill comes from the breath that is happening now. It compares M\* with the same model fed tape readings that are 4.0 seconds old (called C-stale). Breathing is regular, so a model with old readings can still follow its rhythm. If the old readings do almost as well, the model's skill may be rhythm alone.

**What a result can and cannot show.** The answers are only for "people like these, on this device". Version 1's limits on wording apply unchanged:

- A tape reads the distance around the chest or the belly. It does not read airflow, and it does not read lung volume.
- The quantity to be told is the airflow in the device at the face mask. Air that leaks at the mask is part of it.
- An estimate is for the same moment as the readings it is made from. It is not a forecast.
- The rule that is calibrated on the person (U1, below) is not an upper limit on what is possible.
- Nothing here is a medical device or a diagnosis.
- Results are never called "validated".

## What is compared (section 4)

Each rule or model that produces estimates is called an arm. Every arm that carries a verdict is fixed exactly as version 1 built it. Version 2 trains no network: version 1 allowed itself 36 network fits, and version 2 allows none.

| Arm | What it is | What it is for |
|---|---|---|
| M\* | The model that version 1's rules chose, a network that reads the tape readings in their order in time. It reads how both tapes moved over the last 5 seconds, where each tape stood within the last 30 seconds, and seven values on the person's size. It is the average of the estimates of three copies trained from different random starting points (the seeds 20261128, 20261129 and 20261130). Version 1 calls this kind of network A3. It was fitted on the 41 fitting people with at least 15,000 usable rows. | Carries both verdicts. |
| R1 | The simple rule with two fixed gains. It takes how much each tape changed over the last 20 rows (a fifth of a second), multiplies the chest tape's change by 0.7318526045166256 and the belly tape's change by 0.25301913976066076 (both in L/s for each millimetre), and adds the two. The two gains are version 1's final fit on the same 41 people. | The rule that M\* has to beat in V1. |
| C-stale | M\* with every tape reading 4.0 seconds older, in its three final copies. | The comparison of V2. |
| R0 | Always answers 0 L/s. | The floor. An arm that cannot beat it has learned nothing about the airflow. |
| A1, A2, R1d, C-nosize, chest-only, belly-only | Version 1's other final fits: a linear model (A1, with its penalty setting k = 0.1), a small network that reads 50 tape steps, in three copies (A2), the two gains with a delay (R1d; the delay that version 1 chose is zero, so R1d equals R1), and M\* fitted without the size values, with the chest tape alone and with the belly tape alone, each in three copies. | Reported without a verdict. |
| U1 | Two gains and an offset fitted on each test person's own first 6,000 rows (the first minute, before any mask pressure). It needs airflow measured on that person, so it cannot be used for a new person. | Reported without a verdict, and used for the warning flag "pipeline doubt". |
| C-swap | The fixed M\* fed another test person's complete input in place of the person's own. The other person is the next test person in the same cell in the order of the people's keys (item 7 under "Rules the writer had to complete"). | Used for the warning flag "schedule leak". |
| Simple variants | R1 and A1 fitted again, by a calculation that has an exact answer, for three other forms of the target that version 1 promised to report: the raw airflow, the airflow with the person's own sensor zero, and the airflow slightly later (20, 50 and 100 rows after the estimate). They are fitted once, at stage P, on the same 41 fitting people. | Reported without a verdict. |

Every file that holds the fitted numbers of a fixed arm (these numbers are called weights) is fixed by its fingerprint in a private record of version 1's run, and that record is fixed by its own fingerprint. The weights of the folds, which are used for the planning figures, are fixed in the same way. At seal C0v2 all of them are published in this folder as NumPy arrays (a common file format for tables of numbers), listed with their fingerprints in the file `WEIGHTS-SHA256.json`.

The weights carry version 1's first two recorded departures from its plan: they were fitted while other work shared the same processor cores, and each fit used the people with enough usable rows (33 to 35 people in a fold fit and 41 in a final fit), fewer than version 1's text had said. Version 1's third recorded departure, one reworded line of its machine-readable plan, touches no weight, no code and no number.

## How a recording is read, and which rows count (section 5)

Version 2 keeps version 1's rules for reading a recording, for the target and for quality, with one exception: the minimum for scoring a person, in the next section. The rules are given here in short form. Their full text is in version 1's Simple edition.

**Reading.** Each person has two files: one with the raw whole numbers from the sensors (counts) and one with the same readings converted to physical units by the dataset's authors. Both have eight columns. A recording is cut just before the first row that was never filled, which the device marked with a negative time stamp. Pressures come from the counts by the authors' fixed conversion, the airflow comes from the difference of the pressure drops in the device's two branches by the authors' formula, and each tape's length comes from the turns of its barrel. Estimates are made at every fourth row from row 9,000 to row 100,000, about 25 a second. These rows are called issue rows.

**The target.** The target is what an arm has to tell. It is the average airflow over the last 20 rows (a fifth of a second) minus the average airflow over the last 6,000 rows (one minute), in L/s, with breathing in counted as positive. Taking away the one-minute average removes a steady stream of air, such as a leak at the mask, which a tape cannot register.

**Checks before a person is used.** Each of the person's two files must have the fingerprint that the split's file records for it. The counts, converted by this study's code, must agree with the authors' converted file: the pressures within 0.0001 cmH2O (centimetres of water, the usual unit for breathing pressures) and the tape steps within 0.001 mm, each on at least 99.9% of the rows. If a later line of a file holds something other than a number in one of its first six fields, the file counts as unreadable. A person whose file is unreadable, or fails the comparison with the authors' file, is left out and listed.

**Marks on rows.** A recording is split where two neighbouring rows lie more than 0.1 seconds apart or go backwards in time. A row is "at a rail" when one of its three pressure sensors is at the end of its range. A stretch of more than 15 seconds in which the pressure sensors show nothing beyond their own noise is marked "device not breathed through". A row at which a tape jumps by more than 1 mm starts a fault zone of one second.

**Usable rows.** An issue row is usable if four things hold: the 20 rows of the target's short average are all free of rails and of the "not breathed through" mark; the 6,000 rows of its one-minute average hold no split and at least 3,000 rows free of those marks; the last 3,400 rows hold no fault zone; and each tape moved by at least 1 mm within the last 30 seconds, and also within the 30 seconds that end 4 seconds earlier. The Technical edition calls a usable row a common row, because the same set of rows serves every arm and both verdicts. All scoring uses usable rows only. None of these rules reads an arm's estimate.

**Flags that remove nothing.** Version 1 also flags rows with a closed shutter and rows with a large body movement. Flagged rows stay in every score, and the errors inside and outside each flag are reported separately.

## Who is scored (section 5)

**The minimum.** A test person is scored with at least 3,000 usable rows instead of 15,000. The minimum for fitting does not change: it stays at 15,000 usable rows. It matters only for the simple variants that are fitted at stage P, which use the same 41 fitting people as version 1's final fits.

**The conditions for scoring a person.** A test person can be scored (the Technical edition says the person is assessable) if three things hold:

1. the person's two files pass version 1's checks before use, described above;
2. the person has at least 3,000 usable rows;
3. the person's errors under R1, under M\* and under C-stale are all real numbers above zero (none is missing, infinite or zero), so that the comparisons below can be worked out.

One set of scored people serves both verdicts.

**The floor.** A verdict needs at least 26 scored test people. With fewer, both verdicts read "Not assessable".

**The reason for 3,000.** Under the minimum of 15,000 usable rows, only 41 of the 48 fitting people qualify. If test people qualify at the same rate, the chance that fewer than 26 of the 32 qualify, so that there is no verdict at all, is 0.176, more than 1 in 6. Under the minimum of 3,000, 46 of the 48 fitting people qualify (persons 43 and 44 have no usable row at all), and that chance is 0.0003, about 3 in 10,000.

3,000 usable rows are 3,000 issue rows. Issue rows lie 4 rows apart, so 3,000 of them span at least 12,000 rows, about 120 seconds at the measured rate of 100 rows a second.

Each person enters the main measure once, whatever their number of rows. A person with few rows has a noisier error. The main measure works with ranks, which limits what one person can do to the result. One extra row of the results (J3, below) gives the main measure on the people with at least 15,000 usable rows, so that the effect of the change can be seen.

## How the main comparison works (section 6)

All of this is fixed now, so that the test people's recordings can be scored once, by rule.

**1. Error.** For each scored person and each arm, the error is the average distance between the arm's estimates and the target over that person's usable rows, in L/s. The distance counts the same whether the estimate is above or below the target. The Technical edition writes this as E.

**2. Each person's result.** For each person, the simple rule's error is divided by the model's error, and the natural logarithm of that ratio is taken. The result is called L. The logarithm makes the scale even-handed: a model with half the simple rule's error and a model with twice its error get results of the same size with opposite signs. A result above zero means that the model had the smaller error for that person. L = 0.105 means that the model's error is 10% below the simple rule's. L = −0.105 means that it is 11.1% above. That is where the "at least 11% worse" on this page comes from: it is the mirror image of "10% lower".

**3. The typical person.** The plan takes every pair of scored people, and each person paired with themselves, and averages the two results of each pair. With n people there are n times (n + 1) divided by 2 such averages. The typical result is the middle value of all of them when they are put in order. When their number is even, it is the average of the two middle values. This figure is called the Hodges-Lehmann estimate, and the Technical edition writes it as HL. It is reported as a typical ratio of the two errors and as a percentage of lower error.

An example with invented numbers shows the difference from an average. Take four people with results 0.3, 0.3, 0.2 and −1.5. Their average is −0.175, which would say that the model is worse. The ten pairwise averages, in order, are −1.5, −0.65, −0.6, −0.6, 0.2, 0.25, 0.25, 0.3, 0.3 and 0.3. The two in the middle are 0.2 and 0.25, so the typical result is 0.225, which says that the model is better for the typical person. One person with a very bad result cannot drag the typical result far. In version 1 two such people dominated the spread.

**4. The test.** The test asks whether the pattern could be chance. It puts the people in order of the size of their result, ignoring its sign, and gives them ranks: 1 for the smallest, 2 for the next, and so on. It then adds up the ranks of the people whom the model helped. If the model made no difference, each rank would be as likely to belong to a helped person as to a harmed one, and the total would lie near the middle of its possible values. This is called the Wilcoxon signed-rank test.

**5. The p-value.** The p-value says how often a total at least this far from the middle would arise if the model made no real difference. It is counted exactly: the code counts every way in which the signs could fall, each rank being plus or minus with a chance of one half, and finds the share of ways whose total is at or below the observed total and the share whose total is at or above it. The p-value is twice the smaller of the two shares, and at most 1. The counting is done step by step over the ranks, in whole numbers.

**6. Zeros and ties.** A result of exactly zero is left out of the ranking and counts as "not helped". People whose results have exactly the same size share the average of the ranks they would have had. The counting is then done on the doubled ranks, which are whole numbers again. No random number is used anywhere in the test or in the range, so anybody who repeats the calculation gets the same answer.

**7. The range.** A 95% range is given beside the estimate. It is the span of values of the typical result that the test would not rule out. The Technical edition, and the fixed sentences of the results, call it the 95% interval. It runs from the k-th smallest to the k-th largest of the pairwise averages. The number k depends only on the number of scored people: it is 99, 108, 117, 127, 138, 148 and 160 for 26, 27, 28, 29, 30, 31 and 32 people. These values come from the same exact counting as the test, for people without ties, and the number of people used to look k up includes those whose result is exactly zero. When there are no ties and no zeros, the range and the test agree exactly: zero lies outside the range exactly when the p-value is below 0.05. For a set of fewer than 6 people no such range exists, and none is given. That cannot happen for a verdict, which needs 26 people, but it can happen for a small set of people in the extra results.

**8. The threshold.** The threshold for the main question is the result that stands for 10% lower error. On the scale of L it is 0.10536, the natural logarithm of 1 divided by 0.9. It is called T1.

## The second question (section 7)

The second question, V2, uses exactly the same steps on a second result for each person: the logarithm of the stale copy's error divided by the model's error. Its threshold stands for 30% lower error. On the scale of the result it is 0.35667, the natural logarithm of 1 divided by 0.7, and it is called T2. The scored people are the same as for the main question.

If V2 is not "Supported", the study makes no statement about whether the skill comes from the present breath, whatever V1 says.

## Two questions, one stricter bar (section 8)

Two tests give two chances of a false alarm. Holm's correction over V1 and V2 keeps the chance of any false alarm at or below 0.05, exactly as in version 1. The smaller of the two p-values is doubled. The larger becomes the larger of itself and the doubled smaller one. Both are capped at 1. As an example with invented numbers, p-values of 0.01 and 0.04 become 0.02 and 0.04. The labels below use these adjusted p-values.

## The possible results (section 9)

Each of the two questions gets one label. The labels are tried in the order below, and the first one whose conditions hold is the label. In these rules, "the threshold" is 10% for V1 and 30% for V2, and "the rule it is compared with" is the simple rule R1 for V1 and the stale copy C-stale for V2. The p-value is the one adjusted by Holm's correction.

- **Not assessable** is tried first: fewer than 26 test people could be scored.
- **Supported** needs three things together. The typical result is at least the threshold. The adjusted p-value is below 0.05, which this page calls "the test finds a difference". And the model had the smaller error for at least two thirds of the scored people, rounded up to a whole person. That is 22 of 32 people, 21 of 31, 20 of 30, 20 of 29, 19 of 28, 18 of 27 and 18 of 26. This third condition is the one version 1 required.
- **Harmed** needs two things together. The rule it is compared with is typically better than the model by at least the threshold, which means that the typical result is at or below minus the threshold on the scale of the result. And the adjusted p-value is below 0.05.
- **Practically no change** means that the whole 95% range lies strictly between minus the threshold and plus the threshold, so that the two errors are within the threshold of each other whichever way the truth lies. For V1 the plan says in advance that this label is out of reach: with about 32 people the range is expected to reach about 0.149 to each side of the estimate, and that is wider than the threshold of 0.105.
- **Inconclusive** is anything else.

The meaning of "Supported" is fixed in advance. It does not mean "at least 10% better with 95% certainty". It means that the best estimate for the typical person is at least 10% lower error, that the test finds a difference, and that the model helped at least two thirds of the people. Whether the whole range lies above 10% is reported separately, next to the label.

| Result | What it means |
|---|---|
| V1 Supported | For seated adults like these, on this device, the typical person's error with the fixed model is estimated to be at least 10% below that of two fixed gains, the test finds a difference, and the model helps at least two thirds of them. |
| V1 Harmed | Two fixed gains have a typical error at least 10% below the model's, and the test finds a difference. |
| V1 Practically no change | The whole range lies within 10% either way. The result of the study would then be the error of two fixed gains, in L/s. Declared out of reach in advance. |
| V1 Inconclusive | These test people do not settle it. With the sensitivity recorded below, a real effect near 10% will most likely give this label. |
| V2 Supported | The skill comes from the present breath: the model's typical error is estimated to be at least 30% below that of the same model fed tape readings 4.0 seconds old. |
| V2, any other label | No statement is made about the present breath. |

**The plain sentences of the results are fixed now.** The freeze file holds one opening sentence for each label of each question. The Simple edition of the results will use them word for word. For the main question they are:

- Supported: "The model fitted on other people beat two fixed gains by at least the 10% that counts, and the test found a difference."
- Harmed: "Two fixed gains beat the model fitted on other people by at least 10%, and the test found a difference."
- Practically no change: "The model and two fixed gains did about equally well: the whole 95% interval lies within 10% either way."
- Inconclusive: "These test people do not settle whether the model beats two fixed gains by the 10% that counts."
- Not assessable: "Too few test people could be scored (fewer than 26), so there is no verdict."

For the second question they are:

- Supported: "The model's skill comes from the present breath: it had at least 30% lower error than the same model fed tape readings 4 seconds old."
- Harmed: "The model fed tape readings 4 seconds old did better than the model fed the present readings. No statement is made about the present breath."
- Practically no change: "Present and 4-second-old tape readings did about equally well. No statement is made about the present breath."
- Inconclusive: "These test people do not settle whether the model's skill comes from the present breath, so no statement is made about it."
- Not assessable: "Too few test people could be scored (fewer than 26), so there is no verdict."

For the main question, the opening sentence is followed by this sentence, whose blanks are filled in when the test people are scored:

> For the typical seated adult like these, on this device, the model had an estimated X% lower error than two fixed gains (95% interval …); it helped A of n people, was at least 11% worse for B, and was worse than answering zero for C.

In it, X is the estimate for the typical person, the three dots stand for the 95% range (which these fixed sentences call the 95% interval), n is the number of scored people, and A, B and C are the three counts described under "What is always reported beside the verdict". If the estimate goes the other way, the sentence says "higher" where it says "lower" here.

## Two answers side by side (section 9)

Because version 2 asks a new question, the results will also show what **version 1's own rule** says about the same test people, for both questions. This is worked out with version 1's own code, exactly as version 1 sealed it:

- **The people.** Only the test people whom version 1 would score: their files pass the checks before use, they have at least 15,000 usable rows (about 10 minutes), and their errors under R1, M\* and C-stale are real numbers above zero, so that the improvement can be worked out.
- **The measure.** Each person's improvement is the share by which the model's error lies below the other rule's error: 1 minus the model's error divided by the simple rule's error for the main question, and 1 minus the model's error divided by the stale copy's error for the second question. The Technical edition writes it as d. The measure is the average of the improvement over those people. The number of people with an improvement above zero is given with it.
- **The range and the test.** Version 1's own 95% range, made by drawing people again and again within each of the eight cells, and version 1's own test, which flips the signs of the people's improvements at random, both with the tables of random numbers that version 1 fixed. Holm's correction is applied over the two p-values.
- **The labels.** Version 1's labels, with the thresholds 10% for the main question and 30% for the second. "Supported" needs an average improvement of at least the threshold, an adjusted p-value below 0.05, and an improvement above zero for at least two thirds of those people, rounded up. With fewer than 26 such people the label is "not assessable".

Version 2's labels are the plan's verdicts. Version 1's labels stand next to them, with the same prominence, so that a reader can see what version 1's own rule says about the same test people. Four rules fix how this is written:

1. The first paragraph of the results, and the summary of their Simple edition, give the main question under version 2's rule and under version 1's rule side by side, each with its own label.
2. The first sentence of the results says whether the two rules agree. If they disagree, it says so and names both pairs of labels. The two forms of this sentence are fixed, with the labels in place of the dots: "Version 2's rule and version 1's own rule agree: the main question reads … under both, and the question about the present breath reads … under both." and "Version 2's rule and version 1's own rule disagree: under version 2's rule the main question reads … and the question about the present breath …; under version 1's rule they read … and …."
3. The plain sentence for version 1's rule starts with the opening sentence of its label. These are fixed as well:
   - Supported: "Under version 1's own rule, the model beat two fixed gains: the average improvement was at least 10%, the test found a difference, and the model helped at least two thirds of the people."
   - Harmed: "Under version 1's own rule, two fixed gains beat the model: the average improvement was 10% or more in their favour, and the test found a difference."
   - Practically no change: "Under version 1's own rule, the model and two fixed gains did about equally well: the whole 95% interval of the average improvement lies within 10% either way."
   - Inconclusive: "Under version 1's own rule, these test people do not settle whether the model beats two fixed gains by the 10% that counts."
   - Not assessable: "Under version 1's own rule, fewer than 26 test people had at least 15,000 usable rows, so that rule gives no verdict."
4. That opening sentence is followed by this one, filled in at scoring, where N is the number of people that version 1's rule requires to be helped:

> Averaged over n people with at least 15,000 usable rows, the model's error was X% lower than that of two fixed gains (95% interval …); it helped A of them, and version 1's rule needs N.

As in the sentence for the main question, this sentence says "higher" where it says "lower" here if the average goes the other way.

On the fitting people's results, version 1's rule gives "Supported" with a chance of 0.27 and version 2's rule with a chance of 0.86, as the section "The question has changed, and that matters" explains.

**The change of question is repeated in the results.** Both editions of the results repeat the change of question in their first section, directly after the paragraph that gives the two rules side by side, whatever the labels are. They say that version 2 asks whether the typical person's error is at least 10% lower, where version 1 asked whether the average improvement over people is at least 10%, and that the new question was chosen after version 1's results on the fitting people had been seen. They say that on those results the average improvement is about 12% (on the 41 people whom version 1 would score) against about 26% lower error for the typical person (on the 46 people whom version 2 scores). And they say that on the same results the chance of "Supported" is 0.27 under version 1's rule against 0.86 under version 2's, a step that comes mostly from the new design and not from new evidence. The Technical edition of the results gives the two tables of that section and the paragraph after them. The Simple edition of the results gives this fixed sentence, which the freeze file holds and which the scoring program writes into the results file together with the other plain sentences:

> This result answers a different question from version 1's. Version 1 asked whether the model's error was at least 10% lower on average over people; version 2 asks whether it is at least 10% lower for the typical person, a question chosen after version 1's results on the fitting people had been seen. On those people's results the average improvement was about 12% over the people version 1 would score, and the typical person's improvement was about 26% over the people version 2 scores. Imagining many sets of 32 test people drawn from those results, version 1's rule gives "Supported" about 27 times in 100 and version 2's rule about 86 times in 100: most of that difference comes from the new design, not from new evidence.

## What is always reported beside the verdict (section 10)

Three kinds of figures stand next to V1 with the same prominence, in both editions of the results. They carry no label.

- **Counts.** Three counts of scored people: those whom the model helped (a result above zero); those for whom the model was at least 11% worse (a result at or below minus the threshold T1, which means that the model's error was at least 1.111 times the simple rule's); and those for whom the model was worse than answering zero (its error was above R0's). Each count has an exact 95% range for the share of such people among people like these. It is called the Clopper-Pearson range, and it is worked out from the binomial distribution, the distribution of a count of yes-or-no cases. The code uses only NumPy and Python's standard library for it and finds each end by halving the search span again and again.
- **Errors.** The average and the middle value, over the scored people, of the error in L/s of R0, R1, M\*, C-stale and U1. For U1 they are taken over the people for whom U1 is available, and the number of the other people is given.
- **The size in L/s.** The typical difference between the simple rule's error and the model's error in L/s, worked out with the same pairwise averages as the main measure, with its 95% range.

## Extra results without a verdict (section 11)

These results carry no label. They are called descriptive rows in the Technical edition.

**Their ranges.** Where one of them has a 95% range, the range comes from drawing people again at random with replacement, which means that the same person can be drawn more than once. This is called a bootstrap. It is fixed in every detail, so that it can be repeated:

1. One table of random numbers between 0 and 1 is made once, with 10,000 lines and one column for each of the n scored people, by NumPy's standard random-number generator started from the seed 20261128.
2. Each line gives one draw of n people. Each of its columns picks one person: the random number is multiplied by n, the fraction is dropped, and the person at that position is taken.
3. The positions count the scored people in version 1's order, starting from zero: the cells in the order in which the split's file lists them, and the subject numbers from low to high within a cell.
4. The figure is worked out for each of the 10,000 draws. The range runs from the value below which 2.5% of the 10,000 figures lie to the value below which 97.5% lie, worked out by NumPy's percentile function with its standard method.

People are drawn from all scored people together and not within cells. The reason is in the table of changes.

- **J1. Version 1's measure on version 2's people.** The average improvement over everybody whom version 2 scores, the people with short recordings included, with version 1's range and version 1's test (the same tables of random numbers as in version 1) and the number of people with an improvement above zero. This row shows what the lower minimum alone does. It is not version 1's own rule, which uses the people version 1 would score and stands beside V1. The row carries this label: "version 1 statistic on version 2's assessable people, no verdict (version 1's own rule is reported beside V1); its test rejects about 10% of the time at a true mean d of zero on the fitting shape". Its last part says that, on the fitting people's pattern, version 1's test gives a false alarm about 10 times in 100 where 5 in 100 are intended.
- **J2. A trimmed average.** The average of the people's results after leaving out the most extreme fifth at each end. The number left out at each end is one fifth of the scored people with the fraction dropped: 6 of 32. It is given with its bootstrap range.
- **J3. The main measure on long recordings.** The typical result, the exact p-value (without Holm's correction) and the range, on the scored people with at least 15,000 usable rows. The people with 3,000 to 14,999 usable rows are listed separately with their results.
- **J4. Stability against two people.** The label of V1 worked out again without the two people with the largest results, and once more without the two people with the smallest results. Each time Holm's correction is applied with V2's unadjusted p-value, the floor of 26 is not applied, and "two thirds" is taken of the people who are left. If several people have exactly the same result at the cut, people leave in version 1's order: among the largest results the later person leaves first, and among the smallest the earlier person leaves first.
- **J5. Small breaths, stated in advance.** On the fitting people, the model helped less, or did harm, where the airflow swung little. A person's error under "answering zero" (R0) is a measure of how much that person's airflow swings. Across the 46 fitting people, the people's results and their R0 errors rose together with a rank correlation of 0.45 (Spearman's correlation, which compares the two orders of the people; 0 would mean no link and 1 a perfect one). The typical result was −0.43, in favour of the simple rule, for the 5 people whose R0 error was below 0.30 L/s, and +0.36, in favour of the model, for the 41 at or above. On the test people the results give the same rank correlation, and the typical result with the number of people and the number helped, separately for people with an R0 error below 0.30 L/s and for those at or above. This row tests nothing. A test of this idea would need new people.
- **J6. Everything version 1 promised to report, unchanged.**
  - The error in L/s of every arm: average, middle value, and the bootstrap range of the average.
  - The share of the gap between R1 and U1 that M\* closes. This is expected to read "not defined", because on the fitting people U1 was not better than R1: the middle value of U1's error divided by R1's error was 1.048, and U1 beat R1 for 13 of 41 people.
  - Errors by pressure step.
  - Errors inside and outside the shutter flag and the movement flag.
  - Errors by sex and by health group, as group averages only.
  - The raw form of the target, and the form with each person's own sensor zero.
  - The estimates of the airflow 20, 50 and 100 rows later, labelled as forecasts.
  - R1d, C-nosize, chest-only and belly-only.
  - The number of issue rows that each quality rule removes.

A method that is tried after a test result has been seen is a new method, and it is labelled exploratory. Exploratory means that it was not fixed in a plan before the data were seen.

## Warning flags (section 12)

Two flags are worked out on the test people. A flag never changes a label. Each flag, raised or not, is reported next to every result.

- **Pipeline doubt.** The pipeline is the chain of code that leads from the downloaded files to the errors. U1, the rule calibrated on the person's own first minute, should beat answering zero for nearly everybody. If it does so for fewer than 80% of the scored test people, rounded up to a whole person (26 of 32, 21 of 26), something in the pipeline may be wrong, and the flag is raised. For a person with too little valid recording in the first minute (fewer than 500 valid rows among the first 6,000), U1 is "not available", and that counts as not beating zero. This flag replaces version 1's sensitivity check as a check of the pipeline. On the fitting people with at least 3,000 usable rows, U1 beat answering zero for 45 of 46, and R1, fitted on other people, for 43 of 46.
- **Schedule leak.** C-swap gives the model another test person's input. It should not beat answering zero. The flag is raised if it beats answering zero clearly, which means that the whole 95% range of the typical result of R0 against C-swap is on C-swap's side. That result is the logarithm of R0's error divided by C-swap's error, both taken on the rows that are usable for the person and for the partner, over the scored people who have at least 3,000 such rows. The range is the exact range described under "How the main comparison works". With fewer than 6 such people no range exists, and the flag reads "not computable". A raised flag would suggest that the model follows the timetable of the session, which is the same for everybody, and not the person's breathing.

## How sensitive the test is (section 13)

The plan writes down in advance how well the test can work. These figures are written into the freeze file. They are records and not checks: none of them can stop version 2.

**Where the figures come from.** They come from 46 results of fitting people with at least 3,000 usable rows, each from a model that had not been fitted on that person and that was trained from one random starting point. 41 of them come from version 1's fold tables, a record fixed by its fingerprint. The other five (persons 31, 33, 37, 47 and 53) come from the saved weights of each person's own fold, and check 7 of stage P works them out again with the version 2 code. The typical result of these 46 is 0.296, and 35 of the 46 are above zero. The imagined test sets are drawn from these 46 results with replacement, and for drawing of that kind the typical result is 0.295. That is the planning value used below: a typical ratio of the model's error to the simple rule's of 0.744, or about 26% lower error. The Technical edition writes this planning value as θ.

**How the imagined test sets are made.** Each imagined test set first gets a number of scored people: each of 32 people qualifies with a chance of 46 in 48, and sets with fewer than 26 scored people count as "Not assessable". That many results are then drawn at random, with replacement, from the 46. All of them are shifted by the same amount so that the true typical result has a chosen value, which the Technical edition writes as δ. A very small random amount (with a standard deviation of 0.000000001; the standard deviation measures how far values spread around their average) is added to each, only to separate the equal values that drawing with replacement creates. The labels are then worked out with the rules of this plan, the two-thirds rule included, for the main question alone and without Holm's correction. Holm's correction can at worst halve the p-value that is allowed, from 0.05 to 0.025, and figures for that worst case are given separately. Each figure rests on 20,000 imagined sets, or on 6,000 for each step of 0.01 where a threshold of sensitivity is searched for. Every imagined set is worked out with the version 2 code. The writer worked out every figure below again for the corrected plan, on fitting people only, and the record of that is fixed by its fingerprint.

| Figure | Value |
|---|---|
| Chance of "Supported" if the true typical result is the planning value (26% lower error) | 0.86. With exactly 32 scored people 0.85, with exactly 26 scored people 0.80, and in Holm's worst case 0.82. |
| Chance of "Supported" at three quarters of the planning value, and at half of it | 0.68 and 0.37 |
| Chance of "Supported" if the true improvement is exactly the threshold of 10% | 0.20 |
| Chance of "Supported" if the model makes no difference | 0.026, under 3 in 100 |
| Smallest true improvement that gives "Supported" 80 times in 100. This page calls it the 80-in-100 figure, and the Technical edition calls it the detectable effect. | A typical result of 0.27, which is 24% lower error |
| True improvement that gives "Supported" 50 times in 100 | 0.17, which is 16% lower error |
| The 80-in-100 figure in Holm's worst case | 0.29, which is 25% lower error |
| The 80-in-100 figure with exactly 26 scored people | 0.30, which is 26% lower error |
| What the two-thirds rule costs, against "more than half" on the same imagined sets | The chance of "Supported" at the planning value is 0.86 where "more than half" would give 0.90. At exactly 10% it is 0.20 where it would be 0.27. With no difference it is 0.026 where it would be 0.029. The 80-in-100 figure is 0.27 where it would be 0.25, and the 50-in-100 figure is 0.17 where it would be 0.16. |
| If the model makes no difference: how often the test finds a difference in either direction, and how often the 95% range holds the true value | 0.051 and 0.949. The intended values are 0.05 and 0.95. |
| If the model makes no difference: chance of "Practically no change" | 0.001 |
| How far the range of V1 reaches to each side of the estimate (the middle value over the imagined sets) | 0.149 on the scale of the result. With exactly 32 scored people 0.145, and with exactly 26 scored people 0.163. |
| Chance that the whole range lies above the threshold of 10%, at the planning value | 0.66 |
| Chance of "Not assessable", worked out exactly | 0.0003 if people qualify at the fitting people's rate of 46 in 48. 0.015 if they qualify at 44 in 48. 0.176 under version 1's minimum of 15,000 usable rows, at 41 in 48. |
| A check with a different way of drawing, in which each drawn result is also blurred a little (by a random amount with a standard deviation of 0.05) | The chance of "Supported" at the planning value is 0.86, and the test finds a difference 0.049 of the time when the model makes none. |

The plan goes back to "two thirds helped" although it costs some sensitivity, because the looser rule "more than half" had been picked after the fitting results were seen.

**The same figures from other starting points.**

- On the 41 fitting people with at least 15,000 usable rows alone, the planning value is 0.271, the chance of "Supported" is 0.76, and the 80-in-100 figure is 0.31, which is 27% lower error.
- On the results of 44 fitting people from the third designer's planning fits, each the average of three copies as M\* is, the planning value is 0.329 (a typical ratio of 0.720), the chance of "Supported" is 0.93, and the 80-in-100 figure is 0.24, which is 21% lower error, or 0.27, which is 24%, in Holm's worst case.
- With both questions together and Holm's correction applied as it will be, on the same three-copy results taken person by person: the chance of "V1 Supported" is 0.93. It is 0.91 if the true effect for V2 is half of what the fitting people showed, and 0.79 if in addition the true effect for V1 is three quarters of the planning value.

**The second question.** Version 1's records hold no error of C-stale for a person on whom it had not been fitted. The figures for V2 therefore come from the third designer's planning fits of the model and its stale copy (44 people, three copies each), which were made for planning only. On them the planning value for V2 is 0.613: the model's error was typically 0.54 times the stale copy's, about half. In Holm's worst case the chance of "V2 Supported" is 0.995 at that value, 0.89 at three quarters of it, and 0.50 if the true improvement is exactly the threshold of 30%. The 80-in-100 figure in Holm's worst case is 0.44, which is 36% lower error. The range of V2 reaches 0.155 to each side of the estimate (the middle value over the imagined sets), which is less than the threshold of 0.357. The two-thirds rule makes no difference for V2: on these results the model beat its stale copy for 40 of the 44 people.

**How much two people matter.** These figures use the results of the 41 fitting people with at least 15,000 usable rows. The first of them also uses their planning value, 0.271.

- If the 32 imagined test people are drawn without persons 62 and 71, the two fitting people whom the model harmed most, the chance of "Supported" under version 2's rule is 0.90. If both are among the 32, it is 0.74. With the two-thirds rule, two people whom the model harms take away two of the helped people that "Supported" needs.
- When one fitting person at a time is left out, the typical result stays between 0.260 and 0.291. Version 1's average improvement moves between 0.103 and 0.172.
- The two most extreme people account for 64% of the spread of version 1's improvement and for 37% of the spread of version 2's result. Spread is measured here by the sum of the squared distances from the average.
- Version 1's test, with its own table of 100,000 lines of random signs, finds a difference 0.101 of the time when the true average improvement is zero and the results have the fitting people's pattern, and 0.097 of the time in the model's favour. The intended value is 0.05. This figure rests on 20,000 imagined sets of 32 people.

**What this means.** Version 2 gives "Supported" 80 times in 100 if the typical person really has 24% lower error, and 50 times in 100 at 16%. **Version 1 aimed at a test that could reliably pick up an average improvement of 20% or less. That aim is not met.** Version 2's own figure, 24% for the typical person, is above 20% as well, and it measures something different. A real improvement near the threshold of 10% will most likely read "Inconclusive". The planning values are probably too favourable, because they come from the same folds that chose the kind of network.

**If a reviewer gets other numbers.** The reviewer who accepts the plan (section 14) works out these figures again with code of their own. If the result differs from this page by more than 0.02 on the 80-in-100 figure, or by more than 0.03 on the chance of "Supported" at the planning value, the project lead settles the difference before the seal.

## Checks before the plan is sealed (section 14)

Before the seal, a step called stage P runs on the fitting people only, on processor cores 8 to 15 with 8 threads. Two commands make it up: one writes the models' weight files from version 1's records, and the other runs the checks. Each check can only stop the seal. It tests that files are the right files and that the code is correct. None of the checks can change a rule, a number or a model. If a check fails there is no seal: the code is fixed, stage P is run again from the start, and the reviews are made again.

The seven checks:

1. **Identity.** Version 1's four records (its fold tables, its fold fits, its final fits and its check results) have the fingerprints that this plan names. Every file on the list of weight files has the fingerprint that the list gives for it, and that fingerprint equals the one in version 1's record of the final fits or of the fold fits. No weight file is present that the list does not name. Version 1's record describes every fixed arm exactly as the version 2 code does. R1's two gains equal the numbers on this page exactly. The split's file in this folder equals version 1's byte for byte. The files of version 1's code that version 2 uses have the fingerprints they had at version 1's outcome.
2. **Reproduction.** On the 41 fitting people, the version 2 code gives the same errors as version 1 recorded, within one billionth of a litre per second: the errors of M\* and C-stale on the people they were fitted on, and the errors of the chosen kind of network, of R1 and of R0 in the folds, from the folds' weights.
3. **The statistics code, on invented numbers.** For up to 14 people, and also with ties, the exact counting of the test equals a count of every single case by brute force. The table of k is correct. Test and range agree on 10,000 invented sets of results without ties. Zeros, ties, the labels, Holm's correction and the Clopper-Pearson range are checked on cases built by hand. The gate of the downloader, the checks of the weight files, the writing of the freeze file and the gate of the scoring step are checked on throwaway files.
4. **The fast calculation.** Version 2 scores with a calculation of its own in NumPy, so that scoring does not need the training library. For every fixed network and each of its copies, that calculation agrees with the training library within 0.00001 L/s, on every 25th usable row of each of the 41 people. The library's version is recorded.
5. **No peeking.** Version 1's no-peeking check is run on the 46 fitting people who have usable rows, for every arm of version 2, with the version 2 code. For 200 usable rows drawn for each person, everything later in the recording is replaced by noise or cut off, and the inputs and the estimate must stay the same (the inputs within 0.000000001 and the estimate within 0.000001 L/s). The arms checked are R0, R1, R1d, A1, A2, M\*, C-stale, C-nosize, chest-only and belly-only; U1 with its estimate for the main target and for the raw form; and R1 and A1 fitted again for each of the five simple variants (raw, own sensor zero, and 20, 50 and 100 rows later). That makes 22 estimates for a person for whom U1 can be fitted, and 20 otherwise. The other estimates of the scoring stages use the same calculations with another target or another input: M\* scored on the raw and own-zero forms is M\*, U1 for the own-zero form is U1's rule fitted to that form's airflow, and C-swap is M\* with another person's input.
6. **The simple variants.** R1 and A1 (with A1's setting k = 0.1, chosen in version 1's folds) are fitted again on the 41 people for the raw form, the own sensor zero and the three later times.
7. **The planning values.** The 46 results that the sensitivity figures start from are worked out again by the version 2 code from the folds' weights, and equal version 1's fold tables and the first designer's record within one billionth of a litre per second. They are written to a file with subject numbers and without groups.

**Running stage P again.** Stage P first writes what it makes (the fits of check 6 and the planning values of check 7) into a holding folder outside the repository. Only when all seven checks have passed does it copy them into this folder, checking each copy by its fingerprint, and add the new fits to the list of weight files. After a failed check nothing in this folder has changed, and stage P starts again from the beginning with a new output folder. If stage P has passed and a later review leads to a correction of the code or to a change in one of the plan's files, a small step called reset-P first takes out what that run copied into this folder: the fits of the simple variants, the planning values, and those fits' lines in the list of weight files. Reset-P removes nothing unless the list then returns to the fingerprint that the run's record noted at its start, and it refuses once the freeze file exists. Stage P refuses to start while files of an earlier run are in this folder.

**What stage P fixes.** The record of stage P holds the fingerprint of every code file and of the plan's three files (this page, the Technical edition and the machine-readable plan, which the tests of check 3 read), and the versions of Python, of NumPy and of the training library that check 4 compares against. Stage P takes these fingerprints when it starts and again when it ends. It records those of its end, and whether the two sets agree. If a file changed while the checks ran, stage P does not pass and copies nothing into this folder.

**What the freeze file needs.** The step that writes the freeze file refuses unless all of this holds: stage P passed and recorded that its files stayed the same while it ran; the code and the plan's three files are byte for byte those that stage P recorded; the versions are the ones this plan names; the list of weight files and the planning values are the files that stage P wrote; every file on the list of weight files has the fingerprint the list gives for it, and no weight file is present that the list does not name; and the freeze file passes the downloader's own checks. So any change to the code or to one of the plan's three files after stage P, even a change of wording, means reset-P, stage P again from the beginning, and the reviews again.

**Three reviews, each by a separate person.**

- A **reviewer who accepts the plan** (the Technical edition calls this the admission review), with code of their own. This reviewer compares the split byte for byte (this folder's copy, version 1's file, and a fresh run of version 1's splitting program in its checking mode). They work out again the sensitivity figures and the comparison of the two rules. They try the downloader's gate in dry runs, which make no request. They check that version 1's code, split and list of file fingerprints are byte for byte as at version 1's outcome, and that the only files of version 1's folder changed since then are the five files described under "Version 1's files". They read the record of stage P.
- A **freeze reviewer**, who did not run stage P, repeats checks 1 and 2 with code of their own.
- A **reader** reads the Technical and the Simple edition.

## The steps that follow (section 15)

A seal is a publication on the project's public main branch that fixes something before the next step begins. The project lead publishes each seal. The steps come in this order.

1. **Seal C0v2.** One publication adds this folder with everything the test needs: the plan in both editions and its machine-readable form; a copy of the split's file and of the list of the dataset's file fingerprints, both byte for byte equal to version 1's; the downloader; the code and its tests, which use version 1's code unchanged and check it by fingerprints; the list of weight files with the weights of the fixed arms and of the folds; the planning values; the freeze file; the data credit; and a deviations page that records no deviation. Version 1's folder stays as it is on the public main branch at commit 2f17c8d and never receives a freeze file. The lead publishes this seal after the three reviews. It opens the 64 files of the test people.
2. **D2, the download.** A dry run comes first. Then the downloader fetches the 64 files of the 32 test people, two for each person, 530,384,910 bytes in all. The section "Downloading" gives its rules and its numbers of requests.
3. **S3, estimates without scores.** First the freeze file is checked against this folder (see below). Then come the checks before use and the reading of the recordings. A quality report with the list of the people who can be scored is written and fingerprinted before any estimate exists. The no-peeking check is repeated on the test people. The estimates of every arm are worked out, those of U1, of C-swap and of the simple variants included, and written privately together with each person's rows and targets. A file called the score lock lists the fingerprints of the quality report, of the record of the no-peeking check, of the freeze file and of every file of estimates. No error is worked out at this stage.
4. **Seal C3v2.** The quality report and the score lock are published. This opens the scoring.
5. **S4, the scoring.** The scoring program itself asks the public repository which commit is the newest on its main branch, and refuses until seal C3v2 is public. It has no option to use a local copy instead. It then repeats the checks of the freeze file and checks every file against the score lock, which must name this freeze file. There is one scoring run. It works out every error, both verdicts, version 1's measure under version 1's rule, and the figures of the three sections before this one. The results file is written once, with the label that the freeze file records. A second, independent calculation with separate code must agree within one billionth of a litre per second and give the same labels. If it does not, that becomes a numbered deviation, and the results file is not written a second time. A Technical and a Simple edition of the results are written, and each is read by a separate reader.
6. **Seal C4v2.** The results are published: the results file, each person's errors under the dataset's subject number and with no group beside it, and both editions of the results.

**Deviations.** Any change after seal C0v2 is a numbered deviation, recorded with its reason and its time on the deviations page in this folder.

**The checks of the freeze file at S3 and S4.** Before anything else, both stages check that the freeze file names the plan's three files and the split as they are in this folder, as the downloader does; that its fingerprints of the code equal those of every code file in this folder; that its fingerprint of the list of weight files equals the list's, and every weight file on the list has its fingerprint; that its fingerprint of the planning values equals the file's; that it names version 1's code as version 2 uses it; and that version 1's folder holds no freeze file. Any difference stops the stage.

## Version 1's files (section 15)

Version 2 relies on three things from version 1: its code (the files of its pipeline and the program of its second stage), its split of the people, and its list of the dataset's file fingerprints. All three are byte for byte as they were at version 1's outcome (commit 16a6586), and the version 2 code and stage P check the code and the split against their fingerprints at that commit.

Every other file of version 1's folder is unchanged since that outcome as well, including its plan in both editions, its data credit, its splitting program, its downloader and its tests, with five exceptions. After the outcome, one line of version 1's machine-readable plan was reworded to remove a private quotation, and its two deviations pages and two outcome pages were changed to record this. Those five files changed in wording only, on the public main branch (commit 2f17c8d). Version 1 lists the change as its third deviation. Version 1 records three deviations in all, and none of them changes a rule, a number or the code. Version 2 changes none of version 1's files.

## Downloading (section 16)

The downloader in this folder (`fetch.py`) is the only way to the test people's files. It uses nothing beyond Python's standard library. It has two stages. The stage `pins` reads the licence, the list of the dataset's file fingerprints, the subject table and the dataset page, and no recording. The stage `D2` reads the test people's files. The downloader has no stage for the fitting people's files.

Stage D2 opens only if all of the following hold:

- the split's file, the plan's three files, the downloader and the freeze file of this folder are on the public main branch, byte for byte;
- this folder's copy of the split's file equals version 1's byte for byte and has the fingerprint that this plan names;
- the freeze file says that it is a freeze file of this kind (its schema reads `interoceptomics-freeze/2`), for this study and for protocol version 2, and it holds the fingerprint of the split's file and the fingerprint of each of the plan's three files as they are in this folder;
- version 1's folder holds no freeze file, neither in the local copy nor on the public main branch;
- at a real run, the licence, the list of the dataset's file fingerprints, the subject table and the dataset page are read again and equal the copies kept from before, before any recording is asked for.

The list of files to fetch comes from the split's file alone.

**Version 1's download rules apply unchanged.** One request is made at a time, with at least 2.5 seconds between requests. The downloader says who it is (a declared user agent). The dataset's single archive file is never requested. If the server answers that it is busy (status 429) or that it has failed (a status from 500 to 599), there is one more try after 60 seconds, and then the download halts. If the server answers that the file is at another address (a redirect), the downloader follows one such answer per file, and only if the new address is the dataset's open storage address followed by the same file name. Any other redirect halts the download. A redirect of the dataset page is never followed and halts the download too. A line is written to a private log before every request and another after it. The files go to a place outside the repository. A file is kept only if its fingerprint equals the one that the split's file records for it.

**The numbers of requests.** A real run first asks the public repository once for the newest commit of its main branch, and logs this before and after. It then makes 68 requests to the data host if every address answers directly: 4 for the licence, the list, the subject table and the page, and 64 for the recordings' files. It makes at most 135 if each of the 67 addresses other than the page redirects once (the licence, the list, the subject table and the 64 files), which adds 67 requests. It makes at most 203 if each of the 68, the page included, is also asked for once more after a "busy" or "failed" answer, which adds 68. No address takes more than three requests: the first, one redirect and one more try. A real run whose local checks fail makes no request at all, not even the one to the public repository. A dry run makes no request either and reports whether the gate would open.

The gates guard against mistakes. They do not stop a person who edits the downloader, and the reviews are the check on that.

## When work stops (section 17)

These rules say in advance what happens when something goes wrong.

| If | Then |
|---|---|
| Any of the seven checks of stage P fails | No seal. Nothing in this folder has changed. The code is fixed, stage P is run again from the start with a new output folder, and the reviews are made again. |
| A review after a passed stage P leads to a correction of the code, or any of the plan's three files changes after stage P | Reset-P, then stage P again from the start, and the reviews again. This is never done once the freeze file exists. The step that writes the freeze file refuses code or plan files other than those that stage P recorded. |
| The own calculation of the reviewer who accepts the plan differs by more than 0.02 on the 80-in-100 figure or by more than 0.03 on the chance of "Supported" | The lead settles the difference before the seal. |
| The lead answers the second, third or fourth decision below otherwise than this plan is written for | The plan is issued again and reviewed again before the seal. |
| At a download, the licence, the list of file fingerprints, the subject table or the dataset page differs from its kept copy | The download stops and the difference is reported, as in version 1. |
| A download gets a "busy" or "failed" answer (status 429, or 500 to 599) | One more try after 60 seconds, then halt and report, as in version 1. |
| A download is answered with a redirect that the rule does not allow | Halt and report. Nothing is followed, as in version 1. |
| Somebody views a test person's data before seal C0v2 is public | That person is dropped, and the event is recorded. |
| At S3 or S4, the freeze file does not fix the plan, the code, the weights or the planning values as they are in this folder | The stage stops before it reads a recording (S3) or works out an error (S4). |
| The no-peeking check fails on a test person after the download | A numbered deviation, and the results are labelled with it. |
| A test person's file is unreadable, or fails the comparison with the authors' converted file | The person is left out and listed. |
| Fewer than 26 test people can be scored | Both verdicts are "Not assessable". |
| The independent second calculation of the scores disagrees | A numbered deviation. The results file is not written a second time. |

## Software and computer (section 18)

The software is the same as in version 1, so that every number can be worked out again: Python in its standard form (CPython) in version 3.14.8, NumPy 2.5.5, and the training library PyTorch 2.15.0 in its build for ordinary processors (`2.15.0+cpu`), together with version 1's list of twelve packages, which is fixed by its fingerprint. Version 2 uses the training library only in check 4 of stage P, as the reference for the fast calculation. Stage P records the versions of Python, of NumPy and of the training library that it ran with. The freeze file is written only if they are the ones named here, and it copies them.

Stage P, S3 and S4 run on processor cores 8 to 15 only, kept there by the command `taskset`, with 8 threads (lines of work that run side by side). How busy those cores are is logged before and after each stage. No rule of version 2 depends on how long anything takes. Version 1 had a rule for fits that ran too long, and version 2 makes no such fit, so that rule has nothing to act on.

## Decisions asked of the project lead (section 19)

This plan is written for the recommended answer to each of four questions. The lead gave all four answers as recommended (yes) after the first check of the plan, together with the corrections listed under "Where this version stands". The answers are recorded in the freeze file, and the scoring program takes the label of the results from there.

| | Decision | Recommended answer | If the answer had been different |
|---|---|---|---|
| L1 | Version 1's last limit, and the lead's decision "No reserve", say that the 80 people are spent for confirmatory tests after that study. The 32 test people were never used for any test, and version 2 tests version 1's own models on version 1's split. The plan asked to read the limit as allowing one confirmatory use of those 32 people. | Yes | The results are labelled exploratory. Nothing else changes. |
| L2 | To accept the recorded sensitivity knowingly: "Supported" 80 times in 100 for 24% lower error and 50 times in 100 for 16%; a real effect near 10% will most likely read "Inconclusive"; version 1's aim of 20% is not met. | Yes | The plan is issued again before it is reviewed for acceptance. |
| L3 | To publish the weights of the fixed arms, the weights of the folds that the planning values use, and the planning values, at seal C0v2. | Yes | The plan is issued again before it is reviewed for acceptance. |
| L4 | To confirm that version 1's folder never gets a freeze file. | Yes | The plan is issued again before it is reviewed for acceptance. |

A confirmatory test is one whose plan is fixed before the data are seen, as here.

## How results will be labelled (section 20)

With the lead's yes to the first decision, results are labelled "held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1". Had the lead kept the literal reading of "No reserve", they would be labelled "exploratory held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1".

The freeze file records the lead's answer and the label that follows from it. The scoring program copies that label into the results file and writes no label of its own. A freeze file whose label does not follow from its answer to the first decision stops the scoring. After the download all 80 people are spent, and any later method tried on them is exploratory.

## Limits (section 20)

These limits hold whatever the result is. Version 1's twelve limits apply:

1. **One laboratory, one device, one session each.** Every person was recorded once, with the same home-built device, by the same research team. Nothing shows how the result carries over to another device, another tape or another laboratory.
2. **Young adults.** Ages run from 21 to 58, and the middle age is 23. All sat upright with a full-face mask and a CPAP machine, and with a belt of electrodes around the chest below the chest tape.
3. **The order of pressures is tied to time.** The mask pressure always rises in the same order, so an effect of pressure and an effect of the time spent in the session cannot be told apart.
4. **The target is the device's own airflow value.** In the authors' own test the device read about 9% too high against a reference meter, and no correction is applied. The value includes any leak at the mask.
5. **Airflow through both branches.** The authors' formula takes one square root of the difference of the two branches' pressure drops. If air passes through both branches at once, that is not the same as the difference of the two flows. The target removes a steady part of such a flow, but not the part that changes within a breath.
6. **The simple rule is fitted by one kind of error and scored by another.** R1's two gains are the ones with the smallest squared error. Every arm is scored by absolute error. Two gains fitted by absolute error could score slightly better than R1 does.
7. **Zero and small flows.** Near zero airflow, one count of pressure is 0.11 L/s, and the two sensor offsets are fixed values from the authors' script.
8. **32 test people.** People are the unit of this study. Rows within a person follow one another and are not independent, so they are never counted as separate cases. A cell holds four test people, so results by health group are rough.
9. **The size values rest on self-report and hand measurement.**
10. **What was known before the split.** The designer who wrote the fixed text that seeds the split had seen the subject table, the file sizes and the authors' alignment times.
11. **The schedule is partly unclear.** The dataset page gives the top pressure as 12 cmH2O in one place and as 20 in another.
12. **No reserve.** After this study the 80 people are spent for confirmatory tests. This last limit is read as in the lead's first decision.

Version 2 adds six:

1. The answer is about the typical person (the middle of the pairwise averages of the people's results), and not about the average error over people.
2. On the fitting people, the model's failures fell mainly on people whose airflow swung little (row J5).
3. The planning values are probably too favourable: they come from the folds that chose the kind of network.
4. People with few usable rows have noisier errors.
5. The fixed weights carry version 1's first two recorded departures from its plan (other work on the same processor cores during the fits, and fewer people per fit than the text said).
6. The question was changed after version 1's results on the fitting people had been seen. On those results the new design raises the chance of "Supported" from 0.27 under version 1's rule to 0.86 under version 2's. That is why version 1's own measure and label are reported next to version 2's, and why both editions of the results repeat the change and its effect.

## Rules the writer had to complete (section 20)

The judge's outline of the design left thirteen points open. Each is fixed in this plan:

1. One set of scored people serves both questions: at least 3,000 usable rows, files that pass the checks before use, and errors under R1, M\* and C-stale that are real numbers above zero.
2. The number k of the range comes from the exact counting without ties for the number of scored people, those with a result of zero included. For fewer than 6 people no range exists.
3. Row J1 is worked out on version 2's scored people with version 1's tables of random numbers. Row J4 uses Holm's correction with V2's unadjusted p-value and no floor, and settles ties at the cut by version 1's order.
4. Errors by pressure step, and inside and outside a flag, are worked out in two steps: for each person the average distance between estimate and target over that person's rows in that step or on that side, and then the average over the people who have such rows, with their number. Errors by sex and by health group are group averages of the people's errors.
5. The simple variants use A1's setting k = 0.1 from version 1's folds, are fitted on the 41 fitting people and are scored on the scored test people. A person's own sensor zero is the count that occurs most often in rows 1 to 6,000, and the smallest of them if several occur equally often. For the raw form and the own-zero form, the fixed M\* is also scored without being fitted again, and labelled so, and U1 is fitted again on the person's own first rows for that form.
6. The average and the middle value of U1's error beside the verdict are taken over the people for whom U1 is available, with the number of the others.
7. C-swap's partner is the next test person in the same cell in the order of the people's keys, smallest key first, going back to the first after the last, and skipping people whose files are unreadable or fail the comparison with the authors' file. A person's key is the fixed string of 64 characters that version 1's split worked out for that person from a fixed text, the person's subject number and the fingerprint that the list of the dataset's file fingerprints gives for the file with that person's counts. Version 1's split made the test people of each cell the four people with the smallest keys, leaving aside the one person whom it had declared a fitting person beforehand. The split's file records each person's key. That file lists the people by subject number, which is a different order. The flag "schedule leak" compares R0 and C-swap on the same rows.
8. S3 writes each person's rows and targets next to the estimates. S4 works out errors only after seal C3v2 is public, and refuses otherwise.
9. The freeze file is written only under the conditions listed under "What the freeze file needs", and it is checked before it is written. It records the lead's answers, the label that follows from the first of them, and the versions that stage P ran with.
10. The gains of R1 in the folds, which version 1 kept only inside its record of the fold fits, are written out from that record as NumPy arrays, with no new number.
11. The downloader's dry run reads the address of the public repository from the settings of git that are in effect. A real run whose local checks fail asks nothing of the network.
12. Version 1's measure beside the verdict uses the people version 1 would score, with errors under R1, M\* and C-stale that are real numbers above zero, and version 1's code for every step.
13. Stage P keeps what it makes in a holding folder and copies it into this folder only after every check has passed. Reset-P undoes a passed stage P before it is run again.

## What changed from version 1, and why (section 21)

| # | Change | Why |
|---|---|---|
| 1 | The models are fixed and not fitted again. Version 1 allowed 36 network fits, and version 2 allows none. | Fitting again after the results were seen would add room for adjustment. The final fits were made under version 1's sealed rules. |
| 2 | The main measure is the typical result with its exact test and exact range, in place of the average improvement with version 1's range and test. With it the question changes: from the average improvement over people to the typical person. | A person's improvement can never be above 100% and has no limit downwards, and two people account for most of its spread. On the fitting people's pattern, version 1's test finds a difference 0.101 of the time when the true average improvement is zero. Version 2's test does so 0.051 of the time, and it is exact and uses no random number. The effect of the change of question: on the fitting people's results the chance of "Supported" is 0.27 under version 1's rule against 0.86 under version 2's. Version 1's own measure and label are reported next to version 2's. |
| 3 | A person is scored with at least 3,000 usable rows instead of 15,000. | The chance of "Not assessable" falls from 0.176 to 0.0003. |
| 4 | The sensitivity check and the check of the smallest effect become stated facts and recorded figures. The expected reach of the range is recorded as well. | Their outcomes on the fitting people are already known. A check whose outcome is known before it is set tests nothing. The check of the pipeline moves to the flag "pipeline doubt" on the test people. |
| 5 | The ranges of the extra results draw people from all scored people together. | With 4 test people in a cell, drawing within cells makes the spread look a quarter smaller than it is. |
| 6 | The counts of failures, version 1's measure under version 1's rule, the stability against two people, the trimmed average, the row on long recordings and the statement on small breaths are added. | They show how often the model fails, what version 1's own rule says, and whether the verdict rests on a few people. |
| 7 | The flag "schedule leak" uses the exact range. | One method throughout. |
| 8 | "Harmed" is the mirror image of the threshold: a typical result at or below minus the threshold. | Even-handed on the scale of the result, with no cut-off picked by hand. |
| 9 | A new folder with its own downloader, which has a stage for the test people only, and a freeze file of a new kind (`interoceptomics-freeze/2`). Version 1's folder never receives a freeze file. | Version 2 changes none of version 1's files, and version 1's gate for the test people stays closed. |

**Kept from version 1:** the split of the people; the rules for reading a recording; the target; the quality rules apart from the minimum for scoring; the rule that "Supported" needs help for two thirds of the scored people, rounded up; Holm's correction; the floor of 26 people; the processor cores; the reviews; and the two editions. The numbers 10% and 30% are kept too, but they now apply to the typical person's ratio of errors and no longer to the average improvement, so the thresholds are not unchanged.

## What will be published (section 22)

In this folder, at the seals described above: both editions of this plan and its machine-readable form; the copies of the split's file and of the list of the dataset's file fingerprints; the downloader; the code and its tests; the fixed weights as NumPy arrays with the list of their fingerprints; the planning values; the freeze file; the quality report; the score lock; the results file, with version 1's measure under version 1's rule next to version 2's verdicts; each person's errors under the dataset's subject number and without groups; the Technical and the Simple edition of the results; the data credit; and the deviations page.

No recording, no waveform and no estimate for a single row is published, and the subject table is not published. The project's own code is in the public domain under the repository's CC0 1.0 dedication. The weights, the planning values and the results are derived from the dataset, which keeps its licence CC BY 4.0, and the dataset's credit stays with them.

## The code (section 23)

| File | What it does |
|---|---|
| `fetch.py` | The downloader. |
| `run_v2.py` | The steps: writing the weight files, stage P, reset-P, writing the freeze file, S3 and S4. |
| `v2lib/constants.py` | Version 2's numbers. |
| `v2lib/v1code.py` | Loads version 1's code after checking each file's fingerprint as at version 1's outcome, and checks that every part it loaded is one of those files. |
| `v2lib/statistics.py` | The pairwise averages, the typical result, the exact test with shared ranks, the range, Holm's correction, the labels, the Clopper-Pearson range, the bootstrap, the trimmed average and the rank correlation. |
| `v2lib/arms.py` | Reads the fixed arms from their files and checks them; the arms of the folds; the fits of the simple variants; the estimates for one person. |
| `v2lib/results.py` | From each person's errors to the verdicts, version 1's measure under version 1's rule (with version 1's code), the figures beside the verdict, the extra results, the flags and the plain sentences. |
| `tests_v2/` | Tests on invented numbers only (check 3 of stage P). |

The tests are run in this folder with `python3 -I -B -m unittest discover -s tests_v2 -t .`.

## Words used on this page

- **Arm:** one rule or model that produces estimates of the airflow.
- **Average improvement (mean d):** version 1's measure: each person's improvement over the other rule, averaged over the people.
- **Bootstrap:** a way to get a range by drawing the people again and again at random, with replacement.
- **Cell:** one of the eight groups made of sex and health group. Each holds six fitting people and four test people.
- **cmH2O:** centimetres of water, the usual unit for breathing pressures.
- **Commit:** one recorded state of the project's files, named by a short code such as 2f17c8d.
- **Confirmatory, exploratory:** a confirmatory test has its plan fixed before the data are seen. An exploratory result does not.
- **Count:** a raw whole number from a sensor.
- **Deviation:** a recorded departure from a sealed plan, with its number, reason and time.
- **Error (E):** the average distance between an arm's estimates and the target over one person's usable rows, in litres per second.
- **Fingerprint (SHA-256):** a string of 64 characters computed from a file's exact bytes. It changes if one byte changes.
- **Fitting people, test people:** the 48 people used to build the models, and the 32 kept apart to test them once.
- **Flag:** a warning that is reported next to the results and changes no label.
- **Fold:** one of six sets of eight fitting people. A model is fitted on five folds and tried on the sixth, so that every fitting person is tried by a model that was not fitted on them.
- **Freeze file (`FREEZE.json`):** the file that fixes the models, the code, the planning values and the plan by their fingerprints, and records the lead's answers and the label of the results, before the test people's recordings can be downloaded.
- **Gain:** a fixed number that a tape's change is multiplied by. "Two fixed gains" is the simple rule R1.
- **Holm's correction:** the rule that makes two tests together give a false alarm at most 5 times in 100.
- **Issue row:** a row at which an estimate is made: every fourth row from row 9,000 to row 100,000.
- **Key:** the fixed string of 64 characters that version 1's split worked out for each person from a fixed text, the subject number and the fingerprint of the file with the person's counts. Version 1's split chose the test people of each cell by their keys, and C-swap's partner is found in the order of the keys.
- **L/s:** litres per second.
- **M\*, R1, R0, C-stale, U1, C-swap:** the fixed model; the simple rule with two fixed gains; always answering zero; the model fed tape readings 4.0 seconds old; the rule calibrated on the person's own first minute; the model fed another person's input.
- **No-peeking check (causality test):** the check that no estimate uses anything from later in the recording.
- **Pipeline:** the chain of code from the downloaded files to the errors.
- **Planning value:** the typical result of the fitting people, from which the sensitivity figures start.
- **p-value:** how often a pattern at least as strong as the observed one would arise if the model made no difference.
- **Range (95% interval):** the span of values of the typical result that the test would not rule out. It runs between two of the pairwise averages, picked by a fixed table.
- **Repository:** the project's store of files with their history. Its public main branch is the line of commits that everyone can see.
- **Result (L):** for one person, the logarithm of the other rule's error divided by the model's error. Above zero means the model had the smaller error.
- **Row:** one line of a recording, about a hundredth of a second.
- **Seal:** a publication on the public main branch that fixes something before the next step begins.
- **Stage P:** the seven checks on the fitting people before the plan is sealed.
- **Standard deviation:** a measure of how far values spread around their average.
- **Target:** what an arm has to tell: the airflow over the last fifth of a second minus its one-minute average.
- **Training library (PyTorch):** the software with which version 1 trained its networks.
- **Typical person (Hodges-Lehmann estimate):** the middle value of all pairwise averages of the people's results.
- **Usable row (common row):** an issue row that passes every quality rule for every arm.
- **V1, V2:** the two verdicts: the model against the simple rule, and the model against its stale copy.
- **Weights:** the fitted numbers of a rule or model.
