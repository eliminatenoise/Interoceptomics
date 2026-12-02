# Chest and belly tape measures and device airflow: protocol version 2

Technical edition, protocol version 2, 2 December 2026, issued again the same day after its first admission review, with minor repairs after its second admission review and the reading of stage P, again after the freeze review and the reading of both editions, and again on 3 December 2026 after a second reading of both editions (listed under Status). [Simple edition](PROTOCOL-V2-SIMPLE.md) · [Machine-readable protocol](PROTOCOL-V2.json) · [Downloader](fetch.py) · [Stages](run_v2.py) · [Version 1 protocol](../PROTOCOL.md) · [Version 1 outcome](../OUTCOME.md) · [Data credit](NOTICE.md) · [Deviations](DEVIATIONS.md)

`PROTOCOL-V2.json` governs where this text differs from it. "Version 1" means the protocol in the folder above this one (`../PROTOCOL.md`, `../PROTOCOL.json`), as sealed at C1 (commit 2691f44), with the one reworded line of its `PROTOCOL.json` that its deviation 3 records; "section n of version 1" refers to its Technical edition.

**Status.** Version 2 was designed on 2 December 2026, after version 1's results on the 48 fitting people had been seen: the fold errors, the two gate failures and the spread between people. Every choice in it was made on fitting people only. The 32 test people's files have never been fetched, so nothing was or could be tuned to them. `ALLOCATION.json` is unchanged (SHA-256 `046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65`). The models under test are version 1's own final fits, fixed under version 1's sealed rules; version 2 fits no network.

A first admission review did not admit the first issue of this text. This issue repairs what it found. It states the change of question with its effect (section 1). It keeps version 1's count rule for Supported (section 9). It reports version 1's own statistic, with its own label under version 1's rule, beside version 2's verdict (section 9). Stage S4 takes the label of the results from `FREEZE.json` (section 20). It says exactly which of version 1's files have changed since version 1's outcome (section 15). Every number of sections 1 and 13, and every fitting-people fact of sections 5, 11 and 12, was recomputed for this issue with the version 2 code, and with version 1's code for version 1's rule, on fitting people only.

A second admission review admitted this issue for stage P, and the real stage P then passed. That review and a separate reading of stage P's record left minor points, repaired here: both editions of the outcome restate the change of question and its effect (section 9); section 2 describes the judge's recomputation without naming private files; stage P records the three protocol files and the PyTorch version, takes the SHA-256 of the code and of the protocol files at its start and at its end, and the freeze is written only with the code and the protocol files that stage P ran with and the pinned versions (sections 14, 18 and 20); section 14 lists the arms of the causality test P5. These repairs changed the code and the three protocol files, so stage P was reset and run again from the start. One run was cut off from outside before it had written a record or copied anything into this folder. The next run passed P1 to P7, and the files it copied into this folder equal those of the first passed run byte for byte.

A freeze review then reran P1 and P2 with code of its own and agreed. It left two minor points: no admission review and no reading yet covered the final text, and the freeze stage compared `WEIGHTS-SHA256.json` with the SHA-256 that stage P recorded for it, but not each listed weight file with its own SHA-256. A separate reading of both editions found that the Simple edition left out rules that bind, and minor points of wording in both editions. The next issue repaired them: the Simple edition was rewritten so that it carries every rule of this text; the freeze is written only if every listed weight file equals its SHA-256 and no unlisted weight file is present (sections 14 and 20); and this text and `PROTOCOL-V2.json` were corrected in wording (sections 2, 13, 14, 15 and 20, and the hyphen in two names). No recording was read for these repairs. They changed the code and the three protocol files, so stage P was reset and run again from the start (section 17). A run that began before a last correction of wording was stopped by the protocol writer after about 40 seconds, before it had written a record or copied anything into this folder. The run on the corrected text passed P1 to P7, and the files it copied into this folder again equalled those of the first passed run byte for byte.

A second reading of both editions, on 3 December 2026, compared them with each other and with `PROTOCOL-V2.json`, in the text on which that stage P had passed. It found one rule that the Simple edition stated differently: the Simple edition gave C-swap's partner in the order of the allocation file, where the rule is key order (section 20, item 7). It found five minor points in the Simple edition: a breakdown of the downloader's requests that did not add up (section 16); a sentence by which a flag is reported if it is raised, where each flag is reported whether it is raised or not (section 12); a sentence that version 2 trains no model of the kind that version 1 trained, where version 2 fits no network; a sentence that every number of the Simple edition was worked out again, where that holds for the sections that the second paragraph of this Status names; and four terms without an explanation. All six concern the Simple edition. This issue repairs them there, makes a few more statements of the Simple edition exact or complete from this text, adds `DEVIATIONS.md` to the list of section 22 (section 15 and `PROTOCOL-V2.json` already had it), and records these events in all three files. No recording was read, and no code changed. Because the three protocol files changed, stage P is reset and run again from the start on exactly this text (sections 14 and 17). The admission review, the freeze review and the reading of both editions are then made again on exactly this text, before seal C0v2. The lead keeps their records, outside this folder. Seal C0v2 is written only if all three pass, and only with a stage P that passed on exactly these files.

This text becomes binding when a separate reviewer has admitted it (section 14) and seal C0v2 (section 15), which adds this folder, is on the public main branch.

## 1. Why there is a version 2

Version 1 stopped at stage S2. Two gates of its section 14 failed on the fitting people: the sensitivity gate (R1, estimated by the folds, beat R0 in 38 of the 48 fitting people; 40 were needed) and the detectable effect for V1 (0.283, above the limit of 0.20). The lead made the stop the outcome of version 1 (`../OUTCOME.md`, public main commit 16a6586). No model was frozen and no test person's file was fetched. Version 1's outcome says that any later use of the test people needs a new protocol version, sealed on the public main branch before any of their files is fetched. This is that version.

Version 2 keeps version 1's data, reading rules, quality rules and models. It changes four things, each for a reason given in section 21:

1. **The models are frozen.** M*, R1 and C-stale are version 1's final fits. Refitting after the results were seen would add freedom.
2. **The primary statistic, and with it the question.** Version 1's mean of d = 1 − E(M*)/E(R1) is bounded at 1 and unbounded below; two fitting people (62 and 71) with d below −1 carry 64% of the squared deviation behind version 1's spread s. Version 2 uses the Hodges-Lehmann estimate of the log error ratio with an exact signed-rank test and an exact interval, fixed here in advance. This changes what is asked (below).
3. **The scoring minimum.** A test person is scored with at least 3,000 common rows instead of 15,000.
4. **The gates whose outcomes are already known** (sensitivity, detectable effect) become stated facts and recorded operating characteristics. They are not gates of version 2.

**What version 1 recorded about its gate failures.** Version 1's outcome (`../OUTCOME.md`, sections 3 and 5) records the facts behind the two failures and traces them no further. Of the 10 fitting people for whom R1 did not beat R0, 7 counted so by rule, because they have fewer than 15,000 common rows; the other three, persons 6, 42 and 62, have small airflow swings. Two people with d below −1, persons 62 and 71, carry 64% of the squared deviation behind s, and so behind the detectable effect of 0.283. Version 2's scoring minimum removes the first cause: with at least 3,000 common rows, R1 by the folds beats R0 in 43 of the 46 fitting people who have common rows. Its statistic limits the weight of the second. Version 2 claims nothing more about the causes; the facts it relies on are in section 2.

**The change of question, and its effect.** Version 1's V1 asks whether the mean over people of the relative improvement, d = 1 − E(M*)/E(R1), is at least 0.10. Version 2's V1 asks whether the typical person's error is at least 10% lower: whether the pseudo-median of L = ln(E(R1)/E(M*)) is at least T1 = ln(1/0.9). These are different quantities, and the second was chosen after version 1's fitting results had been seen. The numbers 10% for V1 and 30% for V2 are kept, but they now apply to the typical person's error ratio, not to the mean relative improvement, so they are not the thresholds of version 1. On the fitting people's fold values the two quantities differ by about a factor of two:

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

