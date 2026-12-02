# Chest and belly tape measures and device airflow: outcome of protocol version 2

Simple edition, 3 December 2026; the Technical edition governs wherever the two differ. [Technical edition](OUTCOME-V2.md) · [Results](results.json) · [Per-person errors](ERRORS-PER-PERSON.json) · [Quality report](QUALITY-REPORT.json) · [Deviations](DEVIATIONS.md) · [Protocol, Simple edition](PROTOCOL-V2-SIMPLE.md) · [Outcome of version 1, Simple edition](../OUTCOME-SIMPLE.md) · [Data credit](NOTICE.md)

## Summary

Version 2's rule and version 1's own rule agree: the main question reads Supported under both, and the question about the present breath reads Supported under both.

**The test in a few lines.** Adults sat with one tape measure around the chest and one around the belly. They breathed through a face mask, and a device at the mask gave the airflow. The device works the airflow out from pressure readings, by the dataset authors' formula. A small computer model estimates that airflow from the two tapes and a few facts about the person's body. These body-size values are height, weight, sex, chest depth and chest width. The model uses no airflow reading of the person and no calibration on them. It was fitted earlier, on other people. Here it was tested once, on **held-out** people. Held-out means that nobody had fetched or used their recordings before the plan and the model were fixed and public.

**Words needed to read the result.**

- **Two fixed gains** is the simple rule that the model has to beat. A gain is a number by which a tape's change is multiplied. There is one gain for each tape, and both are the same for everybody.
- A recording has about 100 rows a second. A **usable row** is a row that passes the plan's quality rules. The Technical edition calls it a common row.
- A person's **error** is the average gap between the estimates and the device's airflow, over that person's usable rows. It is given in litres per second (L/s). A smaller error is better.
- The **typical person** is a kind of middle of the group. A person's result is how far the model's error lies below the other error. Take each person's result, and the average of every pair of results. The typical value is the middle one of all of these. One or two extreme people hardly move it.
- A **95% interval** is a range around an estimate. It shows how uncertain the estimate is: the wider the range, the less certain.
- **Supported** is the plan's label for "yes". Each rule for it was written down before the test.

**The main question under each rule, side by side.** Does the model beat two fixed gains by at least 10%? Version 2 of the plan asks this for the typical person. Version 1 asked it for the average over people. Both rules were applied to the same test people. Each has its own label.

| | The main question under version 2's rule | Version 1's measure under version 1's own rule |
|---|---|---|
| Label | **Supported** | **Supported** |
| Asks about | The typical person | The average over people |
| People scored | 29, each with at least 3,000 usable rows | 28, each with at least 15,000 usable rows |
| The result, in the plan's fixed sentences | The model fitted on other people beat two fixed gains by at least the 10% that counts, and the test found a difference. For the typical seated adult like these, on this device, the model had an estimated 35% lower error than two fixed gains (95% interval 20% lower to 45% lower); it helped 22 of 29 people, was at least 11% worse for 4, and was worse than answering zero for 3. | Under version 1's own rule, the model beat two fixed gains: the average improvement was at least 10%, the test found a difference, and the model helped at least two thirds of the people. Averaged over 28 people with at least 15,000 usable rows, the model's error was 24% lower than that of two fixed gains (95% interval 11% lower to 35% lower); it helped 21 of them, and version 1's rule needs 19. |

**The question changed.** This result answers a different question from version 1's. Version 1 asked whether the model's error was at least 10% lower on average over people; version 2 asks whether it is at least 10% lower for the typical person, a question chosen after version 1's results on the fitting people had been seen. On those people's results the average improvement was about 12% over the people version 1 would score, and the typical person's improvement was about 26% over the people version 2 scores. Imagining many sets of 32 test people drawn from those results, version 1's rule gives "Supported" about 27 times in 100 and version 2's rule about 86 times in 100: most of that difference comes from the new design, not from new evidence.

So, on the fitting people's results, version 2's label was much easier to reach than version 1's. That is why the two rules stand side by side here. On the test people, both read Supported.

**The second question: Supported under both rules.** The model's skill comes from the present breath: it had at least 30% lower error than the same model fed tape readings 4 seconds old. **Stale input** is the name for such old readings: the model is fed what the tapes showed 4 seconds earlier. The plan gives the reason for this question. Breathing is regular, so a model fed old readings can still follow its rhythm. If the old readings did almost as well, the model's skill might be rhythm alone. Here they did not: the next section gives the numbers.