## 2. What was seen and done before this version was written

Everything below concerns the 48 fitting people. Nobody on this track has fetched, opened or searched for a file of a test person. The private request log holds no entry since stage D1 ended at 12:37:48 UTC on 1 December 2026, and version 1's D2 stage stays closed.

| Who, when | What they saw or computed (fitting people only) |
|---|---|
| Version 1, stages S1 and S2, 1 December 2026 | The numbers of version 1's section 17 (with every person's common rows), the fold tables, the final fits, the gate results (`../OUTCOME.md`). |
| Power-first designer, 2 December 2026 | Fixed the scoring minimum of 3,000 common rows. Then scored persons 31, 33, 37, 47 and 53, who have 3,000 to 14,999 common rows, with their own held-out fold's saved R1 gains and A3 weights and with version 1's final models, and persons 1 and 62 as checks (`EXTRA-SCORES.json`, SHA-256 `fd0440a9e1b5394a24aee71c9b2f02da12d7b493c5e106e50beaafd6a53d0500`). No fit. Simulations of candidate statistics. |
| Robust-first designer, 2 December 2026 | Statistics, leave-one-out and simulations from the fold tables, the gate results and those five people's values. No fit. |
| Question-first designer, 2 December 2026 | 30 further network fits in the six folds, for design only: A3 with seeds 20261129 and 20261130 and C-stale with seeds 20261128, 20261129 and 20261130, 10,000 updates each, on CPUs 16 to 19 (`FOLDFITS.json`, SHA-256 `67d1c277176f471503d675172c83134585dc9d19e3006cd6387426ef5073fe29`). They are not part of any arm. Section 13 uses them for one sensitivity row and for V2's planning values, and says so. |
| Judge, 2 December 2026 | Recomputed every planning value and simulation that the chosen design relies on, from version 1's hashed records and the two designers' records above, in a private design computation: the planning values of the fold populations, the simulations of the chosen rule, the rejection rate of version 1's sign-flip test and the effect of the two most extreme people, and V2's planning values (records SHA-256 `e913e5c234f1823b53c19e681882de41b7a6561318f2892b337091f3fa5e324f`, `8b1c897b750a3f0eee04dce8cd67543e2583c1d437beaf545758dad7899c1e30`, `9ab4ab87a36b55815b0f620521bdb911962c7929d6fc342b8f519055e7d8a7a7` and `7a8ae048f6b3fb91e6aca4dffaf75c452e5c3f8d9a1fe1eecfec41561ba9ca53`). |
| Protocol writer, 2 December 2026 | Ran the version 2 code on fitting persons 1, 62 and 47: every error (R0, R1 by the folds, A3 by the folds, the final R1, A1, A3 and C-stale, and U1) equalled the designers' values exactly, and M*'s NumPy forward pass differed from the library by 1e-15 L/s. Recomputed the main operating characteristics of the first issue with the version 2 code. Rehearsed stage P on a private copy of this folder, with the causality test cut to 2 drawn rows per person: P1 to P7 passed, P2 and P7 with no difference at all and P4 within 4.1e-15 L/s. The rehearsal is not the stage P of section 14, and its files stay private. |
| Admission reviewer, 2 December 2026 | Read the first issue of this text and recomputed its numbers with code of their own, on fitting people only. Did not admit it, for four major problems: the change of question was not stated with its effect; the count rule for Supported had been loosened from two thirds to more than half after the fitting results were seen; the statements about version 1's files had to follow version 1's deviation 3; and stage S4 wrote the label of the results itself instead of taking it from `FREEZE.json`. |
| Protocol writer, 2 December 2026, for the second issue | Recomputed every operating characteristic of section 13 and the comparison of section 1 on the fitting people's fold values only: version 2's rule with the version 2 code (version 1's count rule restored), version 1's rule with version 1's code and its own sign-flip matrix (records SHA-256 `ae40c49d6204040b60d93c52060d012669ba2751a5414a6292f979e1457eada6` and `f1c340337a4b632c871427da942e4057fdd417312748acab8009768a3d83fd90`); no recording was read for these numbers. Then rehearsed the repaired stage P, the freeze and the checks of `FREEZE.json` at S3 and S4 on private copies of this folder, with the causality test cut to 2 drawn rows per person: P1 to P7 passed three times, once after `reset-P`, with byte-identical files each time, P2 and P7 with no difference and P4 within 4.1e-15 L/s; the freeze check found nothing; `reset-P` was refused once the copy's `FREEZE.json` existed. The rehearsals found that the freeze stage asked for answers to the notes that `PROTOCOL-V2.json` keeps beside L1 to L4; that was fixed. The rehearsals are not the stage P of section 14, and their files stay private. |
| Second admission reviewer, 2 December 2026 | Read the second issue and its code, recomputed its numbers with code of their own on fitting people only, and admitted it for stage P, with two minor points: the outcome should restate the change of question and its effect, and section 2 named private design records. |
| Stage P and a separate reader, 2 December 2026 | Stage P ran as section 14 prescribes, on fitting people only, and P1 to P7 passed. A separate reader of its record reran P1, P2, P7 and P6's two-gain fits with code of their own and agreed. The reader noted that the record pinned the code but neither the protocol files nor the PyTorch version, and that this text did not list the arms of P5. |
| Protocol writer, 2 December 2026, minor repairs | Made the repairs after the second admission review and the reading of stage P that are listed under Status; no recording was read for them. Because they changed the code and the three protocol files, stage P was reset and run again from the start (section 14). |
| Stage P again, 2 December 2026 | One run was cut off from outside before it had written a record or copied anything into this folder. The next run went through from the start, on fitting people only, and P1 to P7 passed. The files it copied into this folder equal those of the first passed run byte for byte. |
| Freeze reviewer, 2 December 2026 | Had not written this text, admitted it or run stage P. Reran P1 and P2 with code of their own, on fitting people only, and agreed. Ran the freeze stage on a throwaway copy of this folder outside the repository and deleted the copy. Two minor points: no admission review and no reading yet covered the final text, and the freeze stage checked the SHA-256 of `WEIGHTS-SHA256.json` but not each listed weight file. |
| Reader of both editions, 2 December 2026 | Compared the two editions with each other and with `PROTOCOL-V2.json`. Found that the Simple edition left out rules that bind, among them the stop rules, the conditions for a person to be assessable, the handling of zeros and ties, and most of the completed rules and of version 1's limits. Also found minor points of wording in both editions. |
| Protocol writer, 2 December 2026, repairs after the freeze review and the reading of both editions | Rewrote the Simple edition so that it carries every rule of this text; added the check of every listed weight file to the freeze stage, with a test; corrected wording in this text and in `PROTOCOL-V2.json`. No recording was read. Because the code and the three protocol files had changed, stage P was reset and run again from the start (sections 14 and 17). |
| Stage P once more, 2 December 2026 | A run that began before a last correction of wording was stopped by the protocol writer after about 40 seconds, before it had written a record or copied anything into this folder. The run on the corrected text went through from the start, on fitting people only, and P1 to P7 passed. The files it copied into this folder again equalled those of the first passed run byte for byte. |
| Second reader of both editions, 3 December 2026 | Compared the two editions with each other and with `PROTOCOL-V2.json`, in the text on which that stage P had passed. Found one rule that the Simple edition stated differently (C-swap's partner, section 20, item 7) and five minor points in the Simple edition, listed under Status. All six concern the Simple edition. |
| Protocol writer, 3 December 2026, this issue | Repaired those six points in the Simple edition; read it once more, sentence by sentence, against this text and `PROTOCOL-V2.json`, and made a few more of its statements exact or complete; added `DEVIATIONS.md` to the list of section 22; recorded these events in all three files. No recording was read, and no code changed. Because the three protocol files changed, stage P is reset and run again from the start on exactly this text (sections 14 and 17). The admission review, the freeze review and the reading of both editions are then made again on exactly this text, before seal C0v2. The lead keeps their records, outside this folder. Seal C0v2 is written only if all three pass, and only with a stage P that passed on exactly these files. |

So version 2 is designed with knowledge of every fitting person's fold errors, of which fitting people M* helps and harms, and of the five people's values. The per-person numbers of common rows had been public since C1 (version 1's `PROTOCOL.json`, S1 item 7) when the 3,000-row minimum was fixed.

## 3. Question

For a seated adult of this dataset whom no model has seen, with no calibration on that person:

1. **Decision.** Is the typical person's error with the frozen model M* at least 10% below the error with two fixed gains, R1? This is not version 1's question, which was about the mean relative improvement over people (section 1).
2. **Size.** What error in L/s does each arm reach, and how does it compare with answering zero, R0?
3. **Failure.** For how many people is M* worse than R1, at least 11% worse, or worse than answering zero?

V2 asks whether M*'s skill comes from the present breath: M* against C-stale, the same model fed tape readings 4.0 s older.

The answer is only for "people like these, on this device". Version 1's claim limits (section 3 of version 1) apply unchanged: a tape reads circumference, not airflow or lung volume; the target is device airflow at the face mask, leak included; the estimate is for the same moment, not a forecast; U1 is not an upper reference; nothing here is a medical device or a diagnosis; results are never called "validated".

## 4. Arms

Every arm is frozen. No network is fitted under version 2 (fit budget 0, against 36 in version 1).

| Arm | What it is | Role |
|---|---|---|
| M* | A3 of version 1, section 11: the mean of the outputs of its three final fits (seeds 20261128, 20261129 and 20261130), fitted on the 41 fitting people with at least 15,000 common rows. | Carries V1 and V2. |
| R1 | Two fixed gains: 0.7318526045166256 L/s per mm (chest) and 0.25301913976066076 L/s per mm (belly), applied to each tape's change over 20 rows; version 1's final least-squares fit on the 41. | Baseline of V1. |
| C-stale | M* with every tape input 4.0 s older (version 1, section 11), its three final fits. | Comparator of V2. |
| R0 | Always 0 L/s. | Floor; harm row. |
| A1, A2, R1d, C-nosize, chest-only, belly-only | Version 1's final fits: A1 with k = 0.1; A2 with 50 tape steps and three seeds; R1d with D = 0, so equal to R1; the three twins of M* with three seeds each. | Descriptive. |
| U1 | Two gains and an offset fitted on each test person's own rows 1 to 6,000, as in version 1 (section 11). | Descriptive; pipeline-doubt flag. |
| C-swap | The frozen M* fed another test person's complete input, as in version 1 (section 11), with the partner rule of section 20, item 7. | Schedule-leak flag. |
| Closed-form descriptive arms | R1 and A1 (k = 0.1) refitted in closed form for the raw target form, the person's own sensor zero and the horizon ladder (version 1, section 16), fitted once at stage P on the 41. | Descriptive. |

Every weight file of the frozen arms is pinned by its SHA-256 in version 1's private run record `run/FINAL.json` (SHA-256 `97f1f9cf3213af8bbcff13ae42b3e2ad0be843e2ee9f41adb8bc0d66fbc305c4`); the fold weights used for the planning values are pinned in `run/FOLDS.json` (SHA-256 `e2ab0237de12ec88c9d35f4d558687f09dccc0c66adb0c6a2b177f3f1d8cec5b`). At seal C0v2 they are published in this folder as NumPy arrays, listed with their SHA-256 in `WEIGHTS-SHA256.json`. The weights carry version 1's deviations 1 and 2 (`../DEVIATIONS.md`): they were fitted while other work shared CPUs 8 to 15, and on 33 to 35 people per fold and 41 in the final fits. Version 1's deviation 3, a reworded line of its `PROTOCOL.json`, touches no weight, code or number.

## 5. Data and rules

Version 1's sections 8 to 10 apply unchanged: reading a recording, the conversions, issue rows 9,000 to E = 100,000, the S1 numbers, the quality rules and the four common-row rules. There is one exception.

**Scoring minimum.** A test person is assessable with at least 3,000 common rows, instead of 15,000. Fitting eligibility is unchanged (at least 15,000 common rows); it matters only for the closed-form descriptive fits of stage P, which use the same 41 fitting people as version 1's final fits.

**Assessable people.** A test person is assessable if their files pass version 1's checks before use (section 10 of version 1), they have at least 3,000 common rows, and E(R1), E(M*) and E(C-stale) are finite and above zero. One set of assessable people serves V1 and V2.

**Floor.** A verdict still needs at least 26 assessable test people; with fewer, both verdicts are "Not assessable".

**Reason for 3,000.** Under 15,000 common rows only 41 of the 48 fitting people qualify. If test people qualify at that rate, the chance that fewer than 26 of the 32 do is 0.176. Under 3,000, 46 of 48 fitting people qualify (persons 43 and 44 have no common row), and that chance is 0.0003. 3,000 common rows are 3,000 issue rows, 4 rows apart, so they span at least 12,000 rows, about 120 s at the measured rate. Each person enters the statistic once, whatever their number of rows; a person with few rows has a noisier error, and the rank statistic limits what one person can do to the result. Row J3 (section 11) reports the primary statistic on the people with at least 15,000 common rows, so the effect of the change is visible.

## 6. The V1 statistic

1. **Error.** E(a, p) is the mean absolute error of arm a for person p over that person's common rows, against the primary target, in L/s (version 1, section 15).
2. **Per-person effect.** L(p) = ln(E(R1, p) / E(M*, p)). Positive values favour M*. L = 0.105 means M*'s error is 10% below R1's; L = −0.105 means it is 11.1% above.
3. **Estimate.** HL is the median of the N = n(n+1)/2 Walsh averages (L_i + L_j)/2 with i ≤ j, over the n assessable people. When N is even it is the mean of the two middle values. It is reported as the typical error ratio exp(−HL) and as a percentage lower error, 1 − exp(−HL).
4. **Test statistic.** W+ is the sum of the ranks of |L| over the people with L > 0.
5. **p-value.** p = min(1, 2 × min(P(W+ ≤ w), P(W+ ≥ w))), w the observed W+, from the exact null distribution in which each rank carries a positive sign with probability 1/2 independently. The distribution is enumerated by dynamic programming over the ranks, with counts in 64-bit integers.
6. **Zeros and ties.** An L exactly equal to 0 is dropped from the ranking and counted as not positive. Tied |L| values take mid-ranks; the null is then enumerated over the doubled mid-ranks, which are whole numbers. No random number is used anywhere in the test or the interval.
7. **Interval.** [w_(k), w_(N+1−k)], the k-th smallest and k-th largest Walsh averages, where k − 1 is the largest c with P(W+ ≤ c) ≤ 0.025 under the null without ties for n people. k is 99, 108, 117, 127, 138, 148 and 160 for n = 26 to 32. Without ties and zeros, 0 lies outside the interval exactly when p < 0.05. For fewer than 6 people k is 0 and the interval is not defined.
8. **Threshold.** T1 = ln(1/0.9) = 0.10536.

## 7. V2

The same machinery on L2(p) = ln(E(C-stale, p) / E(M*, p)), with T2 = ln(1/0.7) = 0.35667, on the same assessable people. If V2 is not Supported, no statement about coupling to the present breath is made, whatever V1 says.

## 8. Multiplicity

Holm's correction over V1 and V2 at family level 0.05, exactly as in version 1, section 15, with the exact p-values: the smaller p is doubled; the larger becomes the larger of itself and the doubled smaller; both are capped at 1.

## 9. Labels and what they mean

The labels are tried in this order, with T the verdict's threshold and the Holm-adjusted p:

1. **Supported:** HL ≥ T, adjusted p < 0.05, and L > 0 in at least two thirds of the assessable people, rounded up (22 of 32, 18 of 26), as in version 1.
2. **Harmed:** HL ≤ −T and adjusted p < 0.05.
3. **Practically no change:** the interval lies strictly inside (−T, T). For V1 this is declared in advance to be out of reach: the interval's expected half-width (0.149) is wider than T1.
4. **Inconclusive:** anything else.
5. **Not assessable:** fewer than 26 assessable people (tried first).

The meaning of Supported is fixed in advance: the typical person's error with M* is estimated at least 10% below R1's, the test finds a difference, and M* helps at least two thirds of the people. It is not "at least 10% with 95% confidence". Whether the whole interval lies above T1 is reported separately, beside the label.

| Outcome | Meaning |
|---|---|
| V1 Supported | For seated adults like these, on this device, the typical person's error with the frozen model is estimated at least 10% below that of two fixed gains, the test finds a difference, and the model helps at least two thirds of them. |
| V1 Harmed | Two fixed gains have a typical error at least 10% below the model's, and the test finds a difference. |
| V1 Practically no change | The whole interval lies within 10% either way. R1's error in L/s would then be the result. Declared out of reach. |
| V1 Inconclusive | These test people do not settle it. With the recorded sensitivity (section 13), a true effect near 10% will most likely read Inconclusive. |
| V2 Supported | The skill comes from the present breath: the model's typical error is estimated at least 30% below that of the same model fed tape readings 4.0 s old. |
| V2 any other label | No statement about the present breath is made. |

**Simple sentences.** The freeze holds the Simple sentence of each outcome: one lead sentence per label and verdict (`PROTOCOL-V2.json`, `simple_sentences`), and for V1 this template, filled in at S4:

> For the typical seated adult like these, on this device, the model had an estimated X% lower error than two fixed gains (95% interval …); it helped A of n people, was at least 11% worse for B, and was worse than answering zero for C.

The three counts A, B and C are the mandatory rows of section 10.

**Version 1's own statistic beside V1, with equal prominence.** On the test people, stage S4 also computes version 1's statistic with its own labels under version 1's rule, exactly as version 1 sealed it (version 1, sections 10 and 15), with version 1's code:

- the people version 1 would score: files that pass the checks before use and at least 15,000 common rows, with E(R1), E(M*) and E(C-stale) finite and above zero so that d is defined;
- d = 1 − E(M*)/E(R1) for V1 and d = 1 − E(M*)/E(C-stale) for V2; the mean of d over those people with the count of d > 0;
- version 1's cell-stratified bootstrap interval and two-sided sign-flip p, with version 1's matrices; Holm over the two p-values;
- version 1's labels, with thresholds 0.10 and 0.30: Supported needs mean d ≥ T, adjusted p < 0.05 and d > 0 in two thirds of the people, rounded up; with fewer than 26 such people the label is "not assessable".

Version 2's verdicts are those of this section's rule. Version 1's labels stand beside them so that a reader sees what version 1's own rule says on the same test people. The outcome's first paragraph, and the summary of its Simple edition, give V1 under version 2's rule and version 1's statistic under version 1's rule side by side, each with its own label. The first sentence of the outcome says whether the two rules agree, and if they disagree it says so and names both labels (`PROTOCOL-V2.json`, `simple_sentences`: `first_sentence_agree`, `first_sentence_disagree`). The Simple sentence for version 1's rule is its lead sentence (`version_1_rule_leads`) followed by this template, filled in at S4:

> Averaged over n people with at least 15,000 usable rows, the model's error was X% lower than that of two fixed gains (95% interval …); it helped A of them, and version 1's rule needs N.

On the fitting people's fold shape, version 1's rule gives Supported with chance 0.27 and version 2's rule with chance 0.86 (section 1).

**The change of question in the outcome.** Both editions of the outcome restate section 1's disclosure in their first section, directly after the paragraph that gives the two rules side by side, whatever the labels: version 2 asks whether the typical person's error is at least 10% lower, where version 1 asked whether the mean relative improvement over people is at least 10%, and the new question was chosen after version 1's fitting results had been seen; on the fitting people's fold values the mean relative improvement is about 12% (the 41 people version 1 would score), against about 26% lower error for the typical person (the 46 people version 2 scores); and on the same fold values P(Supported) is 0.27 under version 1's rule against 0.86 under version 2's, a step that comes mostly from the redesign, not from new evidence. The Technical edition gives section 1's two tables and the paragraph after them. The Simple edition gives this fixed sentence (`PROTOCOL-V2.json`, `simple_sentences`: `change_of_question`), which the freeze holds and stage S4 writes into `results.json` with the other Simple sentences:

> This result answers a different question from version 1's. Version 1 asked whether the model's error was at least 10% lower on average over people; version 2 asks whether it is at least 10% lower for the typical person, a question chosen after version 1's results on the fitting people had been seen. On those people's results the average improvement was about 12% over the people version 1 would score, and the typical person's improvement was about 26% over the people version 2 scores. Imagining many sets of 32 test people drawn from those results, version 1's rule gives "Supported" about 27 times in 100 and version 2's rule about 86 times in 100: most of that difference comes from the new design, not from new evidence.

## 10. Mandatory rows beside V1

These stand beside V1 with equal prominence in both editions and carry no label:

- **Counts.** The number of assessable people with L > 0 (helped); with L ≤ −T1, that is E(M*) ≥ 1.111 × E(R1) (at least 11% worse); and with E(M*) > E(R0) (worse than answering zero). Each has an exact Clopper-Pearson 95% interval, computed with NumPy and the standard library only, by bisection on the binomial distribution.
- **Errors.** The mean and the median of E in L/s of R0, R1, M*, C-stale and U1 over the assessable people; for U1 over those for whom it is available, with the count of the others.
- **Size in L/s.** The HL of E(R1) − E(M*) in L/s, with its Walsh interval (section 6, item 7).

## 11. Descriptive rows

These carry no label. Where an interval is given it comes from an unstratified person bootstrap: `U = numpy.random.default_rng(20261128).random((10000, n))`; resample b draws the people at positions floor(U[b, j] × n), j = 0 to n − 1, with the assessable people in version 1's order (cells in the order `ALLOCATION.json` lists them, ascending subject number inside a cell); the interval runs from the 2.5th to the 97.5th percentile of the 10,000 values, by `numpy.percentile` with its default method.

- **J1. Version 1's statistic on version 2's assessable people.** Mean d = 1 − E(M*)/E(R1) with version 1's cell-stratified bootstrap interval and sign-flip p (version 1, section 15, the same matrices), and the count with d > 0, on version 2's assessable people, so that the effect of the scoring minimum alone can be seen (version 1's own rule, on the people it would score, stands beside V1: section 9). Labelled "version 1 statistic on version 2's assessable people, no verdict (version 1's own rule is reported beside V1); its test rejects about 10% of the time at a true mean d of zero on the fitting shape".
- **J2. Trimmed mean.** The 20% trimmed mean of L: floor(0.2n) people dropped at each end, with its bootstrap interval.
- **J3. Primary on long recordings.** HL, exact p (not adjusted) and interval of L on the assessable people with at least 15,000 common rows. The people with 3,000 to 14,999 common rows are listed apart with their L.
- **J4. Two-person stability.** The V1 label recomputed without the two largest L, and again without the two smallest L, each with Holm against V2's unadjusted p and without the floor; the count rule takes two thirds of the people left. If values tie at the cut, people are taken in version 1's order: among the largest the later person leaves first, among the smallest the earlier.
- **J5. Airflow-swing hypothesis, declared in advance.** On fitting people, M* helped less, or harmed, where airflow swings were small: Spearman ρ(L, E(R0)) = 0.45; HL of L was −0.43 for the 5 of 46 people with E(R0) below 0.30 L/s and +0.36 for the 41 at or above. On test people: Spearman's ρ(L, E(R0)), and the HL of L with the counts of people and of L > 0, for E(R0) below 0.30 L/s and at or above it. This row tests nothing; a confirmatory test of the hypothesis would need new people.
- **J6. Version 1's section 16, unchanged.** The error in L/s of every arm (mean, median, bootstrap interval of the mean); the share of the gap between R1 and U1 that M* closes, expected to read "not defined" because on fitting people U1 was not better than R1 (median E(U1)/E(R1) 1.048; U1 beat R1 in 13 of 41); errors by pressure step; errors inside and outside the shutter flag and the movement flag; errors by sex and by group as group means only; the raw target form; each person's own sensor zero; the horizon ladder, labelled as forecasts; R1d, C-nosize, chest-only and belly-only; the count of issue rows each quality rule removes. Section 20, items 4 to 6, fixes how these are aggregated.

A method tried after a test result has been seen is a new method and is labelled exploratory.

## 12. Flags

Flags never change a label. Each is reported beside every result.

- **Pipeline doubt.** U1 beats R0 in fewer than ceil(0.8 n) assessable test people. U1 "not available" counts as not beating R0. This replaces version 1's sensitivity gate as a check of the pipeline; on fitting people with at least 3,000 common rows, U1 beat R0 in 45 of 46 and R1 by the folds in 43 of 46.
- **Schedule leak.** The lower end of the exact Walsh interval (section 6, item 7) of ln(E(R0)/E(C-swap)) is above 0, both errors taken on the rows common to the person and the partner, over the assessable people with at least 3,000 such rows. With fewer than 6 such people the flag reads "not computable".

## 13. Recorded operating characteristics

These are written into `FREEZE.json`. They are not gates. They come from the 46 single-seed fold values of L of the fitting people with at least 3,000 common rows: 41 from version 1's fold tables (`FOLD-TABLES.json`, SHA-256 `7aaae9d65db15e3f100b64b442fc8ae6fe54e2f8dacce6732a7d9e09201a2dd2`) and persons 31, 33, 37, 47 and 53 from their own fold's saved weights, which stage P7 re-scores with the version 2 code. Their HL is 0.296, 35 of the 46 are above zero, and their population pseudo-median θ = 0.295 is the planning effect (typical error ratio 0.744, about 26% lower error).

**The simulation.** n ~ Binomial(32, 46/48), floor 26; n people drawn with replacement from the 46 values; shift model L − θ + δ, so that δ is the population pseudo-median; a normal jitter of standard deviation 1e-9 that only breaks the ties made by resampling; the labels of section 9 with the two-thirds count rule, V1 alone at level 0.05 (level 0.025 is Holm's worst case and is reported apart); 20,000 replicates per point and 6,000 per step of 0.01 in δ. Every replicate is computed with the version 2 code (`v2lib/statistics.py`); seeds `default_rng([20261202, 1101, …])`. The protocol writer recomputed every value below for this issue, on fitting people only (record SHA-256 `ae40c49d6204040b60d93c52060d012669ba2751a5414a6292f979e1457eada6`).

| Quantity | Value |
|---|---|
| P(Supported) at θ | 0.86 (n = 32: 0.85; n = 26: 0.80; at level 0.025: 0.82) |
| P(Supported) at 0.75 θ, 0.5 θ | 0.68, 0.37 |
| P(Supported) at δ = T1 (exactly 10%) | 0.20 |
| P(Supported) with no effect (δ = 0) | 0.026 |
| Detectable effect, 80% power | δ = 0.27, 24% lower error |
| Effect with 50% power | δ = 0.17, 16% lower error |
| Detectable effect at level 0.025 | δ = 0.29, 25% lower error |
| Detectable effect with n = 26 | δ = 0.30, 26% lower error |
| What the two-thirds rule costs, against "more than half" on the same replicates | P(Supported) at θ 0.86 instead of 0.90 (0.90475 before rounding), at δ = T1 0.20 instead of 0.27, with no effect 0.026 instead of 0.029; detectable δ 0.27 instead of 0.25, effect with 50% power 0.17 instead of 0.16 |
| No effect: two-sided rejection; interval coverage | 0.051; 0.949 |
| No effect: P(Practically no change) | 0.001 |
| Median half-width of the V1 interval | 0.149 (n = 32: 0.145; n = 26: 0.163) |
| P(interval wholly above T1) at θ | 0.66 |
| P(not assessable), exact | 0.0003 (46/48 qualify); 0.015 (44/48); 0.176 under version 1's 15,000 rows (41/48) |
| Smoothed bootstrap check (kernel sd 0.05) | P(Supported) 0.86 at θ; rejection 0.049 with no effect |

**Sensitivity rows.** On the 41 people with at least 15,000 common rows: θ = 0.271, P(Supported) 0.76, detectable δ 0.31 (27% lower error). On three-seed fold values of 44 people (from the question-first designer's design fits): θ = 0.329 (ratio 0.720), P(Supported) 0.93, detectable δ 0.24 (21%), and 0.27 (24%) at level 0.025. Jointly with V2 under Holm (three-seed, paired): P(V1 Supported) 0.93; 0.91 if V2's true effect is half its fold value; 0.79 with V1 at 0.75 θ and V2 at half.

**V2.** Version 1's records hold no out-of-sample C-stale value, so V2's figures come from the question-first designer's three-seed fold fits of A3 and C-stale (44 people), made for design only. θ2 = 0.613 (typical ratio M*/C-stale 0.54). At level 0.025, P(V2 Supported) is 0.995 at θ2, 0.89 at 0.75 θ2 and 0.50 at exactly T2. Detectable effect at level 0.025: δ = 0.44, 36% lower error. Median half-width 0.155, below T2. The count rule makes no difference here: on these values M* beats C-stale for 40 of the 44 people.

**Robustness facts on fitting people.** At the 41-person planning effect, P(Supported) under version 2's rule is 0.90 for 32 people drawn without persons 62 and 71, and 0.74 when both are among the 32: with the two-thirds rule, two people whom M* harms take away two of the positives that Supported needs. The leave-one-out range of HL is 0.260 to 0.291, against 0.103 to 0.172 for version 1's mean d. The two most extreme people carry 64% of the squared deviation of d and 37% of that of L. Version 1's sign-flip test, with its own 100,000-row matrix, rejects 0.101 of the time (0.097 towards M*) at a true mean d of zero on the fold shape, against 0.05 nominal (20,000 replicates of 32 people).

**What this means.** Version 2 has 80% power for a typical 24% lower error and 50% power for 16%. Version 1 aimed at a detectable effect of at most 20% on its own scale, the mean relative improvement; that aim is not met, and version 2's own detectable effect, on the scale of the typical person, is above 20% too. A true effect near the 10% threshold will most likely read Inconclusive. The planning values are optimistic, because they come from the same folds that chose A3.

If the admission reviewer's independent recomputation differs from these values by more than 0.02 on the detectable δ or 0.03 on P(Supported) at θ, the lead resolves the difference before the seal.

## 14. Stage P and the reviews

Stage P runs on the fitting people only, before seal C0v2, on CPUs 8 to 15 with 8 threads (`run_v2.py weights`, then `run_v2.py P`). Each check is a stop gate on identity or code only; none can change a rule, a number or a model. If any check fails there is no seal: the code is fixed, stage P is run again from the start, and the reviews are made again.

**Re-running stage P.** Stage P writes the descriptive fits of P6 and the planning values of P7 first into a staging folder inside its output folder, outside the repository. Only when P1 to P7 have all passed are they copied into this folder, each checked by its SHA-256, and the fits added to `WEIGHTS-SHA256.json`. After a failed check nothing in this folder has changed, and stage P runs again from the start with a new output folder. If stage P has passed and a later review leads to a fix of the code or to a change of a protocol file, `run_v2.py reset-P` first removes what that run copied into this folder (`weights/descriptive/`, `PLANNING-VALUES.json` and the fits' entries in `WEIGHTS-SHA256.json`); it removes nothing unless `WEIGHTS-SHA256.json` comes back to the SHA-256 that the run's `P-RECORD.json` recorded at its start, and it refuses once `FREEZE.json` exists. Stage P refuses to start while files of an earlier run are in this folder.

**What stage P pins.** `P-RECORD.json` records the SHA-256 of every code file and of the three protocol files (P3's tests read `PROTOCOL-V2.json`), and the versions of Python, NumPy and the PyTorch that P4 compares against. It takes these SHA-256 when it starts and again when it ends, and records those of its end and whether the two agree (`pinned_files_unchanged_during_the_run`): if a file changed while the checks ran, stage P does not pass and writes nothing into this folder. The freeze is written only if the code and the three protocol files are byte for byte those that stage P recorded, the versions are those of section 18, every file listed in `WEIGHTS-SHA256.json` equals its SHA-256 and no unlisted weight file is present (section 20, item 9). So any change to the code or to any of the three protocol files after stage P, a change of wording included, needs `reset-P`, a new stage P from the start and the reviews again (section 17).

- **P1. Identity.** Version 1's four records (`FOLD-TABLES.json`, `run/FOLDS.json`, `run/FINAL.json`, `run/GATES.json`; SHA-256 `7aaae9d65db15e3f100b64b442fc8ae6fe54e2f8dacce6732a7d9e09201a2dd2`, `e2ab0237de12ec88c9d35f4d558687f09dccc0c66adb0c6a2b177f3f1d8cec5b`, `97f1f9cf3213af8bbcff13ae42b3e2ad0be843e2ee9f41adb8bc0d66fbc305c4`, `b6f95e04d4caff3d9c6f37dbbf26fcb5701582ee958d6f9e14f483a45108b8f5`) equal their pins. Every file listed in `WEIGHTS-SHA256.json` equals its SHA-256, which equals the SHA-256 that `run/FINAL.json` or `run/FOLDS.json` records for it, and no unlisted weight file is present. `run/FINAL.json` describes every frozen arm exactly as the code does. R1's gains equal the numbers of section 4 exactly. `ALLOCATION.json` here equals version 1's byte for byte. Version 1's code files that version 2 imports equal their SHA-256 at commit 16a6586.
- **P2. Reproduction**, within 1e-9 L/s, on the 41: the in-sample errors of M* and C-stale recorded in `run/GATES.json`, and the fold errors of A3, R1 and R0 recorded in the fold tables, from the fold weights.
- **P3. Statistics code on invented data** (`tests_v2/`, run by stage P): the exact null equals brute force for n ≤ 14, and with ties; the k table is correct; test and interval agree on 10,000 invented tie-free samples; zeros, ties, the labels, Holm and Clopper-Pearson are checked on hand-built cases; the gate of the downloader, the weight checks, the freeze and the scoring gate are checked on throwaway files.
- **P4. Export.** For every frozen network arm and seed, the NumPy forward pass is within 1e-5 L/s of the library in 64-bit, on every 25th common row of each of the 41. The library's version is recorded (section 18).
- **P5. Causality.** Version 1's causality test (section 14 of version 1: 200 drawn common rows per person, later rows replaced by noise or cut off, tolerances 1e-9 for inputs and 1e-6 L/s for outputs) on the 46 fitting people with common rows, for every arm of version 2, with the version 2 code. The arms tested are R0, R1, R1d, A1, A2, M*, C-stale, C-nosize, chest-only and belly-only; U1, the person's own rule, with its estimate for the primary target and for the raw form; and R1 and A1 refitted for each of the five closed-form descriptive forms (raw, own sensor zero, horizon ladder at 20, 50 and 100 rows): 22 estimates for a person for whom U1 can be fitted, 20 otherwise. The other estimates of stage S3 use these estimating functions with another target or input: M* without a refit in the raw and own-zero forms is M*, U1 of the own-zero form is U1's rule fitted to that form's flow, and C-swap is M* fed another person's input.
- **P6. Closed-form descriptive fits.** R1 and A1 (k = 0.1) refitted on the 41 for the raw form, the own sensor zero and the horizon ladder at 20, 50 and 100 rows; written to the staging folder, then, once P1 to P7 have passed, under `weights/descriptive/` and added to `WEIGHTS-SHA256.json`.
- **P7. Planning values.** The 46 values of L regenerated by the version 2 code from the fold weights (persons 31, 33, 37, 47 and 53 from their own fold's saved weights) equal version 1's fold tables and `EXTRA-SCORES.json` within 1e-9 L/s. They are written to `PLANNING-VALUES.json` with subject numbers and no groups, in the staging folder first and in this folder once P1 to P7 have passed.

**Reviews**, each by a separate person:

- an **admission reviewer**, with code of their own: compares the allocation byte for byte (this folder's copy, version 1's file, and a recomputation by `../allocate.py --check`); recomputes the operating characteristics of sections 1 and 13; checks the D2 gate of the downloader in dry runs; checks that version 1's code, allocation and manifest are byte for byte as at commit 16a6586 and that the only files of version 1's folder changed since then are the five wording files of its deviation 3 (section 15); reads `P-RECORD.json`;
- a **freeze reviewer** who did not run stage P: reruns P1 and P2 with code of their own;
- a **reader** of the Technical and Simple editions.

## 15. Seals and stages

| Seal or stage | What happens | What it opens |
|---|---|---|
| **C0v2** | One public-main commit adding `models/chest-belly-airflow/v2/`: `PROTOCOL-V2.md`, `PROTOCOL-V2-SIMPLE.md`, `PROTOCOL-V2.json`; a byte-identical `ALLOCATION.json` and `pins/SHA256SUMS.txt`; `fetch.py`; `run_v2.py`, `v2lib/` and `tests_v2/` (importing version 1's pipeline unchanged, with hashes); `WEIGHTS-SHA256.json` with `weights/` and `fold-weights/`; `PLANNING-VALUES.json`; `FREEZE.json`; `NOTICE.md`; `DEVIATIONS.md` with no deviation. Version 1's folder stays as it is on the public main branch at commit 2f17c8d and never receives a `FREEZE.json` (below). The lead pushes it after the three reviews. | The 64 files of the test people. |
| D2 | A dry run first, then the 64 count and unit files of the 32 test people (530,384,910 bytes), by `fetch.py --stage D2`. Requests to the data host: 68 if every address answers directly, at most 135 if each file address redirects once, at most 203 if each file is also asked for once more after status 429 or 5xx; before them, one `git ls-remote` asks the public repository for the tip of its main branch. | |
| S3 | `run_v2.py S3`: first the checks of `FREEZE.json` against this folder (below), then the checks before use and reading; the quality report with the assessable list, written to `QUALITY-REPORT.json` and hashed before any estimate; the causality test on the test people; the estimates of every arm, U1, C-swap and the closed-form arms included, with each person's rows and targets, written privately. `SCORE-LOCK.json` lists the SHA-256 of the quality report, the causality record, the freeze and every estimate file. No error is computed. | |
| **C3v2** | `QUALITY-REPORT.json` and `SCORE-LOCK.json` are pushed to the public main branch. | Scoring. |
| S4 | `run_v2.py S4` asks the public repository for the tip of its main branch (one `git ls-remote`; it has no option to use a local copy) and refuses until C3v2 is public. It then makes the checks of `FREEZE.json` (below) and checks every file against the score lock, which must name this `FREEZE.json`. One scoring run: every error, both verdicts, version 1's statistic under version 1's rule (section 9), the rows of sections 10 to 12; `results.json` is written once, with the label that `FREEZE.json` records (section 20). An independent replay with separate code must agree within 1e-9 L/s with identical labels; a disagreement becomes a numbered deviation, and `results.json` is not re-issued. Technical and Simple editions of the results, each read by a separate reader. | |
| **C4v2** | The results, the per-person error tables (subject numbers, no groups) and both editions of the results. | |

The lead pushes each seal. Any change after C0v2 is a numbered deviation with its reason and time in `DEVIATIONS.md` in this folder.

**Checks of `FREEZE.json` at S3 and S4.** Before anything else, S3 and S4 check that `FREEZE.json` names the three protocol files and the allocation as in this folder (as the downloader does), that its `code_sha256` equals the SHA-256 of every code file of this folder, that its `weights_list_sha256` equals the SHA-256 of `WEIGHTS-SHA256.json` and every listed weight file equals its SHA-256, that its `planning_values_sha256` equals the SHA-256 of `PLANNING-VALUES.json`, that its `v1_code_sha256` names version 1's imported code, and that version 1's folder holds no `FREEZE.json`. Any difference stops the stage.

**Version 1's files.** Version 2 depends on version 1's code (the files of `pipeline/` and `run_s2.py`), its allocation and its manifest (`pins/SHA256SUMS.txt`). These are byte for byte as at commit 16a6586, version 1's outcome, and `v2lib/v1code.py` and stage P check the code and the allocation against their SHA-256 at that commit. Every other file of version 1's folder is also unchanged since 16a6586 (`PROTOCOL.md`, `PROTOCOL-SIMPLE.md`, `NOTICE.md`, `allocate.py`, `fetch.py`, `run_s1.py`, `timing_probe.py`, `TIMING-PROBE.json`, `.gitattributes` and `tests/`) except five, which changed in wording only on public main commit 2f17c8d, as version 1's deviation 3: one line of `PROTOCOL.json` (`rights.lease`) was reworded to remove a private quotation from a public file, and `DEVIATIONS.md`, `DEVIATIONS-SIMPLE.md`, `OUTCOME.md` and `OUTCOME-SIMPLE.md` were changed to record this. Version 1 records three deviations; none changes a rule, a number or the code. Version 2 changes none of version 1's files.

## 16. Downloader

`fetch.py` in this folder is the only route to the test people's files. It uses the standard library only and has two stages: `pins` (licence, manifest, subject table and dataset page, no recording) and `D2`. It has no D1 stage. Stage D2 opens only if all of these hold:

- `ALLOCATION.json`, `PROTOCOL-V2.md`, `PROTOCOL-V2-SIMPLE.md`, `PROTOCOL-V2.json`, `fetch.py` and `FREEZE.json` of this folder are on the public main branch byte for byte;
- this folder's `ALLOCATION.json` equals `../ALLOCATION.json` byte for byte and has the SHA-256 `046384ee…`;
- `FREEZE.json` has `"schema": "interoceptomics-freeze/2"`, `"study": "chest-belly-airflow"`, `"protocol_version": 2`, `"allocation_sha256"` equal to the SHA-256 of `ALLOCATION.json`, and `"protocol_sha256"` naming the SHA-256 of each of the three protocol files as in this folder;
- version 1's folder holds no `FREEZE.json`, neither in the checkout nor on the public main branch;
- at a real run, the licence, manifest, subject table and dataset page are read again and equal their pins before any recording is requested.

The list of files comes from `ALLOCATION.json` alone. Pacing, the user agent, the redirect rule, the retry rule, logging before and after each request, the destination outside the repository and the SHA-256 check of every file are as in version 1, section 20. A real run first asks the public repository once for the tip of its main branch (`git ls-remote`, logged before and after); it then makes 68 requests to the data host if every address answers directly, at most 135 if each file address redirects once, and at most 203 if each file is also asked for once more after status 429 or 5xx (one more try per file, then a halt). A real run whose local checks fail makes no request at all, not even the `git ls-remote`. The gates guard against mistakes; they do not stop a person who edits the script, and the reviews are the check on that.

## 17. Stop rules

| If | Then |
|---|---|
| Any of P1 to P7 fails | No seal. Nothing in this folder has changed; the code is fixed, stage P is run again from the start with a new output folder, and the reviews are made again. |
| A review after a passed stage P leads to a fix of the code, or any of the three protocol files changes after stage P | `run_v2.py reset-P`, then stage P again from the start, and the reviews again; never after `FREEZE.json` exists. The freeze refuses code or protocol files other than those stage P recorded. |
| The admission reviewer's recomputation differs by more than 0.02 on the detectable δ or 0.03 on P(Supported) | The lead resolves it before the seal. |
| The lead answers L2, L3 or L4 (section 19) otherwise than this text is written for | This protocol is re-issued and admitted again before the seal. |
| A pin differs at a download; a download returns 429 or 5xx; a redirect is not allowed | As version 1, section 19. |
| Somebody views a test person's data before C0v2 is public | That person is dropped and the event is recorded. |
| At S3 or S4, `FREEZE.json` does not fix the protocol, code, weights or planning values in this folder | The stage stops before it reads a recording (S3) or computes an error (S4). |
| The causality test fails on a test person after D2 | A numbered deviation, and the results are labelled with it. |
| A test person's file is unreadable or fails the check against the unit file | The person is excluded and listed (version 1, sections 8 and 10). |
| Fewer than 26 test people are assessable | Both verdicts are "Not assessable". |
| The independent replay disagrees | A numbered deviation; `results.json` is not re-issued. |

## 18. Environment

Version 1's pins hold (section 21 of version 1): CPython 3.14.8, NumPy 2.5.5, PyTorch 2.15.0 CPU build (`2.15.0+cpu`, used only by the export check P4), the package list with SHA-256 `6bd4184809472e6a647e2de67306146da1e5c731fd1d85d98f29c2a74d4a7675`. Stage P records the versions of Python and NumPy and of the PyTorch that P4 compares against in `P-RECORD.json`; the freeze is written only if they are these, and `FREEZE.json` copies them (`environment_at_stage_P`). Stage P, S3 and S4 run on CPUs 8 to 15 by `taskset`, with 8 threads. The load of CPUs 8 to 15 is logged before and after each stage. No rule depends on wall-clock time; with no fit, version 1's slow-fit rule is moot.

## 19. Lead decisions

This text is written for the recommended answer to each. The lead answered all four as recommended (yes) after the first admission review, together with the repairs listed under Status. The answers are recorded in `FREEZE.json`, and stage S4 takes the label of the results from there (section 20).

| | Decision | Recommended answer | If answered otherwise |
|---|---|---|---|
| L1 | Read version 1's section 23 and the lead's decision "No reserve" as allowing one confirmatory use of the 32 never-opened people: they were never used for any test, and version 2 tests version 1's own models on version 1's allocation. | Yes. | The results are labelled exploratory (section 20); nothing else changes. |
| L2 | Accept the recorded sensitivity knowingly: 80% power for 24% lower error, 50% for 16%; a true effect near 10% will most likely read Inconclusive; version 1's 20% aim is not met. | Yes. | The protocol is re-issued before admission. |
| L3 | Publish the frozen weights, the fold weights used for the planning values, and the planning values at C0v2. | Yes. | The protocol is re-issued before admission. |
| L4 | Confirm that version 1's folder never gets a `FREEZE.json`. | Yes. | The protocol is re-issued before admission. |

## 20. Labelling, limits and the rules completed here

**Labelling.** With the lead's answer yes to L1, results are labelled "held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1". Had the lead kept the literal reading of "No reserve", they would be labelled "exploratory held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1". `FREEZE.json` records the lead's answer and the label that follows from it. Stage S4 copies that label into `results.json` and writes no label of its own; a `FREEZE.json` whose label does not follow from its answer to L1 stops S4. After D2 all 80 people are spent, and any later method tried on them is exploratory.

**Limits.** Version 1's section 23 applies (one laboratory, one device, one session each; young adults; pressure order tied to time; the target is the device's own flow; flow through both limbs; R1 fitted by squared error and scored by absolute error; zero and small flows; 32 test people; self-reported size values; what was known before the split; the schedule partly unclear), with its last item ("No reserve") read as in L1. Six more:

1. The estimand is the typical person (a pseudo-median of person-level log error ratios), not the mean error over people.
2. On fitting people the failures of M* fall mainly on people with small airflow swings (section 11, J5).
3. The planning values are optimistic: they come from the folds that chose A3.
4. People with few common rows have noisier errors.
5. The frozen weights carry version 1's deviations 1 and 2.
6. The question was changed after version 1's fitting results had been seen (section 1). On the fitting people's fold values the redesign raises the chance of Supported from 0.27 under version 1's rule to 0.86 under version 2's; version 1's own statistic and label are therefore reported beside version 2's, and both editions of the outcome restate the change and its effect (section 9).

**Rules completed by the protocol writer.** The judge's outline left these open; each is fixed here:

1. One set of assessable people serves V1 and V2: at least 3,000 common rows, files that pass the checks before use, and E(R1), E(M*) and E(C-stale) finite and above zero (section 5).
2. The interval's k comes from the null without ties for n, the number of assessable people, zeros included; for fewer than 6 people the interval is not defined (section 6).
3. J1 is computed on version 2's assessable people with version 1's matrices; J4 uses Holm against V2's unadjusted p and no floor, and breaks ties at the cut by version 1's order (section 11).
4. Errors by pressure step and inside and outside a flag are, for each step or side, the mean over people of each person's mean absolute error over their rows there, with the count of people. Errors by sex and by group are group means of E.
5. The descriptive closed-form arms use A1's k = 0.1 chosen in version 1's folds, are fitted on the 41 and scored on the assessable test people. The person's own sensor zero is the smallest of the most frequent counts in rows 1 to 6,000. The raw and own-zero forms also score the frozen M* without a refit, labelled so, and U1 refitted on the person's own rows for that form.
6. The mean and median error of U1 in section 10 are over the people for whom U1 is available, with the count of the others.
7. C-swap's partner is the next test person in key order in the same cell, wrapping round, skipping people whose files are unreadable or fail the check against the unit file. Schedule leak uses R0 and C-swap on the same rows (section 12).
8. S3 writes each person's rows and targets beside the estimates; S4 computes errors only after C3v2 is public, and refuses otherwise.
9. `FREEZE.json` is written only if stage P passed and records that its code and protocol files stayed the same while it ran, the code and the three protocol files are byte for byte those that stage P recorded, stage P recorded the versions of section 18, `WEIGHTS-SHA256.json` and `PLANNING-VALUES.json` are the files stage P wrote, every listed weight file equals its SHA-256 and no unlisted weight file is present, and the document passes the downloader's own checks; it is checked before it is written. It records the lead's answers, the labelling that follows from L1, and the versions stage P ran with.
10. The fold R1 gains, which version 1 kept only inside `run/FOLDS.json`, are written as NumPy arrays from it, with no new number.
11. The downloader's dry run reads the remote's address from the effective git configuration; a real run whose local checks fail asks nothing of the network.
12. Version 1's statistic beside V1 (section 9) uses the people version 1 would score, with E(R1), E(M*) and E(C-stale) finite and above zero so that d is defined, and version 1's code for every step.
13. Stage P stages its outputs and copies them into this folder only after every check has passed; `reset-P` undoes a passed stage P before a re-run (section 14).

## 21. Changes from version 1, with reasons

| # | Change | Reason |
|---|---|---|
| 1 | Frozen models; no refit (fit budget 36 → 0). | Refitting after the results were seen would add freedom. The final fits were made under version 1's sealed rules. |
| 2 | Primary statistic: HL of L = ln(E(R1)/E(M*)) with the exact Wilcoxon signed-rank test and the exact Walsh-average interval, instead of mean d with the cell bootstrap and the sign-flip test. With it the question changes: from the mean relative improvement over people to the typical person's error ratio. | d is bounded at 1 and unbounded below, and two people carry most of its spread. On the fold shape, version 1's test rejects 0.101 of the time at a true mean d of zero; the version 2 test rejects 0.051 with no effect, and is exact and deterministic. Effect of the change of question: on the fold values, P(Supported) 0.27 under version 1's rule against 0.86 under version 2's (section 1). Version 1's own statistic and label are reported beside version 2's (section 9). |
| 3 | Scoring minimum 3,000 common rows instead of 15,000. | P(not assessable) falls from 0.176 to 0.0003 (section 5). |
| 4 | The sensitivity gate and the detectable-effect gate become stated facts and recorded operating characteristics; the expected half-width is recorded. | Their outcomes on the fitting people are already known. A gate whose outcome is known before it is set tests nothing. The pipeline check moves to the pipeline-doubt flag on test people. |
| 5 | Descriptive intervals use the unstratified person bootstrap. | With 4 test people per cell, resampling inside cells understates the variance by a quarter. |
| 6 | Mandatory harm rows, version 1's statistic under version 1's rule, the two-person stability row, the trimmed mean, the 15,000-row row and the airflow-swing hypothesis are added. | They show how often the model fails, what version 1's own rule says, and whether the verdict rests on a few people. |
| 7 | The schedule-leak flag uses the exact Walsh interval. | One machinery throughout. |
| 8 | Harm is the mirror of the threshold, L ≤ −T. | Symmetric on the log scale; no arbitrary cut-off. |
| 9 | A new folder with its own downloader (D2 only) and freeze schema `interoceptomics-freeze/2`; version 1's folder never receives a `FREEZE.json`. | Version 2 changes none of version 1's files, and version 1's D2 gate stays closed. |

**Kept from version 1:** the allocation, the reading rules, the target, the quality rules apart from the scoring minimum, the count rule for Supported (two thirds of the assessable people, rounded up), Holm, the floor of 26, the CPUs, the reviews and both editions. The numbers 10% and 30% are kept, but they now apply to the typical person's error ratio instead of the mean relative improvement, so the thresholds are not unchanged (section 1).

## 22. What will be published

In this folder, at the seals of section 15: both editions of this protocol and `PROTOCOL-V2.json`; the byte-identical allocation and manifest; the downloader; the code and its tests; the frozen weights as NumPy arrays with their SHA-256 list; the planning values; the freeze; the quality report; the score lock; `results.json`, with version 1's statistic under version 1's rule beside version 2's verdicts; per-person error tables under the dataset's subject numbers and without groups; the Technical and Simple editions of the results; `NOTICE.md`; `DEVIATIONS.md`.

No recording, no waveform and no per-sample estimate is committed, and the subject table is not committed. The project's own code is under the repository's CC0 1.0 dedication. The weights, the planning values and the results are derived from the dataset, which keeps its CC BY 4.0 licence; its attribution (`../NOTICE.md`) stays with them.

## 23. Code

| File | What it does |
|---|---|
| `fetch.py` | The downloader of section 16. |
| `run_v2.py` | The stages `weights`, `P`, `reset-P`, `freeze`, `S3` and `S4`. |
| `v2lib/constants.py` | Version 2's numbers. |
| `v2lib/v1code.py` | Imports version 1's pipeline and S2 runner after checking each file's SHA-256 at commit 16a6586, from version 1's folder placed last on the import path, and checks that every imported module is one of those files. |
| `v2lib/statistics.py` | Walsh averages, HL, the exact signed-rank test with mid-ranks, the interval, Holm, the labels, Clopper-Pearson, the bootstrap, the trimmed mean, Spearman's ρ. |
| `v2lib/arms.py` | The frozen arms read and checked from their files, the fold arms, the closed-form descriptive fits, the estimates of one person. |
| `v2lib/results.py` | Per-person errors to verdicts, version 1's statistic under version 1's rule (with version 1's code), mandatory rows, descriptive rows, flags and Simple sentences. |
| `tests_v2/` | Tests on invented data only (stage P3). |

Run the tests with `python3 -I -B -m unittest discover -s tests_v2 -t .` in this folder.