**The label of the results.** The results file carries this label: "held-out test under protocol version 2, designed after version 1's fitting-people results; models fixed under version 1".

**What stands beside the labels.**

- For both questions the whole 95% interval lies above the mark that counts. The plan reports this beside the label, not as part of it.
- Two questions were tested, so each test was made stricter by Holm's adjustment. The labels use the adjusted values.
- The model did not help everybody. It had the larger error for 7 of the 29 scored people.
- For 3 of those 7, always answering zero would have been better than the model.
- All 5 people whose airflow swung little are among those 7.
- 3 of the 32 test people could not be scored at all.
- Neither of the plan's two warning flags is raised.
- The download of the files took two runs, not one. That is the one deviation from the plan. It changes no number.
- The tapes are measured. The airflow they are compared with is the device's own flow value.
- The result is about seated young adults, on this one device, in one laboratory. It claims nothing beyond that.

**Dates.** The date in the heading is the local date, in the time zone UTC+11. The records are stamped in UTC. In UTC, every step took place on 2 December 2026. The deviations page also gives its dates and times in UTC. In local time, the events it describes fell on 3 December.

## What "Supported" means, and what it does not mean

The plan fixed the meaning before the test. For the main question, three things must hold together.

1. **The estimate.** The typical person's error with the model is estimated at least 10% below the error with two fixed gains. The estimate is 35.3% lower.
2. **The test.** A statistical test must find a difference. It gives a p-value, which says how often a result at least this strong would arise if the model made no difference. The plan needs a value below 0.05. Here it is 0.00027.
3. **The count.** The model must help at least two thirds of the scored people. That is 20 of 29, and it helped 22.

**Holm's adjustment.** Two questions were tested, which gives chance two tries. Holm's method makes up for this: the smaller of the two p-values is doubled. Here the second question has the smaller one, so the main question's value stays 0.00027.

**It is not "at least 10% with 95% confidence".** The label does not say that. The plan reports it beside the label, as a fact of its own. Here it holds as well: the 95% interval runs from 20.5% to 44.6% lower error, and all of it lies above 10%.

**It is not a statement about every person.** The typical person is the middle of the group. The next section names the people for whom the model did worse.

**The second question.** Here Supported means that the skill comes from the present breath. The model's typical error is estimated at least 30% below that of the same model fed tape readings 4.0 seconds old. The estimate is 52.5% lower. Its 95% interval runs from 44.3% to 58.7%, all of it above 30%. The model had the smaller error for 27 of the 29 people, and the plan needs 20. The adjusted p-value is 1.9 × 10⁻⁷. That means 1.9 with the decimal point moved seven places to the left. For two people, subjects 7 and 65, the old readings gave the smaller error.

**Version 1's own rule in numbers.** It scores people with at least 15,000 usable rows. That is 28 people: everyone scored under version 2 except subject 3, who has 4,352. A person's improvement is the share by which the model's error lies below the other error. The average improvement over two fixed gains is 0.2374. Its 95% interval runs from 0.1101 to 0.3493, and the mark is 0.10. The p-value is 0.0061, before and after Holm's adjustment. The model helped 21 of the 28, and the rule needs 19. On the second question the average improvement is 0.4491, against a mark of 0.30, and the model did better for 26 of the 28.

Two cautions go with version 1's rule.

- Its interval is somewhat too narrow. It draws people again inside each group. In a group of four, that understates the variance by a quarter. The variance is a squared measure of scatter. It is the variance that is a quarter too small, not the width of the interval. In a group of three, the variance is a third too small, and some groups here hold only three.
- On the fitting people's pattern its test gave a false alarm about 10 times in 100. The intended rate is 5 in 100.

**A note on the fixed sentences.** In the plan's filled sentences, "lower" would read "higher" wherever a value went the other way. Here every value is "lower".

## The figures that stand beside the main result

The plan requires these figures beside the main result, with the same prominence. They carry no label.

**Three counts.** The last column gives an exact 95% interval for the share of such people.

| Count | People | Share | 95% interval of the share | Subjects |
|---|---|---|---|---|
| The model helped: its error was smaller than that of two fixed gains | 22 of 29 | 75.9% | 56.5% to 89.7% | All but the 7 named below |
| The model was at least 11% worse than two fixed gains | 4 of 29 | 13.8% | 3.9% to 31.7% | 7, 50, 65 and 67 |
| The model was worse than always answering zero | 3 of 29 | 10.3% | 2.2% to 27.4% | 7, 50 and 65 |

"At least 11% worse" mirrors "10% lower": the model's error is at least 1.111 times that of two fixed gains.

**The 7 people the model did not help.** Subjects 7, 48, 50, 65, 67, 70 and 75. For subjects 70 and 75 the two errors were nearly equal.

**The errors themselves.** The average and the middle value over the 29 scored people, in L/s.

| Rule or model | Average error | Middle value |
|---|---|---|
| Always answering zero (R0) | 0.498 | 0.539 |
| Two fixed gains (R1) | 0.322 | 0.309 |
| The model (M\*) | 0.219 | 0.192 |
| The model fed tape readings 4 seconds old (C-stale) | 0.441 | 0.438 |
| A rule fitted on the person's own first minute (U1) | 0.341 | 0.349 |

U1 has two gains and an offset, a fixed amount added to an estimate of the raw airflow only. They are fitted on the person's own rows 1 to 6,000, before any mask pressure. It could be fitted for all 29 people. It is not a best case, because it is fitted without mask pressure and used under it. So the model's lower error does not show that it beats a careful calibration on the person.

**The size in L/s.** The typical gap between the error of two fixed gains and the model's error is 0.110 L/s. Its 95% interval runs from 0.058 to 0.156 L/s.

**Small breaths.** The plan said in advance where the model might fail. On the fitting people it helped less, or did harm, where the airflow swung little. A person's error under "always answering zero" shows how much that person's airflow swings. The plan drew the line at 0.30 L/s.

| Error under "always answering zero" | People | People the model helped |
|---|---|---|
| Below 0.30 L/s (subjects 7, 48, 50, 65 and 67) | 5 | 0 |
| At or above 0.30 L/s | 24 | 22 |

The test people show the same pattern as the fitting people. A rank correlation compares two orders of the people: 0 means no link and 1 a perfect one. Between the people's results and their swing it is 0.697 here. On the fitting people it was 0.45. In plain words: for these 5 people with small swings, the simple rule did better than the model. This comparison tests nothing. A real test of the idea would need new people.

## How the test was run

Under version 1 the 80 people of the dataset were split into 48 fitting people and 32 test people. The fitting people were used to build and choose the model. The test people were kept for one test.

1. **The plan was sealed.** Sealed means published in a form in which a later change would show. One recorded state of the project's files (commit c87211e) holds the plan, the model, the code and the label of the results. Version 2 fitted no new network, the kind of model that learns from examples in many small steps. The model is version 1's.
2. **The test people's files were downloaded**, for the first time. There are 64 files for the 32 people, 530,384,910 bytes together. Each matches its published fingerprint, a short code that changes if the file changes. The download took two runs, as described under "One deviation from the plan".
3. **The quality report was written first.** It says which rows of each recording are usable. It was written 366 seconds before the first file of estimates.
4. **The estimates were written and locked.** They fill 1,392 private files, 48 for each of the 29 scored people, 220,671,144 bytes together. Each file has a fingerprint, and the list of fingerprints is called the score lock. No error was worked out at this stage.
5. **A separate check agreed.** It worked out again the count of requests and the fingerprints of all 64 files. It did the same for every entry of the quality report and every fingerprint in the score lock.
6. **The quality report and the score lock were published** (commit 669dec3). That commit joins the seal's three commits (012cfad, 077666e and ed5e193) with other work on the main branch (174f167, eleven files outside this study's folder).
7. **The scoring ran once.** The scoring program first checked that the score lock was public and that every file matched it. Then it wrote the results file, once.
8. **A separate recalculation agreed.** "How the result was checked" describes it.

The results file has not been edited or made again. Nothing outside the plan was tried on the test people: no other measure, mark, group of people or model.

No request went to the data host, the website that holds the dataset, after the download. The code host holds the project's files and no data. It was asked for the newest commit of the main branch by each run of the downloader and by the scoring program. The operator also asked it as a check: before the download, after it, and just before the scoring. A separate check of a first draft of this seal asked it once more, after the scoring.

Before the run, the operator looked for an earlier output of the scoring on the test people. There was none. A reviewer had rehearsed the scoring earlier on invented people, numbered 101 to 132. Those files were written more than seven hours before the first test file was asked for, and they name other score locks. They are not results of this study.

## The recordings and their quality

**Checks before use.** Nobody was excluded. Each person has two files: one holds raw counts and one holds the same readings in units. All 64 files match their published fingerprints. The two files of each person agree, for all 32 people, in every row that the check compares. Each tape winds on a spring-loaded drum, its barrel, and a sensor counts the barrel's turns. For the tapes, the check compares steps: the change from one row to the next within the same turn of the barrel. The chest depth and chest width written in each recording match the dataset's table of subjects.

**Which rows are checked.** The plan scores every 4th row from row 9,000 to row 100,000. That makes 22,751 rows to check for each person. A checked row is usable if it passes four rules.

1. The airflow value just before the row is valid.
2. The stretch before the row holds no break in time and enough valid rows.
3. Neither tape jumped by more than 1 mm from one row to the next shortly before the row. Such a jump is called a tape fault.
4. Each tape moved by at least 1 mm in the stretch before the row.

**Who was scored.** A person is scored with at least 3,000 usable rows. Of the 32 test people, 29 have that many, and a verdict needs at least 26. A person's errors must also be finite and above zero. That could only be seen at the scoring, and it held for all 29.

**Who was not scored.** Subjects 22, 27 and 28 have 830, 88 and 1,881 usable rows. All three fall to rule 4: one tape hardly moved for long stretches. No error was worked out for them. The result says nothing about people whose recordings look like theirs.

**What the rules removed.**

- Rules 1 and 2 remove no checked row for anybody.
- Rule 3 removes checked rows for eight people: subjects 10 (3,595), 66 (1,946), 59 (1,750), 30 (1,750), 25 (904), 55 (875), 70 (875) and 65 (786).
- Seven more people have tape faults that reach no checked row: subjects 21, 22, 48, 49, 61, 67 and 76.
- Rule 4 removes checked rows for 15 people: subjects 3, 9, 18, 22, 27, 28, 38, 48, 50, 56, 59, 60, 67, 70 and 78.
- Over all 32 people, rule 3 removes 12,481 checked rows and rule 4 removes 109,524. Of 728,032 checked rows, 606,027 are usable.

**Two recordings to note.**

- Subject 3 is scored on only 4,352 usable rows. Rule 4 removes 18,399 of that person's 22,751 checked rows. The next fewest is subject 9, with 15,714. Subject 3's error is noisier than the others'.
- Subject 67's recording is shorter: 106,353 filled rows of the 120,000 in the file, at 99.091 rows a second. All others run at 100.021 to 100.025. It has one break in time, one row at the edge of a sensor's range and one tape fault. None of these removes a checked row, and the subject has 19,684 usable rows. Subject 28 also has one break in time that removes no checked row.

**The check against looking ahead.** An estimate for one moment must not use readings from later moments. The plan's test replaces everything later in the recording by noise, and also cuts it off. The inputs and the estimate must stay the same. It passed for all 32 test people, on 6,288 rows. That is 200 rows for each person, and 88 for subject 27, who has only 88 usable rows. The three people who were not scored were tested too. The largest change of an input was 0.0, and the largest change of an estimate was 0.0 L/s.

**The tables for each person.** The file of per-person errors gives the usable rows of all 32 test people under the dataset's subject numbers. It gives the errors of the 29 scored people. For subjects 22, 27 and 28 the errors are left empty, because none was worked out. No group stands beside a number. The quality report also gives each person's chest depth and chest width under the subject number. One thing must be said plainly. In the per-person file and in the quality report, the people stand in the order of the public list of groups. The lists of people in the results file and the partner lists in the score lock follow that order too. So a reader can work out each test person's group from the order.

## One deviation from the plan

A deviation is any step that did not go as the plan says. There is one. It changes no rule, no number and no code.

**What happened.** The download was planned as one run. The first run made 114 requests to the data host and halted at the 54th of the 64 files. The host dropped the connection for one of subject 67's two files, the file in units. No answer came, and no byte of it was kept. The downloader is built to halt in that case. The project lead decided to run the same downloader once more, and that was written down before the second run. One empty folder was removed by hand. The second run made 28 requests and fetched the 11 missing files.

**The count of requests.** Each file is first asked for at the dataset's files address. That address sends the request on to a storage address, where the file is fetched. The two runs made 142 requests together: 73 to the files address and 69 to the storage address. One got no answer. None was asked again because of a busy or failing host. One run without the dropped connection would have made 134 requests. The 8 more have two causes. The second run read the licence, the published list of fingerprints, the table of subjects and the dataset page again (6 requests). And the failed file was asked for again at both addresses (2 requests). The plan's bound for one run is 135, so the total is 7 over it. It is under the plan's outer bound of 203.

**Between the two runs.** For each of the 53 files already received, the fingerprint was worked out and compared with the published list. All matched. No recording was parsed, displayed or looked at before the planned stage. The deviations page says this exactly since commit ed5e193. That commit changed three sentences of the entry before the seal was public, and the entry records the change itself.

**What it means for the result.** Nothing in the result depends on it. The plan alone fixes which files are fetched. All 64 files match their fingerprints. Nothing in a recording had been looked at when the run halted. So nothing seen in the data can have caused the halt or the second run.

**Subject 67.** The dropped request and subject 67's shorter recording are not connected. The length comes from the subject's other file, the one with raw counts. That file arrived normally in the first run and matches its fingerprint.

## The two warning flags

A flag never changes a label. Each is reported whether it is raised or not. Neither is raised.

**Pipeline doubt: not raised.** The pipeline is the chain of code from the downloaded files to the errors. If it works, U1 should beat always answering zero for nearly everybody. The flag is raised if it does so for fewer than 24 of the 29 people. It did so for 28 of 29; the exception is subject 65. The plan also says when U1 counts as "not available" for a person. U1 is fitted on rows 24, 28 and so on up to 6,000. Only rows with a valid target, free of fault zones and of breaks in time, can be used. A fault zone is a tape fault and the 100 rows after it. With fewer than 500 such rows, U1 is "not available". That applied to nobody.

**Schedule leak: not raised.** Every session followed the same timetable of mask pressures. A model might learn that timetable and not the person's breathing. To check, the model is fed another test person's tapes and body-size values. It should then do no better than always answering zero. The plan measures this on a scale on which 0 means equal errors. A value below 0 means that the model's error was the larger. The check could be worked out for 26 people. For the typical person among them, the model did worse than always answering zero. The typical result is −0.251, with a 95% interval from −0.474 to −0.187, all on the side of "worse". The results give this typical value, not each person's. A model that had only learned the timetable would show the opposite.

**Who enters the second flag.** Each person's partner is the next test person in the same group, in the order of the people's keys. A key is a fixed string that version 1's split worked out for each person. The order goes round: after the last person comes the first again. The three people who were not scored still serve as partners: subject 27 for 49, subject 22 for 70 and subject 28 for 38. Those pairs share only 88, 830 and 1,881 usable rows, and the flag needs 3,000. So subjects 49, 70 and 38 fall out, and 26 people remain. Subject 3 shares 3,526 rows with its partner, subject 59. Subject 20, whose partner is subject 3, shares 4,352.

## Extra results without a label

The plan fixed these in advance as well. None carries a label, and none can change a verdict. The Technical edition has every table.

The plan measures a person's result on a scale where 0.1054 stands for 10% lower error and 0.3567 for 30% lower error. On that scale the typical result for the main question is 0.4358.

- **Version 1's measure on all 29 scored people (J1).** The average improvement is 0.2419, with version 1's interval from 0.1192 to 0.3500. The two cautions about version 1's rule hold here too, because this row uses the same interval and test. The model helped 22 of 29. This row carries no verdict. It shows what the lower minimum of usable rows does alone: it adds one person, subject 3.
- **A trimmed average (J2).** With the 5 largest and the 5 smallest results left out, the average result is 0.4612. Its 95% interval runs from 0.2673 to 0.6057.
- **Long recordings only (J3).** On the 28 people with at least 15,000 usable rows, the typical person's error is 34.9% lower. The 95% interval runs from 18.9% to 44.6%, and 21 of the 28 were helped. Subject 3 is listed apart.
- **Without the two best results (J4).** Leaving out subjects 76 and 80, the typical person's error is 32.0% lower. The interval runs from 15.7% to 42.6%. The label would still read Supported.
- **Without the two worst results (J4).** Leaving out subjects 7 and 50, the typical person's error is 38.9% lower. The interval runs from 28.3% to 46.5%. The label would still read Supported.
- **Small breaths (J5).** See "Small breaths" above.

**Everything version 1 promised to report (J6).** The errors below are averages over the scored people, in L/s.

- **Version 1's other models.** A linear model (A1) adds up its inputs, each multiplied by a fitted number. It has 0.310, and a small network (A2) has 0.249. The model fitted without the body-size values has 0.229. Fitted with only the chest tape, and the body-size values, it has 0.238. With only the belly tape, it has 0.283. Two fixed gains with a delay (R1d) equals R1, because the chosen delay is zero.
- **The gap between R1 and U1.** Version 1 wanted the share of this gap that the model closes. It reads "not defined", as the plan expected. U1's average error (0.341) is above R1's (0.322), so there is no such gap.
- **By pressure step.** The mask pressure rose in steps during the session. Pressure is given in cmH2O, a unit of air pressure. The model had the lowest error at every step up to 7.5 cmH2O. At the two highest steps, 8.0 and 8.5 cmH2O, two fixed gains did better. Only 2 people and 1 person have usable rows there.
- **Movement and shutter marks.** These two marks remove no row. 25 of the 29 people have rows inside the movement mark. There the model's error is 0.234, against 0.219 outside. The shutter mark touched no usable row of anybody, so it shows nothing either way.
- **By sex.** Men (15 people): the model 0.248, two fixed gains 0.320. Women (14 people): the model 0.189, two fixed gains 0.324.
- **By group.** The eight groups hold 3 or 4 scored people each, so these figures are rough. In seven groups the model has the lowest error. In one, the men who vape, it has 0.298, above two fixed gains (0.271) and U1 (0.267).
- **The raw airflow.** The main target is the airflow relative to its own running average. Against the raw airflow the model was scored as it is, without a new fit. It has 0.496. Two fixed gains fitted for this form have 0.578, and the linear model has 0.498. So in this form the model is about level with the linear model.
- **Each person's own sensor zero.** The device has two pressure sensors. A sensor's zero point is the amount taken off each of its readings before the airflow is worked out. Here each zero point is worked out from the person's own first minute, instead of being a fixed value from the authors' script. With this form the model has 0.219, against 0.332 for two fixed gains.
- **Forecasts.** Two simple rules were fitted to estimate the airflow 20, 50 and 100 rows later. These are forecasts, not estimates for the same moment. Two fixed gains have 0.362, 0.435 and 0.500. The linear model has 0.339, 0.394 and 0.454. Always answering zero has 0.498. The model itself was not scored on forecasts.
- **Rows removed by the quality rules.** See "What the rules removed" above.

No method was tried after the result had been seen. Any such method would be new and would be called exploratory.

## How the result was checked

**The score lock.** The estimates existed, with public fingerprints, before any error was worked out. The scoring program checked every file against the lock first. So the estimates that were scored are the ones that were fixed beforehand.

**The replay.** A second calculation of the whole scoring was written from the plan's text, with code of its own. It did not use the project's scoring code. It read the same locked files and no recording. It changed neither the results file nor the per-person file.

- It compared 1,131 quantities with the results file.
- Among them are 319 errors: 29 people times 11 rules and models. The plan allows a difference of 1e-9 L/s, a billionth of a litre per second. The largest difference was 1.1e-16 L/s, far below a billionth.
- All 7 labels and both flags are identical.

**Where the plan's wording was open.** In 15 places the plan's text could be read in more than one way. One example is whether "the whole interval lies above the mark" includes the mark itself. The Technical edition lists each place, with the reading the sealed code took. With the same reading the replay agrees everywhere. None of these readings moves a label, a flag or a reported number.

**Two differences in form only.** The replay listed the three unscored people in another order. It also first wrote "20% to 45%" where the results file writes "20% lower to 45% lower". The numbers are the same.

**This text.** Each edition was written as a first draft and then written again by a second writer. The second writer took every number anew from the results file, the per-person file, the quality report, the plan and the records.

## Limits: what this result does not show

**The setting is narrow.**

- One laboratory, one home-built device, one session for each person.
- Young adults, aged 21 to 58 with a middle age of 23. They sat upright with a full-face mask and a breathing machine that holds a set pressure. They also wore a belt of electrodes around the chest, below the chest tape.
- Nothing here is about another device, another posture, sleep, speech, children, older people or patients. Nothing here is about asthma, smoking or vaping, although results are given for these groups. Nothing here is a medical device or a diagnosis, and nothing supports clinical use.

**The target is the device's own airflow.**

- It is the flow at the face mask as the device reports it, with any mask leak included. It is not the flow in the airways and not lung volume.
- In the dataset authors' own test the device read about 9% high against a reference meter. No correction is applied.
- Near zero flow the device is coarse: one step of its pressure reading is 0.11 L/s. The zero points of its two pressure sensors are fixed values from the authors' script.
- If air passes through both tubes of the device at once, its formula is not exact. The main target removes the steady part of such an error, not the part that changes within a breath.

**The comparison has limits.**

- Two fixed gains were fitted to make squared errors small, and they are scored by plain distance. Two gains fitted for plain distance could score slightly better. So the 35% is not a margin over the best two gains.
- U1 is not a best case, as said above.
- The estimate is for the same moment as the tape readings. It is not a forecast.

**The people.**

- The result rests on 29 people. People are the unit, not rows: the rows of one recording follow each other and are not separate cases.
- The model did worse than the simple rule for 7 of them, and for all 5 with small breaths.
- The body-size values come from what people reported and from measurement by hand.
- The mask pressure always rose in the same order. So an effect of pressure cannot be told apart from an effect of time in the session.
- The dataset gives the top pressure as 12 cmH2O in one place and 20 in another.
- The designer who fixed the split of the 80 people had seen some facts first. They are the table of subjects, the file sizes and the authors' alignment seconds. The alignment seconds are a number of seconds for each person, in the authors' processing script, that lines up the two recording systems.
- Version 1 said it kept no reserve of people. The lead read that as allowing one use of the 32 unopened test people. That use is now made.

**The design.**

- The result is about the typical person, not about the average error over people.
- The question was changed after version 1's results on the fitting people had been seen. On those results the new rule gives Supported 0.86 of the time, against 0.27 for version 1's rule.
- The figures used for planning came from the same trial fits that chose the model, so the plan called them optimistic. The test estimate (0.4358 on the plan's scale) lies above the planning figure (0.295). Its 95% interval, 0.2292 to 0.5905, includes that figure.
- The test was not sharp for small effects. It had an 80% chance of reading Supported at a true 24% lower error, and a 50% chance at 16%. Version 1's aim of 20% was not met, and the lead accepted this knowingly.
- The plan also said how steady the two measures were when one person at a time was left out. The typical value ranged from 0.260 to 0.291, and the average from 0.103 to 0.172. Take the people's improvements, and square each one's distance from their average. The two most extreme people carried 64% of the sum. Done the same way for the people's results on the plan's scale, they carried 37%. Those figures describe the 41 fitting people, not the test people.
- The model's fitted values come from version 1 with its two deviations. They were fitted while other work shared the same processors, and on 41 people in the final fits.
- People with few usable rows have noisier errors. Here that is subject 3.

## All 80 people are now used

The 48 fitting people were used to build and choose the model. The 32 test people have now been fetched and scored. No untouched person of this dataset is left.

Any later method tried on these 80 people is exploratory. A firm test of anything this page suggests needs new people. That includes the pattern for small breaths.

## Where the records are

**In this folder.** The plan in three files, as sealed. The split of the people and the published fingerprints of the files. The downloader, the code and its tests. The model's fitted values. The freeze file, which holds the lead's decisions and the label. The deviations page, published with the plan and given deviation 1 when the quality report and the score lock were published. The quality report and the score lock. New with this seal: the results file, the file of per-person errors, the Technical edition and this page. No earlier file is changed.

**The data credit.** Every number here was worked out from the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0. Its authors are Ella Frances Sophia Guy, Jaimey Anne Clifton, Trudy Caljé-van der Klei, Rongqing Chen, Jennifer Knopp, Knut Moeller and James Geoffrey Chase. It is published on PhysioNet under the licence CC BY 4.0, which asks for this credit ([dataset](https://doi.org/10.13026/d767-e709)). [NOTICE.md](NOTICE.md) gives the full credit and the list of our changes. It stays as it was sealed, and its credit stays with these results.

**Kept privately, outside the repository.** The 64 recording files. The log of every request to the data host. The files of estimates and the record of the check against looking ahead. The record of the separate check. The replay's code and record. The lead's decisions. Rows shared with partners, the 366 seconds and the problems that remove no checked row come from stage records kept by the project, not published.

**Not published.** No recording, no waveform and no estimate for single rows is in this folder. The dataset's table of subjects is not copied here. The per-person file carries subject numbers and no group beside them. Results by group are given for groups only.
