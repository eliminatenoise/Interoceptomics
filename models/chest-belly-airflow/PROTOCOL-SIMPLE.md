# Chest and belly tape measures and device airflow: protocol

Simple edition, protocol version 1, 1 December 2026. [Technical edition](PROTOCOL.md) · [Machine-readable protocol](PROTOCOL.json) · [Allocation script](allocate.py) · [Allocation output](ALLOCATION.json) · [Downloader](fetch.py) · [Timing probe](timing_probe.py) · [Data credit](NOTICE.md)

The Technical edition and `PROTOCOL.json` govern wherever this text differs from them. `PROTOCOL.json` is the machine-readable form of the protocol: the same plan written as structured data, so that a program can read and check it.

**S1 fill-in.** This page is the protocol published again for seal C1. On 1 December 2026 stage D1 downloaded the count files and unit files of the 48 fitting people. Stage S1 then used those files, and no others, to set the numbers the plan had left open, each by the rule written on this page. Every number added at this point is marked "S1 fill-in", so a reader can tell it apart from the text sealed at C0. No rule has changed. The test people's files have still not been downloaded. The values for each fitting person are listed in `PROTOCOL.json`.

**S1 completion (2 December 2026).** A separate reviewer checked stage S1, admitted it, and left eight points for the project lead to decide. The lead's decisions are written into this page where they apply, in passages marked "S1 completion (2 December 2026)": the record of stage D1, under "What has already been looked at, and by whom" (and in `NOTICE.md`); which rows are fitted and scored for the later target windows, under "What the model receives and what it has to tell"; how the rows and the noise of the causality test are drawn, how much room the sensitivity gate leaves, and which standard deviation two of the checks use, under "Checks before the models are frozen"; and how the guard of item 1 is read, what item 10 can show, and both timing runs of item 12, under "Numbers that can only be set from recordings". These are decisions of the lead, not numbers measured at S1, so they carry a mark of their own. They settle points that the text had left open and add records. No rule sealed at C0 has changed, and no number set at S1 has changed. The terms used in this note are explained further down this page.

## What this page is

A protocol is a plan that is written down and published before a test is run, so that nobody can adjust the test after seeing how it turns out. This page explains the protocol of one study for readers who have not worked with breathing signals or with fitted models. It covers the same plan as the Technical edition, with the same numbers, rules and limits, and with more explanation. The sections follow the order of the Technical edition: what the study asks and what the plan fixes, the words used, the limits on what a result can show, what has been looked at so far, the data, the device papers, the split of people, how a file is read, what a model receives, which rows count, the models and how they are fitted and chosen, the checks before the models are frozen, the statistics, the results without a verdict, the numbers left for later, and then the stages, the stopping rules, the downloads, the software, what will be published, the limits and the changes from the reviewed design. A list of the fingerprints named on the page closes it. Section numbers in brackets, such as "(Technical section 10)", point to the place in the Technical edition that holds the same rule in its exact form.

The page reports no result. When it was written, on 1 December 2026, nobody working on this study had downloaded or opened a single recording. The plan has to be public before the first recording is downloaded.

## The study in brief

This section sums up the plan in eight points, says when it becomes binding, and shows where each point of the judge's outline is found (Technical section 1).

1. **What is measured.** A tape measure around the chest and a tape measure around the belly each give a circumference in millimetres. The device was built to write 100 rows a second, and the true rate is measured at stage S1, the first stage of work on the recordings (see "Stages and seals"). The study measures how well those two readings tell the airflow in a breathing device at the face mask at the same moment.
2. **For whom.** For a seated adult whom the model has never seen. The model gets no calibration on that person: it never sees any airflow recorded from them.
3. **The data.** 80 adults from a public dataset. Each sat with a full-face mask for one recording of about 20 minutes (nominally 1,200 s) while a CPAP machine raised the air pressure in the mask in steps. CPAP stands for continuous positive airway pressure; a CPAP machine is a blower that holds a set air pressure in a mask. A flow meter between the mask and the machine gave the airflow. Two spring-loaded tape measures gave the chest and belly circumference.
4. **Who is used for what.** 48 people are fitting people: their recordings are used to set numbers and to fit the models. 32 people are test people: their recordings are opened once, after the models are frozen, and are used only for scoring. Frozen means that the models and their settings are fixed and a record of their exact contents is published, so that they can no longer change. No third set of people is kept in reserve.
5. **What is compared.** A very simple rule with two fixed numbers (two "gains") against models fitted on other people: a linear model, a small neural network and a network that reads a longer stretch of the tape readings. Each of them is explained under "Every rule and model in the comparison".
6. **What gets a verdict.** Two comparisons, each with a threshold fixed here. Error, in both, is how far the estimates lie, on average, from the target: the airflow of the last fifth of a second minus the average airflow of the last minute, called its running mean. The target is defined under "What the model receives and what it has to tell", and error under "How error is measured and how the verdicts are reached".
   - **V1 (primary).** The chosen model, called M*, against the two-gain rule, called R1. The threshold is 10% lower error.
   - **V2.** M* against the same model fitted again with every tape reading 4.0 s older, called C-stale. The threshold is 30% lower error. V2 asks whether the skill comes from the breath that is happening now or only from the rhythm of breathing, which a model could follow with old readings. A skill that comes from the breath happening now is called coupling in the present breath: the tapes and the airflow move together within the same breath.
7. **What is fixed on this page.** The question, the split of people, how a recording file is read, what goes into a model and what it has to tell, the quality rules, every rule and model in the comparison, how much fitting is allowed, the random seeds (fixed starting numbers for the random draws, so that every run can be repeated exactly), the statistics, the labels a result can carry, the rules for stopping, and the stages.
8. **What is left open, and how.** Twelve sets of numbers can only be set from recordings, for example how noisy the pressure sensors are. They are listed in "Numbers that can only be set from recordings". Each comes with the rule that sets it, and each is set on the 48 fitting people only. Stage S1 may fill in those numbers and nothing else. The protocol is then published again with the numbers filled in; the text of the rules does not change.

The plan becomes binding when two things have happened. First, a separate reviewer, a person who did not write the plan, has admitted it and has recomputed the split into fitting people and test people with code of their own. To admit the plan means to check it and accept it as ready to be sealed. Second, the plan is on the public main branch of the project's repository. The repository is the public store of the project's files; it keeps every earlier version of every file with its date. A commit is one recorded set of changes in that store, and the main branch is the line of commits that the public sees as the current state. From then until seal C1, the point at which the plan is published again with the numbers measured on the fitting people, a change to a rule needs a new protocol version and a new admission, and the test people's files stay unopened until that is done. After C1 a change is a numbered deviation: it is listed with a number, its reason and its time.

The plan follows the outline written by the judge who chose this study from two proposed designs (the outline's points P1 to P14). It applies the judge's sixteen corrections and six additions, called grafts, and the decisions of the project lead. The section "Changes from the reviewed design, completed rules and decisions" says where each one is applied. The outline's points are found in these sections:

| Outline point | Technical section | Section on this page |
|---|---|---|
| P1 question and names | 1, 3 | "The study in brief"; "What a result can and cannot show" |
| P2 data and rights | 5 | "The data and who provided it" |
| P3 allocation | 7 | "Which people are used for what" |
| P4 reading a recording | 8 | "How a recording file becomes readings" |
| P5 task | 9 | "What the model receives and what it has to tell" |
| P6 quality rules | 10 | "Which rows count" |
| P7 arms | 11, 12 | "Every rule and model in the comparison"; "How the models are fitted" |
| P8 model choice | 13 | "How settings and the final model are chosen" |
| P9 gates before the freeze | 14 | "Checks before the models are frozen" |
| P10 metrics and success rule | 15, 16 | "How error is measured and how the verdicts are reached"; "Results reported without a verdict" |
| P11 stages and seals | 18 | "Stages and seals" |
| P12 downloads | 20 | "Downloading" |
| P13 limits | 3, 23 | "What a result can and cannot show"; "Limits" |
| P14 published | 22 | "What will be published" |

## Words used on this page

The terms below are used throughout this page. The list holds every term of the Technical edition's list and some more (Technical section 2).

- **Recording:** the two files of one person from one session. The count file, `PQ_rawData/Subject{n}_raw.csv`, holds raw whole numbers from the sensors. The unit file, `PQ_rawData/Subject{n}.csv`, holds the same readings converted to physical units by the dataset's authors. In both names, n is the person's subject number.
- **SHA-256, or fingerprint:** a string of 64 characters computed from a file's exact bytes. If one byte of the file changes, the fingerprint changes. A file is "pinned" when its fingerprint is written down in advance, so that anybody can check later that they hold the same bytes.
- **Manifest:** the dataset's own list of fingerprints, `SHA256SUMS.txt`, with one entry for each of its files.
- **Subject table:** the dataset's table `subject-info.csv`, with one line for each person: sex, body measurements, health group and self-reported health history.
- **Row:** one line of a recording. Rows are numbered from 1. The device was meant to write 100 rows a second. The true rate is measured at stage S1. Every time span in this plan is defined as a number of rows. Where a number of seconds stands beside it, that is the nominal duration at 100 rows a second.
- **Count:** the whole number that a sensor's converter, or a tape's rotation sensor, wrote into the count file. Pressures, airflow and tape lengths are computed from counts.
- **Issue row:** a row at which the model gives an estimate. The issue rows are rows 9,000, 9,004, 9,008 and so on, up to an end row called E. That is one estimate every 4 rows, which is 25 a second if the device wrote 100 rows a second as it was built to.
- **Tape length:** the chest tape's length at row r is written C(r) and the belly tape's is B(r), both in millimetres (mm).
- **Gauge pressure:** P(r), the air pressure at the face-mask side of the device compared with room air, in centimetres of water (cmH2O), the usual unit for breathing pressures.
- **Device airflow, or flow:** F(r), the airflow that the device's flow meter gives, in litres per second (L/s). Breathing in is positive.
- **Limb:** one of the device's two branches. The inspiratory limb leads from the CPAP machine to the person. The expiratory limb leads from the person to room air.
- **Fitting people and test people:** the 48 people whose recordings may be used to set numbers and fit models, and the 32 people whose recordings are opened once, after the freeze, for scoring.
- **Fold:** one of six sets of eight fitting people. A model is fitted on five folds and checked on the sixth, so that settings can be chosen without looking at a test person (see "How settings and the final model are chosen").
- **Key:** a string of 64 characters computed for each person from fixed text. It decides the person's place in the split (see "Which people are used for what").
- **Cell:** one of eight sets of ten people. The dataset sorts its people by sex (women or men) and by health group (normal, asthmatic, smoker or vaper), which gives eight combinations. On this page, "group" on its own always means one of these four health groups. Cells are used to keep the split and the statistics balanced. A cell is never given to a model.
- **Arm:** one rule or one model that produces estimates. The study compares several arms.
- **Twin:** the chosen model fitted again with one thing changed, to see what that one thing contributes.
- **Common rows:** the issue rows of a person that pass every quality rule for every arm. All fitting and all scoring use common rows only.
- **Seal:** a commit on the public main branch that fixes something before the next stage begins. The seals are named C0 to C4.
- **Freeze:** seal C2. At the freeze the fitted numbers of every model, the code and the other parts listed under "Stages and seals" are fixed and their fingerprints are published, together with which candidate became M\* and every chosen setting. The test people's files are downloaded only after it.
- **Pipeline:** the chain of code that reads the files, computes the inputs and the target, fits the models and scores them.
- **Return to the lead:** work stops, the facts are reported, nothing changes without a decision, and the test people stay unopened.
- **Exploratory:** the label of a result that is reported but cannot count as a test, because its method was chosen or changed after results had been seen.
- **Mean, median, standard deviation, variance, percentile:** the mean is the ordinary average. The median is the middle value when the values are put in order. The standard deviation measures how far values spread around their mean, and the variance is the standard deviation multiplied by itself. The 99th percentile is the value that 99% of the values lie at or below.
- **Status:** the number at the start of a server's answer to a download request. 200 means the file follows, 302 means a redirect to another address, 429 means too many requests, and 500 to 599 mean that the server has failed.

## What a result can and cannot show

These limits on wording hold for every text of this study (Technical section 3).

- A tape reads circumference, in millimetres. It does not read airflow, and it does not read lung volume.
- The quantity to be told is airflow in the device at the face mask, in litres per second. Air that leaks at the mask is part of it. It is not the flow inside the person's airways.
- An estimate here is for the same moment as the readings it is made from. This is called horizon zero. It is not a forecast. The word "forecast" is used only for a few extra rows of the results in which the target lies slightly later (see "Results reported without a verdict").
- One arm, U1, is calibrated on the person. It is called "the rule calibrated on the person". It is not an upper bound on what is possible, because it is calibrated while there is no mask pressure and then applied under mask pressure.
- Nothing here is a medical device or a diagnosis. The study makes no statement about flow inside the airways, lung volume, asthma, smoking or vaping, use in care, other body positions, speech, sleep, children, patients, elastic bands or other devices.
- Results carry one of the labels defined in "How error is measured and how the verdicts are reached". They are never called "validated" and never said to "prove" anything.

## What has already been looked at, and by whom

Nobody who has worked on this study has downloaded or opened a count file, a unit file, a processed file, an impedance file or a figure of the dataset. Processed files are files that the authors made from the recordings by further steps. Impedance files come from a separate system that recorded the chest through a belt of electrodes. The statement covers seven roles. The survey reader compared open datasets before any design was written. The designer proposed this study. The judge chose it from two proposed designs and corrected it. The protocol writer wrote this plan. The writer of the Simple edition wrote this page from it. The separate reviewer checks the plan and did not write it. The separate reader reads both editions and wrote neither. Their saved request logs and source lists name no address of such a file (Technical section 4). S1 completion (2 December 2026): this paragraph and the table below describe the state before stage D1. What stage D1 downloaded, and every request it made, is recorded at the end of this section.

Some facts about the dataset were read before the split of people was computed. They matter because somebody who knows facts about single people could, in principle, shape a split. The table lists who read what. A storage listing, or a folder page, gives the names and sizes of files and not their contents. The README is a text file that describes the dataset. The authors' three scripts are the programs they used to collect, convert and process the data.

| Who | What they read before the split was computed |
|---|---|
| The survey reader | On 28 November 2026, for the survey of open datasets that came before the two designs: the dataset page, the licence page, and the folder pages of the count and unit files and of the processed files, which show file names and sizes. |
| The designer | The dataset page, the README, the licence, the manifest, the subject table (all rows), the public storage listings of the count and unit files and of the processed files (names and sizes), and the authors' three scripts. The processing script holds, for each person, a number of seconds that lines up the two recording systems. |
| The judge | The dataset page, the licence, the manifest and the storage listing of the count and unit files (names and sizes); and, from the designer's saved copies, the subject table, the README and the three scripts. |
| The protocol writer | The manifest, the storage listing (names and sizes), the dataset page, the README, the licence and the three scripts, all from saved copies whose fingerprints equal the pins. Of the subject table: its layout, its column names and the number of people in each cell. The allocation script read the subject number and the cell column. Both device papers in full. |

So three kinds of facts about single people were known before the split existed: the subject table, the file sizes, and the authors' alignment seconds. The designer wrote the rule for the split after seeing them. The rule does read each person's cell from the subject table. The key that sets the order inside each cell cannot use any of the three kinds of facts: it depends only on a fixed text, the person's subject number and the manifest's fingerprint of that person's count file.

The split was computed once, by `allocate.py`, on 1 December 2026 at 08:38:34 UTC (Coordinated Universal Time, the reference time for clocks worldwide, without time zones or summer time). Its result is in `ALLOCATION.json`.

Three more reads of the allowed files were made on 1 December 2026, after the split existed. The admission review, in which the separate reviewer checks the plan, took two rounds. In the first round the separate reviewer made seven requests of their own for the dataset page, the licence, the manifest and the subject table, recomputed the split with code of their own, and ran the first stage of the downloader once. That stage, called `pins`, fetches only the licence, the manifest, the subject table and the dataset page. The run halted at its first request, because PhysioNet, the public library of medical recordings that publishes the dataset, answered with a redirect and the downloader, as it was then, followed none (see "Downloading"). After that round the protocol writer ran the `pins` stage once with the corrected rule: six requests, for the same four items. In the second round the separate reviewer ran the `pins` stage once more: again six requests, for the same four items. That reviewer also asked the public repository once for the names of its branches, the lines of commits that it holds. Two more requests went to the same repository. The writer of this Simple edition fetched from it once, which means asking it for any commits not yet held on the working computer, to see the newest commit of its main branch; that request was entered in the private request log only after it was made. The separate reader of the two editions asked it once what such a fetch would bring, without changing anything (a dry run); that request was not logged before it was made. These three requests went to the store of the project's files and not to the dataset. Apart from these, the project lead fetched from the same repository three times on 1 December 2026, at 08:11:34, 09:51:49 and 10:10:16 UTC, the first of them before the split was computed; the lead did this for other work, in a copy of the repository that this study shares with other work, to check the current state of its main branch, and the fetches asked for the repository's code only, not for the dataset and not for any recording. None of these requests named a recording.

The designer also read the page, licence, manifest and storage listing of the second breathing dataset (10.13026/25q9-y416). The judge read the page of that dataset and, through a mistyped address, the page of the share-alike record (10.13026/xfae-vv63), a related record whose share-alike licence requires that anything made from its data, if it is shared, be shared under the same licence. No recording of either was downloaded. From this protocol on, neither record is requested at all.

One request by the protocol writer was not written into the log before it was made, as the rules require. It was made on 1 December 2026 and asked only for the headers of `LICENSE.txt`: the short lines of information that a server sends ahead of a file, such as its size and type. No file content was received. It was entered in the private request log afterwards and is marked there as logged after the fact.

**S1 completion (2 December 2026): stage D1.** Stage D1 ran on 1 December 2026, while seal C0 (commit 7057236) was on the public main branch. Its first request went out at 12:22:54 UTC, and its last answer came back at 12:37:48 UTC. The downloader made 199 requests, and each was written into the private request log before it was made and again after it. One asked the public repository for the newest commit of its main branch. Six were for the pins: the licence, the manifest, the subject table and the dataset page, with the licence and the subject table sent by redirect. 192 were for recordings: 96 first requests, each answered by a redirect, and the 96 requests that followed those redirects. The downloader received the 96 count files and unit files of the 48 fitting people, 789,114,719 bytes in all, and each file equalled its fingerprint in `ALLOCATION.json`. All 98 redirects led to the allowed storage address (see "Downloading"), and no request had to be repeated. Before the run, the one who ran stage D1 fetched once from the public repository, at 12:22:25 UTC, and logged that request before and after it. The fetch asked for the repository's code only, and the newest commit of the main branch stayed 7057236. No request named a file of a test person, and the private request log holds no request after D1. S1 completion (2 December 2026): the project lead fetched from the same repository twice more on 1 December 2026, at 12:20:48 and 13:51:22 UTC, in the copy of the repository that this study shares with other work, and neither fetch is in the private request log. The first was made while the lead was pushing seal C0, just before the seal itself was made. The second came after D1, from a check of the public sites that was run for other work and only looked at them. Both fetches asked for the repository's code only, not for the dataset and not for any recording. Departure 7, under "Changes from the reviewed design, completed rules and decisions", counts this study's own requests that were not logged before they were made. Like the lead's three earlier fetches, these two were not made as requests of this study, so that count stays at three.

## The data and who provided it

The data are the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, published on PhysioNet on 10 November 2023 (Technical section 5). PhysioNet is a public library of medical recordings. The title uses two medical terms. PEEP, positive end-expiratory pressure, is a pressure above that of the room that is kept up at the end of each breath out; in this dataset it is the pressure the CPAP machine held in the mask, raised in steps. Expiratory occlusion means briefly blocking the path for breathing out, which the device did with a shutter (see "What the two device papers say").

| Item | Value |
|---|---|
| DOI (the dataset's permanent identifier) | 10.13026/d767-e709 |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0): anyone may use and share the data if they credit the authors |
| People | 80 adults, 40 women and 40 men, aged 21 to 58 (the median age is 23), ten in each cell |
| Ethics approval | University of Canterbury Human Research Ethics Committee, reference HREC 2023/04/LR-PS |
| Address of the files | `https://physionet.org/files/respiratory-dataset/1.0.0/` |

**Pinned files.** Seven files of the dataset are pinned by their fingerprints. Three of them are read again and compared with their pins before each of the two stages that download recordings, called D1 and D2 (see "Downloading"), and the dataset page is checked again at the same times. These are the three:

| File | What it is | SHA-256 | Bytes |
|---|---|---|---|
| `SHA256SUMS.txt` | The dataset's own list of fingerprints, 329 entries, one for each of its files. It is called the manifest on this page. | `6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319` | 31,949 |
| `subject-info.csv` | The subject table: one line of facts for each person | `21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8` | 80,700 |
| `LICENSE.txt` | The licence text | `9a78e7f22742dde9f66ae235ec793ba2212019dc4d0ced75c4da09ced0b35fb2` | 14,842 |

The other four are the dataset's README and the authors' three scripts for collecting, converting and processing the data. Their fingerprints are in the table "Fingerprints" at the end of this page and in Technical section 5. They were read to learn how the files are laid out; they are not downloaded again.

The dataset's web page shows counters that change, so it cannot be pinned by a fingerprint. It is checked instead by five pieces of text that must be present: the dataset title, "Version: 1.0.0", "10.13026/d767-e709", "Creative Commons Attribution 4.0 International Public License" and "Anyone can access the files, as long as they conform to the terms of the specified license." One of these needs a note. On the page as it was fetched on 1 December 2026, "Version: 1.0.0" stands inside a comment in the page's source text, which a browser does not display. The heading that a reader sees says "Version 1.0.0", without the colon. If PhysioNet changes the layout of its pages, the check can fail on this text alone. The stage then halts before any recording is requested. By that point it has fetched only the licence, the manifest, the subject table and the dataset page, so such a failure fetches no recording.

**What is used.** For each person, two files: the count file `PQ_rawData/Subject{n}_raw.csv`, which supplies both the tape readings and the airflow, and the unit file `PQ_rawData/Subject{n}.csv`, which is used only to check that our conversion of counts agrees with the authors'. That is 160 files for 80 people. The fingerprint of each is in `ALLOCATION.json`. From the subject table the study uses each person's subject number, cell, and five size values (height, weight, sex, chest depth and chest width).

**What is not used and never downloaded.** The dataset also holds recordings of the chest's electrical impedance (`EIT_rawData/`), files the authors processed further (`Processed_Dataset/`) and figures. None of these is used. Two other records are never downloaded at all: a second breathing dataset by some of the same authors (DOI 10.13026/25q9-y416), which is kept unopened so that it can serve as an outside check later, and a related record with a share-alike licence (DOI 10.13026/xfae-vv63).

**Health details.** The subject table holds health details that people reported about themselves: asthma, medication, and smoking and vaping history. The table is not copied into this repository. It stays at PhysioNet, pinned by its fingerprint. `ALLOCATION.json` gives each person's role, fold, key and file fingerprints, and gives the cells only as counts of people. Results by health group are reported only for whole groups. Tables with one line per person carry the subject number and the scores, and do not repeat a person's health group beside them. Code that needs a person's cell reads it from the pinned subject table while it runs.

**Credit.** The citation of the dataset and the citation of PhysioNet that the dataset page asks for are in [NOTICE.md](NOTICE.md), together with the list of our changes to the data.

## What the two device papers say

The authors described their device in two papers. Both are free to read, and both were read in full on 28 November 2026 from the full text held by Europe PMC, a public archive of research papers. The four requests are in the private request log (Technical section 6).

- **The 2023 paper** describes the device used for this dataset: Guy, Clifton, Knopp, Holder-Pearson and Chase, "Respiratory pressure and split flow data collection device with rapid occlusion attachment", HardwareX 16, e00489 (doi 10.1016/j.ohx.2023.e00489).
- **The 2022 paper** describes the earlier device with one tube, and the two tapes: Guy, Chase and Holder-Pearson, "Respiratory bi-directional pressure and flow data collection device with thoracic and abdominal circumferential monitoring", HardwareX 12, e00354 (doi 10.1016/j.ohx.2022.e00354).

The papers were read for six points. For each, this is what they say and which rule of the plan follows from it.

**Where the flow meter sits.** The 2023 device has two limbs joined into a Y by one-way valves. Each limb holds its own venturi, a tube that narrows from 15 mm to 10 mm. Air speeds up in the narrow part and its pressure drops, and a sensor measures that pressure drop; the faster the air, the larger the drop. The inlet of the inspiratory limb is connected to the CPAP machine's tubing, or left open when no CPAP is used. The outlet of the expiratory limb opens to room air through the housing of a shutter. The third port goes to a filter and the face mask. The paper does not say whether air passes through both limbs at once while the machine holds pressure in the mask. The layout permits it. The rule: the quantity to be told keeps the name "device airflow at the face mask, leak included". How much steady flow there is under mask pressure is measured on fitting people at stage S1 and is named among the limits. Version 1 forms no separate flow value for each limb. The target is the authors' formula, given under "How a recording file becomes readings", and nothing else.

**How good the flow value is.** In the 2023 paper the authors compared the device with a reference flow meter. The inspiratory venturi read flow 8.95% too high on average (between 5.95% and 10.20%), and the device read gauge pressure 1.69% too low. The 2022 paper reports that the earlier device read flow with a steady offset of 8.6% on average and says the correction for it "is not included in the attached code". The rule: no correction is applied. The target is the device's flow value as the authors' formula gives it, and the limits say so.

**Sensor zero and noise.** The 2023 paper names the pressure sensor part (SSCDRRN001PD2A5) and a 5 V supply, and says that the sensor's operating range limits gauge pressure measurements to plus or minus 70 cmH2O. Neither paper gives the reading of a sensor at zero flow, and neither gives a noise figure. Neither says in words that a sensor reads its zero when its limb carries no flow. The dataset's processing script subtracts two fixed offsets (-0.150 and -0.064 cmH2O) and does not say how they were found. The rule: the judge's correction 5 allows a different zero for each person only if the papers confirm that a sensor reads its zero when its limb carries no flow. They do not. The papers name one-way valves between the limbs but give no idle reading, and a valve in the parts list is not taken as that confirmation. The authors' two fixed offsets therefore stand for every person, and the alternative is not used in version 1, whatever stage S1 finds. Results with each person's own zero are reported as an extra row without a verdict. Noise is measured on fitting people at S1.

**The sampling loop.** Neither paper prints the program that runs inside the device. The 2022 paper says the collection code records "at a frequency of 100 Hz", that is, 100 times a second. The dataset's collection script reads one line from the device on each pass and stamps it with the clock of the computer it runs on. So only the intended rate is documented. The rule: rows are the time base, and each person's true rate is measured at S1. The device's program lies in the authors' record of design files (10.17632/7mshy2kcf3.3), which is not on this study's list of allowed sources. It was not downloaded and is not read in version 1.

**When the shutter closes.** The 2023 device has a camera shutter in a housing on the expiratory limb. It is open when it has no power and closed when powered, and it closes for less than 100 ms. A closure blocks breathing out for a moment. Neither the paper nor the dataset page says when or how often it closed during a recording. The rule: closures are found at S1 by a rule fixed on fitting people. Rows near a closure are flagged, which means marked so that they can be reported separately; they are never removed, and errors are reported both inside and outside the flag.

**The tapes.** The 2022 paper describes each tape as a fibreglass dressmaker's tape on a spring-loaded barrel, with a rotary encoder, a sensor that counts how far the barrel has turned. A fully wound tape reads 108 mm. The authors checked the tapes in steps of 100 mm between 200 and 1,500 mm and found a mean error of 0.5 mm for the chest tape and 0.4 mm for the belly tape. The dataset page says the belt of electrodes for the impedance recording sat around the chest below the chest tape. The 2023 paper says the authors treat a jump of more than 1 mm in 0.01 s as the tape slipping. The rule: the tape-fault rule of this plan uses the same threshold, 1 mm from one row to the next.

## Which people are used for what

The 80 people are split into 32 test people and 48 fitting people. The split had to be made in a way that nobody could steer, and that anybody can repeat. This is the rule, as the judge fixed it (Technical section 7).

**The key of a person.** For each person a line of text is put together from three parts, joined by the character `|`:

1. a fixed text, called the salt: `interoceptomics|chest-belly-airflow|v1|10.13026/d767-e709|6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319` (the study's name, the version, the dataset's DOI and the fingerprint of the manifest);
2. the person's subject number, written as an ordinary number without leading zeros;
3. the fingerprint that the pinned manifest lists for that person's count file, `PQ_rawData/Subject{n}_raw.csv`.

The SHA-256 fingerprint of that line, written in lowercase, is the person's key. A key looks like a random string of 64 characters. It cannot be predicted without computing it. Because it is computed from the fingerprint of the person's count file, it does depend on that file's bytes, but in a way that nobody can foresee, so it bears no predictable relation to the person's body, health or recording quality.

**The order.** A person's cell is the text in the "Trial Classification" column of the pinned subject table. Person 1 is a fitting person by declaration, because the dataset page shows a plot of that person's recording, and a person whose data has been shown cannot be a fair test person. In each of the eight cells the other people are put in the order of their keys, smallest first. The first four are test people. The rest are fitting people, and they get the fold numbers 1 to 6 in that order. In person 1's cell, person 1 has fold 1 and the other five fitting people have folds 2 to 6.

A fold is one of six sets of eight fitting people. The folds are used later to choose settings without touching a test person (see "How settings and the final model are chosen").

**The script.** `allocate.py` reads only the pinned manifest and the pinned subject table. It tests itself on invented tables, and it refuses to overwrite its own output. It was run once. The comment at its top calls the rule "protocol section 3"; the rule is section 7 of the Technical edition. The script is kept byte for byte as it was run, because its fingerprint is given below.

| Result | Value |
|---|---|
| Test people (32) | 3, 4, 5, 7, 9, 10, 18, 20, 21, 22, 25, 27, 28, 30, 35, 38, 48, 49, 50, 55, 56, 59, 60, 61, 65, 66, 67, 70, 75, 76, 78, 80 |
| Fitting people (48) | 1, 2, 6, 8, 11, 12, 13, 14, 15, 16, 17, 19, 23, 24, 26, 29, 31, 32, 33, 34, 36, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 51, 52, 53, 54, 57, 58, 62, 63, 64, 68, 69, 71, 72, 73, 74, 77, 79 |
| Fold 1 | 1, 12, 13, 31, 51, 57, 63, 64 |
| Fold 2 | 14, 15, 33, 40, 42, 47, 68, 74 |
| Fold 3 | 17, 24, 37, 41, 45, 53, 69, 73 |
| Fold 4 | 11, 23, 29, 32, 36, 62, 71, 72 |
| Fold 5 | 6, 19, 43, 46, 54, 58, 77, 79 |
| Fold 6 | 2, 8, 16, 26, 34, 39, 44, 52 |
| Each cell | 10 people: 4 test people and 6 fitting people. Each fold holds one person from each cell. |
| `ALLOCATION.json` SHA-256 | `046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65` |
| `allocate.py` SHA-256 | `1b7414895abe216f194bfd95aae51bbeac2d17f6d212fee299b1c8da73a4fb87` |

**How to check it.** Anybody can repeat the computation. The command `python3 -I fetch.py --stage pins` obtains the subject table, and `python3 -I allocate.py --check --subject-table PATH` computes the order again and compares it with `ALLOCATION.json` byte for byte. A separate reviewer also recomputes it with code of their own before seal C0 is pushed.

**Everybody counts the same.** People weigh equally everywhere in this study. Person 69 is used like everybody else. Persons 43 and 44 get no special rule. The rule that a person needs at least 15,000 common rows (see "Which rows count") applies to everyone.

## How a recording file becomes readings

Nobody has seen a recording. The rules for reading one are therefore written from the authors' scripts, and they say exactly what happens when a file is not as expected (Technical section 8).

1. **Columns.** Both files of a person have eight columns, and they are read by their position: the time stamp in seconds, the gauge pressure, the pressure drop in the inspiratory limb, the pressure drop in the expiratory limb, the chest tape, the belly tape, the chest depth and the chest width. The last two hold a value in the first row only and are not used after it. If the first line of a file cannot be read as numbers, it is taken as a line of column titles and skipped. If any later line has something other than a number in one of its first six fields, the file counts as unreadable. The person is then excluded and listed.

2. **Cut** (the judge's correction 1). The authors' collection script sets aside room for 120,000 rows and gives every row that was never filled a negative time stamp. A recording is cut just before the first row with a negative time stamp, and this is done before any other rule. The last row that is kept is called T.

3. **Time base** (correction 2). Time is counted in rows. A person's rate is the number of rows minus one, divided by the last time stamp minus the first. As an example with invented numbers, a recording of 100,001 rows whose time stamps run over 1,000 s has a rate of 100 rows a second. "Numbers that can only be set from recordings", item 1, says how the measured rates are used.

4. **Pressures.** A pressure in cmH2O is (count - 8,192) x 0.010727990391484985. This is the authors' constant. It comes from three facts: the converter, the part that turns a sensor's voltage into a whole number, has 14 bits, so its counts run from 0 to 16,383; the sensor's range of -1 to +1 psi (pounds per square inch) is spread over the stretch from 10% to 90% of the counts; and one psi is 70.306957829636 cmH2O. A count of 8,192 is the middle and stands for zero pressure.

5. **Pressure drops in the two limbs.** a(r) is the inspiratory limb's pressure plus 0.150 cmH2O, and b(r) is the expiratory limb's pressure plus 0.064 cmH2O. These are the authors' two fixed offsets: their script subtracts -0.150 and -0.064 cmH2O. In counts, the offsets mean that the sensors are taken to read 8,178.02 and 8,186.03 when no air moves.

6. **Flow.** Let D(r) = b(r) - a(r). If D is below zero, the flow is F(r) = +K x the square root of -D. Otherwise F(r) = -K x the square root of D. K is 1.0761052198330656 L/s for each square root of a cmH2O. It follows from the authors' values: a discharge coefficient of 0.97 (a correction for the way a real tube differs from an ideal one), an air density of 1.225 kg/m3, a tube that narrows from 15 mm to 10 mm, and 98.0665 pascals in one cmH2O. Breathing in is positive. The square root has a consequence for small flows: near zero flow, a change of one count of pressure moves the flow value by 0.11 L/s. Small flows are therefore coarse.

7. **Tape length.** Let t be the count divided by 4,096; this is the number of turns the barrel has made. The length is L = 108 + 2 x pi x (22 x t - 0.075 x t x t) mm. This is called the spiral formula. The barrel starts with a radius of 22 mm, and the radius shrinks by 0.15 mm with each full turn as the tape unwinds. The authors' own formula holds the radius fixed within a turn (r = 22 - 0.15 x the number of full turns, in mm, and L = 108 + 2 x pi x r x t). That formula jumps at each full turn. The spiral formula follows the same law for the radius without the jump. One count is about 0.034 mm of tape.

8. **The scored span** (correction 3). Issue rows run from row 9,000 to one end row E, which is the same for everybody. E is fixed at seal C1 from the fitting people's gauge pressure, by the rule in "Numbers that can only be set from recordings", item 4. E is never above 100,000. S1 fill-in: E is 100,000, so issue rows run from row 9,000 to row 100,000. Neither E nor any other reading rule uses a tape reading or a model's output.

**The session as the dataset page describes it.** 60 s without CPAP, 30 s to connect the machine, then pressure steps of 0.5 cmH2O, each held for 30 s with 20 s between them, then 30 s to disconnect, and a closing 60 s without CPAP. The page's abstract says the steps run from 4 to 12 cmH2O, and its methods say 4 to 20. The collection script and the nominal length fit 4 to 12: that is 17 steps, ending near 920 s, with the closing period near 940 to 1,000 s. The highest step actually present is reported at stage S1. The pressure always rises in the same order.

## What the model receives and what it has to tell

One estimate is made at every issue row i. Every input uses rows up to and including row i and nothing later (Technical section 9). This is what "at the same moment" means in practice: the model may use the past and the present of the tapes, never the future.

**Tape steps.** A tape step is the change of a tape's length over 4 rows, which is nominally 0.04 s. The most recent step of the chest tape is C(i) - C(i-4). The one before it is C(i-4) - C(i-8), and so on back in time. In general, step number k is C(i - 4k) - C(i - 4k - 4), for k = 0, 1, 2 and so on, and the same holds for the belly tape. A model is given steps, not lengths. The reasoning is that air moving in or out goes together with the chest and belly changing in size, so a change of circumference over a short time is the natural thing to compare with a flow. How well it tells the flow is what this study measures. The linear model and the small network get 50 steps of each tape, which cover 200 rows or 2.0 s. The sequence network gets 125 steps of each tape, which cover 500 rows or 5.0 s.

**Level block (4 values).** For each tape, two values that describe where the tape stands within the recent breathing: its length at row i minus its mean length over rows i-2,999 to i (30 s), and its highest minus its lowest length over those same rows.

**Size block (7 values).** Seven values that describe the person's size: the chest tape's mean length over rows 1 to 500, the belly tape's mean length over rows 1 to 500, height in cm, weight in kg, sex (0 for a woman, 1 for a man), chest depth in cm and chest width in cm. The last five come from the pinned subject table. The table's two chest columns carry "[mm]" in their titles but hold centimetres, as a comment in the authors' collection script says. If a value is missing or is not a number, it is replaced by the mean over the people the model is being fitted on, and the person is listed.

**Never given to a model.** Gauge pressure, any flow value, any pressure drop of a limb, age, cell, health group, and anything from the health history.

**The target** (correction 6). The target is what the model has to tell. It is written y(i) and is made of two means of the flow F. The first is the mean over rows i-19 to i: 20 rows, or 0.2 s. The second is the mean over rows i-5,999 to i: 6,000 rows, or 60 s. The target is the first minus the second, in L/s, with breathing in positive. In words, it is the flow of the last fifth of a second compared with the average flow of the last minute. The reason is that a steady stream of air can pass through the device while the machine holds pressure, for example through a leak at the mask. A tape cannot register a steady stream, because the body's circumference does not change with it. Taking away the running mean removes the steady part. This form is the primary form for every person, and no rule switches it. The running mean is taken over the target-valid rows of its window (see "Which rows count").

**Raw form.** The mean of F over rows i-19 to i, without the running mean taken away. It is reported beside the primary form and carries no verdict.

**Later windows.** Targets whose 20-row window ends 20, 50 or 100 rows after the issue row (0.2, 0.5 or 1.0 s later) are reported without a verdict (see "Results reported without a verdict"). S1 completion (2 December 2026): for the window that ends h rows after the issue row, where h is 20, 50 or 100, the target of issue row i is the target defined above, computed at row i + h instead of row i; it is written y(i + h). Row i is used for that window, in fitting and in scoring, only if three things hold. It is a common row (see "Which rows count"). Row i + h is not after the last row T. And the first two rules for common rows also hold at row i + h: rows i+h-19 to i+h are all target-valid, and rows i+h-5,999 to i+h hold no split (a break in the time stamps, defined under "Which rows count") and at least 3,000 target-valid rows. Row i has to be a common row because all fitting and all scoring use common rows only (see "Words used on this page"). The other two rules are not checked again at row i + h, because they concern the tape readings, which are still taken at row i. Only people with at least 15,000 common rows are used. For each window, R0 (the rule that always answers 0 L/s), R1 and A1 (the linear model) use the same rows, in fitting and in scoring; all three are described under "Every rule and model in the comparison". In the fits each row weighs 1 divided by its person's number of these rows, so each person counts the same.

**If people's rates differ** (correction 2). Stage S1 measures every fitting person's rate. If they are not all within 2% of their median, every tape step is divided by the time it spans, which is the person's own time per row, measured on rows 1 to 6,000, times the number of rows. The steps are then in mm per second and no longer depend on how fast a device wrote its rows. The level block and the target do not change. S1 fill-in: every fitting person's rate is within 2% of the median rate of 100.02 rows a second, so the tape steps are used as they are, in mm.

An estimate is computed wherever enough earlier rows exist. The quality rules of the next section choose which rows are used for fitting and scoring. They never change an estimate.

## Which rows count

Not every row of a recording is fit for use. A sensor can reach the end of its range, the person can take the mask off, a tape can slip. The quality rules decide, before any model is involved, which rows count (Technical section 10). The rules read counts and time stamps only. None of them reads a model's output. No rule that makes the target invalid reads a tape, so the tapes cannot decide which airflow values count as valid or which of them enter the running mean of the target. Two of the rules for common rows below, rules 3 and 4, do read the tapes, and only the tapes: they decide which issue rows are used for fitting and scoring, and so which airflow values are compared with estimates.

**Checks before a person is used.**

- The fingerprint of each of the person's two files equals its value in `ALLOCATION.json`.
- **Counts agree with the unit file.** We convert the counts to pressures ourselves and compare with the authors' unit file: the two must agree within 0.0001 cmH2O on at least 99.9% of rows. For the tapes, for consecutive rows within the same turn of the barrel, the step in the unit file must equal 2 x pi x (22 - 0.15 x the number of full turns) x (the change in counts) / 4,096 within 0.001 mm, again on at least 99.9% of such rows. A person who fails is excluded as "source mismatch". The two tolerances are fixed here and are not among the numbers set at S1.

**Marks on rows.**

- **Split.** A recording is split between two rows whose time stamps are more than G = 0.1 s apart or go backwards. A gap like that means the recording was interrupted. No window may reach across a split. G is confirmed at S1. S1 fill-in: G = 0.1 s is confirmed.
- **Rail.** A sensor at the end of its range is "at a rail" and its reading can no longer be trusted. A row is at a rail if any of its three pressure counts is at or below 1,638 or at or above 14,746. These are 10% and 90% of the 16,384 counts.
- **Device not breathed through.** A row gets this mark if it lies in a stretch of 1,501 consecutive rows (more than 15 s) in which the gauge pressure count and both limb counts each stay inside their noise band, which means that nothing is happening at the sensors beyond their own noise. The bands are fixed on fitting people at S1. S1 fill-in: the bands are 60 counts for the gauge pressure, 12 counts for the inspiratory limb and 15 counts for the expiratory limb. This mark looks ahead: whether a row is marked can depend on the three pressure counts of up to 1,500 later rows. It reads no tape. It decides which rows are fitted and scored and which rows enter the target's running mean, and it never changes an input or an estimate. The causality test described under "Checks before the models are frozen" covers inputs and outputs; it does not cover marks.
- **Target-valid row.** A row that is neither at a rail nor marked "device not breathed through".
- **Tape fault.** A row at which either tape changes by more than 1 mm from the row before. One row is 0.01 s at the nominal rate. The authors treat a jump of that size as the tape slipping, and this plan does the same. The fault zone is that row and the next 100 rows (1 s).

**Common rows** (graft 2, correction 15). An issue row i is a common row if all four of these hold:

1. Rows i-19 to i are all target-valid. These are the 20 rows of the target's short mean.
2. Rows i-5,999 to i hold no split, and at least 3,000 of them are target-valid. These are the 6,000 rows of the target's running mean.
3. Rows i-3,399 to i hold no row of a fault zone.
4. Each tape's highest minus lowest length is at least 1 mm over rows i-2,999 to i, and also over rows i-3,399 to i-400. A tape that moves less than that is taken as not following the breathing. The 1 mm is confirmed at S1. S1 fill-in: the 1 mm is confirmed.

Rules 3 and 4 reach back 3,400 rows because the level block looks back 30 s, and the stale twin of verdict V2 looks 4.0 s further back than that. One set of common rows serves every arm, both verdicts and every twin. Each verdict is therefore scored on rows that are valid for all the arms it compares. This is stricter than keeping a separate set for each verdict.

**People.** A person needs at least 15,000 common rows to be fitted or scored. At 25 estimates a second that is 600 s at the nominal rate. A test person who can be scored is called assessable. A verdict needs at least 26 of the 32 test people. With fewer, the verdict is "not assessable".

**Flags, not exclusions.** Closures of the shutter and large body movements are flagged by rules that are set at S1. Flagged rows stay in every score. Errors are also reported separately inside and outside each flag, so that a reader can see whether those moments behave differently. S1 fill-in: the shutter flag uses R = 6.625 cmH2O and, on the fitting people, flags no row at all. The movement flag uses a change over 100 rows of 4.80 mm for the chest tape and 4.73 mm for the belly tape.

**Chest depth and width in the first row.** The first row of a count file holds a chest depth and a chest width. At S1 they are compared with the subject table and differences are listed. The subject table is the source that is used.

## Every rule and model in the comparison

Each rule or model that produces estimates is called an arm (Technical section 11). Some arms are very simple on purpose. A fitted model has shown something only if it does better than a simple rule that anybody could write down. Three arms, A1, A2 and A3, are the candidates: the chosen model M\* is picked from them.

**R0: always zero.** This arm answers 0 L/s at every issue row. It is the floor. An arm that cannot do better than R0 has learned nothing about the airflow.

**R1: two fixed gains.** A gain is a number that a reading is multiplied by. R1 takes how much each tape changed over the last 20 rows and multiplies each change by its own gain: gC x (C(i) - C(i-20)) + gB x (B(i) - B(i-20)). The gains are in L/s for each mm of change over 20 rows. There is no offset, which means nothing is added. The two gains are the same for every person. R1 is the baseline of verdict V1: the fitted model has to beat it.

**R1d: two gains with a delay.** R1 with one delay, shared by both tapes. The change is taken between rows i-D-20 and i-D, and D is chosen from 0 to 25 rows inside the folds. Because D is never below zero, R1d uses the same tape change as R1 or an older one, never a later one. It shows whether reading the tapes a little earlier lowers the error of the two gains, so that readers can see how much of a fitted model's advantage over R1 a simple delay could give. It is reported without a verdict.

**A1: linear model.** Each of the 100 tape steps of the last 2.0 s (50 of each tape) is multiplied by its own number, called a weight, and the results are added. The weights are fitted with a ridge penalty. A ridge penalty keeps the weights small, so that the model does not fit the noise of its fitting people. A1 is a candidate.

**A2: small network.** A neural network is a model built from layers of simple units. Each unit multiplies each of its inputs by its own weight, adds the results, and passes the sum through a simple function; the outputs of one layer are the inputs of the next. The layers between the inputs and the final output are called hidden layers. A2 is a neural network with two hidden layers of 64 units each. It receives the tape steps of the last 2.0 s (or of the last 1.0 s; the folds decide), the level block and the size block. With 2.0 s that is 111 input values, and the network has 11,393 adjustable numbers, called weights. A2 is a candidate.

**A3: sequence network.** A network that reads the tape steps in their order in time. It has five layers of one-dimensional convolutions. A convolution layer slides a short window along the sequence of steps and, at each position, adds up the values in the window, each multiplied by a weight. The settings are kernel 5, dilations 1, 2, 4, 8 and 16, and 16 channels. Kernel 5 means that the window holds 5 values. The dilation is the spacing between those values: 1 means neighbouring steps, 2 means every second step, and so on up to 16 in the fifth layer. With these spacings the five layers together reach back exactly 125 steps. 16 channels means that each layer computes 16 such sums side by side, each with its own weights. The layers are causal, which means they look only backwards in time. A3 reads the 125 tape steps of the last 5.0 s, and its result is joined at the end with the level and size blocks. It has 5,825 weights. A3 is a candidate.

**M\*: the chosen model.** The one candidate among A1, A2 and A3 that is chosen by the rule in "How settings and the final model are chosen". M\* carries both verdicts.

**U1: the rule calibrated on the person.** Two gains and an offset, fitted on the person's own rows 1 to 6,000. Those rows lie before any mask pressure. U1 is reported without a verdict. It needs device airflow recorded from that person, so it is not available for a person who has never been measured, and that is exactly the case this study is about. It shows how far a rule of the same simple shape gets when it is allowed to know the person's own airflow from the first minute.

**C-stale: the stale twin.** M\* fitted again with every tape input 4.0 s older: the tape steps and the level block are computed at row i-400 instead of row i. The size block and the target stay the same. C-stale is the comparator of verdict V2. Breathing is regular, so a model with old readings can still guess the rhythm. If M\* is not clearly better than C-stale, its skill may come from rhythm alone.

**C-swap: another person's inputs.** For each test person, the frozen M\* is given all the inputs of a different test person instead of that person's own: the other person's tape steps and, where M\* uses them, the other person's level values and size values. The other person is the next one in key order in the same cell, going back to the first after the last. The estimates are scored against the target of the person being scored, which comes from that person's own airflow. This should not work. If it does better than R0, this suggests that the model has picked up the timetable of the session, which is the same for everybody, rather than the person's breathing. The write-up then flags "schedule leak".

**C-nosize.** M\* fitted again without the size block. It shows what the seven size values contribute. It is reported without a verdict (correction 7).

**Chest-only and belly-only.** M\* fitted again with one tape. The other tape's steps, level values and mean length are removed. Reported without a verdict.

Details that complete the list:

- **R1 and R1d** are fitted by least squares on the fitting people's common rows. Least squares picks the gains that make the sum of the squared errors smallest. Each row has the weight 1 divided by its person's number of common rows, so each person counts the same in total.
- **A1** has an offset, and the penalty does not apply to it.
- **A2 and A3** use the ReLU function between layers, which passes positive values and turns negative values into zero. A3 uses no padding: padding would add invented values, usually zeros, before the first step, and A3 adds none. Its last output therefore sees exactly the 125 real steps. That output (16 values) is joined with the 11 level and size values, followed by a layer of 16 units and then one output. The networks give the target in L/s directly.
- **U1** is fitted on the person's issue rows 24, 28 and so on up to 6,000, against the raw 20-row mean of the flow. It uses rows that are target-valid, free of fault zones, and free of splits within the last 20 rows. With fewer than 500 such rows, U1 is "not available" for that person. Its estimate of the primary target uses the two gains only. Its estimate of the raw form uses the gains and the offset.
- **C-swap** is scored on rows that are common rows for both people.
- **C-nosize** does not apply if M\* is A1, because A1 has no size block.

## How the models are fitted

Fitting means choosing a model's numbers so that its estimates come close to the target on the fitting people. These rules fix how that is done (Technical section 12).

- **People weigh equally.** A person with a long recording must not count for more than a person with a short one. In the fits that have an exact solution (R1, R1d, U1 and A1), each row has the weight 1 divided by its person's number of common rows. The networks are fitted in small portions of rows, called batches. For each place in a batch, a person is drawn at random, with the same chance for every person of the fit, and then one of that person's common rows is drawn, with the same chance for every row. A row can be drawn more than once. The loss is the plain mean of the absolute error over the batch.
- **Loss.** The loss is the quantity that a fit makes as small as it can. R1, R1d, U1 and A1 minimise the squared error. A2 and A3 minimise the absolute error.
- **Scaling of inputs.** Inputs are brought to a similar size before fitting. For the tape steps, one mean per tape is taken away and the result is divided by one standard deviation per tape; the same pair of numbers is used for every step back in time. Each level value and each size value has its own mean and standard deviation. All of these numbers give each person the same weight, and they come from the people of the fit only: 40 people in a fold fit, 48 in a final fit.
- **A1.** The fit minimises two things added together. The first is the mean squared error with each person weighing the same: the mean, over people, of each person's mean squared error on common rows. The second is the penalty k x v x (the sum of the squared weights). Here v is the mean variance of the scaled inputs, with each person weighing the same, and k is one of 0.1, 1, 10, 100 and 1000, chosen by the folds.
- **A2.** The optimiser is AdamW, a standard method for adjusting a network's weights step by step. One step is called an update: the weights are changed once, using the errors on one batch. The learning rate sets the size of each change, and the weight decay pulls every weight slightly towards zero at each update, which, like the ridge penalty, keeps the weights small. A2 uses a learning rate of 0.001 and a weight decay of 0.0001. The learning rate follows the one-cycle schedule of the network library (PyTorch, see "Software, computer use and measured times"), which raises it and then lowers it, with a top rate of 0.001 over all updates; its other settings are those of the pinned library version. A batch has 1,024 rows. A fit makes 20,000 updates. Two settings are compared in the folds: 25 or 50 tape steps (1.0 s or 2.0 s). The lower fold error wins, and a tie goes to 25.
- **A3.** The same optimiser and schedule, a batch of 256 rows, 10,000 updates, and one setting.
- **No early stopping.** Every fit runs its full number of updates. Nobody decides to stop a fit when it looks good.
- **Seeds.** A seed is a number that fixes the sequence of a random-number generator, so that a run can be repeated exactly. The seeds are 20261128, 20261129 and 20261130. The library's seed is set before a model is built, and a generator with the same seed draws the batches. A fold fit uses 20261128. A final fit is made three times, once with each seed, and the arm's estimate is the mean of the three outputs.
- **Twins** use the settings, the number of updates and the seeds of M\*. If M\* is A1, a twin uses the same k.
- **Budget.** At most 36 network fits are made: 12 fold fits of A2 (two settings in six folds), 6 fold fits of A3, 6 final fits (three seeds for each network), and up to 12 twin fits (four twins, three seeds each). Nothing else is tuned.
- **Export.** The final weights are written as NumPy arrays. NumPy is the standard Python package for arrays of numbers. Scoring computes the estimates in NumPy alone, without the network library. Before the freeze this computation is checked against the library: the two must agree within 0.00001 L/s.

## How settings and the final model are chosen

Every choice is made inside the 48 fitting people, with the six folds listed in `ALLOCATION.json` (Technical section 13). The method is this. A model is fitted on five folds, which is 40 people. It then makes estimates for the sixth fold, 8 people it has not seen. For each of those people the mean absolute error on their common rows is taken. This is done six times, so that each fold is left out once. The fold error of an arm is the mean of these per-person errors, one for each fitting person who has enough common rows.

1. A1's k, A2's history setting and R1d's delay D are each chosen by the lowest fold error. A tie means fold errors that are equal as the computer calculates them, in 64-bit floating point, the usual number format. A tie goes to the larger k, to 25 tape steps and to the smaller D. Each of these is the plainer setting: a stronger penalty, a shorter history, a shorter delay.
2. M\* is the simplest candidate, in the order A1, A2, A3, whose fold error is at most 1.01 times the lowest fold error among the three. A more complicated model is chosen only if every simpler one has a fold error more than 1% above the lowest.
3. The final models of every arm are then fitted on all 48 fitting people.

The fold tables are published. Fold errors are labelled as fold errors on fitting people. They are not test results.

## Checks before the models are frozen

Each of these checks, called gates, is run on fitting people (Technical section 14). If a gate fails, the test people stay unopened.

**Causality test.** This test confirms that no estimate uses a row from the future. For each fitting person, 200 issue rows are drawn from the person's common rows with `numpy.random.default_rng([20261128, subject number])`. This is NumPy's random-number generator, and the numbers in brackets are its seed. For each drawn row the recording is changed in two ways. In one, every later row is replaced by noise. In the other, every later row is cut off. The noise is a whole number from 0 to 16,383, drawn with equal chance for each of the six count columns of each later row by `numpy.random.default_rng([20261128, subject number, issue row])`; the time stamps are kept. If the code is correct, nothing about the estimate at the drawn row can change. The inputs must not change by more than 0.000000001 in their own units, and the outputs must not change by more than 0.000001 L/s, for every arm. The test is repeated on the test people at stage S3, before any error is computed. S1 completion (2 December 2026): the 200 rows are drawn without replacement, so no row is drawn twice. In exact terms they are `numpy.random.default_rng([20261128, subject number]).choice(the person's common rows in ascending order, size=200, replace=False)`, and a person with fewer than 200 common rows has every common row tested. The text above speaks of "each of the six count columns", but a count file holds a time stamp and five count columns. The noise is still six numbers for each later row, as the text says, drawn in one call: `numpy.random.default_rng([20261128, subject number, issue row]).integers(0, 16384, size=(number of later rows, 6))`. The first number of each row, the one in the time stamp's column, is not used, because the time stamps are kept. The other five replace the counts of the gauge pressure, the inspiratory limb, the expiratory limb, the chest tape and the belly tape, in that order.

**Sensitivity gate** (graft 3). This gate confirms that the pipeline can see breathing at all. R1, as estimated by the folds, and U1 must each have a lower error than R0 on the primary target in at least 40 of the 48 fitting people. A fitting person who is excluded, or for whom U1 is not available, counts as not beating R0. If even these simple rules cannot beat "always zero", something in the pipeline is broken. The fault then lies with the pipeline and not with the question. S1 completion (2 December 2026): only 41 of the 48 fitting people have at least 15,000 common rows (item 7 of "Numbers that can only be set from recordings") and the other 7 count as not beating R0, so R1 and U1 must each beat R0 in at least 40 of those 41; the margin is small, and the rule stays as written.

**Expected half-width** (graft 4, correction 10). The result of a verdict comes with a 95% interval, a range that expresses how uncertain the result is. Half of the width of that range is the half-width. The freeze records, for each verdict, the half-width its interval is expected to have: 1.96 x s / the square root of 32. Here s is the standard deviation, over fitting people, of the effect d that is defined in the next section. For V1, d comes from the fold estimates of M\* and R1. For V2 it comes from the final M\* and the final C-stale on the fitting people. Those models have seen the people they are compared on, so this number is labelled in-sample. If an expected half-width is above the verdict's threshold, the freeze says in advance that this verdict is unlikely to separate its threshold from no difference.

**Detectable effect.** For V1, the smallest mean effect that the study could detect with 80% power is taken as 0.545 x s. Power is the chance that a test finds an effect that is really there. The freeze records this smallest effect. If it is above 0.20, the study is too weak, and the work returns to the lead. S1 completion (2 December 2026): in the expected half-width and in the detectable effect, s is the sample standard deviation of the fitting people's values of d: the squared differences from their mean are added up and divided by n - 1, where n is the number of those values, and then the square root is taken.

**Fit time.** The time of one fit of each arm was measured on invented arrays (see "Software, computer use and measured times"). One A3 fit took about 20 s, against the limit of 240 s in "When work stops". The judge set an outer limit of 1,200 s for one A3 fit. That limit is kept by the same rule, because no fit runs past 240 s. The times are measured again with the real pipeline at S1. S1 fill-in: with the real pipeline, one A2 fit took 16.1 s and one A3 fit took 21.4 s. Both are under their limits of 120 s and 240 s, so the number of updates stays at 20,000 and 10,000.

**What else the freeze holds.** The freeze also records which candidate became M\* and every setting chosen in the folds (see "How settings and the final model are chosen"). It holds one Simple sentence for each possible outcome of each verdict. These sentences are written before any test result exists, by the writer of the Simple edition, from the meanings given in the next section.

## How error is measured and how the verdicts are reached

All of this is fixed now, so that the test people's recordings can be scored once, by rule (Technical section 15).

**Error.** For an arm a and a person p, E(a, p) is the mean absolute error over that person's common rows, against the primary target, in L/s. The absolute error of one estimate is how far it is from the target, whether above or below.

**Effect.** To compare arm a with arm b for person p: d(p) = 1 - E(a, p) / E(b, p). As an example with invented numbers, if arm a has an error of 0.09 L/s and arm b has 0.10 L/s, d is 0.10, so arm a has 10% less error. A d below zero means arm a is worse. The statistic of a comparison is the mean of d(p) over the assessable test people. It is reported together with the number of people whose d(p) is above zero.

**Order of people.** People are taken cell by cell, in the order in which `ALLOCATION.json` lists the cells, and by ascending subject number inside a cell.

**Interval** (correction 16). The 95% interval comes from a paired bootstrap. A bootstrap imitates repeating the study with other people: it draws people again and again from the people the study has, with the same person allowed more than once, and looks at how much the statistic moves. Paired means that the two arms of a comparison are always scored on the same drawn people, so that the comparison stays person by person. Here people are drawn inside each of the eight cells, so every imitation keeps the balance of sex and health group. The draws are fixed by `U = numpy.random.default_rng(20261128).random((10000, 8, 4))`. In words: NumPy's random-number generator, started with the seed 20261128, fills a table U of 10,000 x 8 x 4 random numbers, each at least 0 and below 1. The table has one layer for each of the 10,000 resamples, one row for each of the 8 cells, and 4 numbers in each row, because a cell holds four test people. In resample b, a cell c with m assessable people draws the people at the positions floor(U[b, c, j] x m) for j = 0 to m-1. Here U[b, c, j] is number j in row c of layer b. Multiplying it by m and taking the floor, which means rounding down to a whole number, gives a position from 0 to m-1 in the cell's list of assessable people, in the order above and counted from 0. Every position has the same chance, and a person can be drawn more than once. The statistic is the mean over all people drawn. The interval runs from the 2.5th to the 97.5th percentile of the 10,000 values, computed by `numpy.percentile` with its default linear method. That method sorts the 10,000 values and works out where the percentile falls among them. When it falls part of the way between two neighbouring values, the result lies the same part of the way from the lower value to the higher one. The same U serves every comparison. A cell with no assessable person adds nothing, and the write-up says so.

**p-value.** A p-value says how often a result at least this large would arise if there were no real difference between the two arms. It comes from a two-sided sign-flip test. If the two arms were equally good, each person's d would be as likely to be positive as negative. The test therefore flips the signs of the d values at random, many times, and counts how often the mean lands as far from zero as the mean that was observed. The flips are fixed by `S = numpy.random.default_rng(20261129).integers(0, 2, size=(100000, 32)) x 2 - 1`. In words: the generator, started with the seed 20261129, fills a table of 100,000 rows and 32 columns with whole numbers that are each 0 or 1 with equal chance, and multiplying by 2 and taking away 1 turns every 0 into -1 and every 1 into +1. So S is a table of +1 and -1 values. Each row is one random set of sign flips, and each column belongs to one test person, in the order above. The column of a person who is not assessable is dropped. For one row of S, S x d multiplies each person's d by that person's +1 or -1 in the row, and mean(S x d) is the mean of the results. Then p = (1 + the number of rows of S for which the absolute value of mean(S x d) is at or above the absolute value of mean(d)) / 100,001. The 1 added to the count, and the 100,001 in place of 100,000, count the observed d values, with no sign flipped, as one more set, so p is never zero. The same S serves both tests.

**Two tests.** Two tests give two chances of a false alarm. Holm's correction over V1 and V2 keeps the chance of any false alarm at or below 0.05. The smaller p is doubled. The larger p becomes the larger of itself and the doubled smaller one. Both are capped at 1. As an example with invented numbers, p-values of 0.01 and 0.04 become 0.02 and 0.04.

**Labels.** The rules are tried in this order. T is the verdict's threshold: 0.10 for V1 and 0.30 for V2.

1. **Supported:** the mean d is at or above T, the adjusted p is below 0.05, and d(p) is above zero in at least 22 of 32 people. With fewer assessable people the number is two thirds of them, rounded up.
2. **Harmed:** the mean d is at or below -T and the adjusted p is below 0.05.
3. **Practically no change:** both ends of the 95% interval lie strictly inside -T to +T. The lower end is above -T and the upper end is below +T.
4. **Inconclusive:** anything else.

With fewer than 26 assessable test people, the label is "not assessable".

Three examples with invented numbers, for V1 with its threshold of 0.10. A mean d of 0.14 with an adjusted p of 0.01 and d above zero in 25 of 32 people is Supported. An interval from -0.03 to 0.06 is Practically no change, unless the first two rules already applied. A mean d of 0.09 with an interval from 0.02 to 0.16 is Inconclusive: the mean is below the threshold, and the upper end of the interval is above it.

If V2 is not Supported, no statement about coupling in the present breath is made, whatever V1 says.

**What each outcome means.**

| Outcome | Meaning |
|---|---|
| V1 Supported | For seated adults like these, on this device, a model fitted on other people tells device airflow from two tapes with at least 10% less error than two fixed gains. |
| V1 Practically no change | Two fixed gains are as good as the fitted model. R1's error in L/s is then the result. |
| V1 Harmed | The fitted model learned its fitting people and does worse on new people than two fixed gains. |
| V1 Inconclusive | These 32 people do not settle it, and the write-up says so. |
| V2 Supported | Tape readings from the present breath carry the skill: the same model with readings 4.0 s old is at least 30% worse. |
| V2 not Supported | Most of the skill may be rhythm. No statement about coupling in the present breath is made. |

There is one scoring run. `results.json` is written once and is never issued again. Before the results are written up, the scoring is repeated independently.

## Results reported without a verdict

These results are called descriptive. They carry intervals from the same resampling and no label (Technical section 16).

- The error in L/s of every arm.
- The share of the gap between R1 and U1 that M\* closes: (E(R1) - E(M\*)) / (E(R1) - E(U1)), from the mean errors over people. It is "not defined" if U1 is not better than R1.
- Errors by pressure step. The step of an issue row is the median gauge pressure over the 500 rows ending at it. Below 2.0 cmH2O it is "no mask pressure"; otherwise it is the nearest 0.5 cmH2O.
- Errors inside and outside the shutter flag and the movement flag.
- Errors by sex and by health group, as means over whole groups only. No single person's value is placed beside a group.
- The raw form of the target. R0, R1, A1 and U1 are fitted again, which is quick because their fits have an exact solution. The frozen M\* is scored without a new fit and is labelled so.
- Each person's own sensor zero (correction 5). The same four arms on a target in which the zero of each limb's sensor is the person's most frequent count in rows 1 to 6,000.
- The horizon ladder. R0, R1 and A1 are fitted again for target windows that end 20, 50 and 100 rows after the issue row. These rows are forecasts and are called so. No network is fitted for them. S1 completion (2 December 2026): the rows that are fitted and scored for each window are set under "What the model receives and what it has to tell".
- R1d, C-swap, C-nosize, chest-only and belly-only.
- The facts measured at S1, and the number of rows that each quality rule removes.

A method that is tried after a test result has been seen is a new method and is labelled exploratory (graft 6).

## Numbers that can only be set from recordings

Some numbers cannot be known before a recording has been read, for example how noisy a sensor is. This plan does not leave them to judgement. For each one it fixes a rule now, and the rule produces the number later (Technical section 17). Every number below is set on the 48 fitting people only, by the rule beside it, at stage S1, and is frozen at seal C1. Stage S1 may fill in these numbers and nothing else. Where a number is measured for each person, those per-person values are published with seal C1 under the dataset's subject numbers, without the people's health groups.

Most rules have a guard. A guard is a limit that shows that something is not as the plan assumed. If a guard trips, the work returns to the lead before C1. Several rules take "the median fitting person". That is the middle value when the fitting people are put in order, so that one unusual person cannot move the number.

S1 fill-in: the values below were set on 1 December 2026, on the 48 fitting people. Every file could be read, every person passed the check of counts against the unit file, and no guard tripped.

**1. Each person's last row and rate.** For each person: the last row T and the rate. Also the median rate of the fitting people, and how long 4, 20, 100, 200, 400, 500, 3,000 and 6,000 rows really last.
- Rule: the rate is (T - 1) / (the last time stamp - the first time stamp). If every fitting person's rate is within 2% of the fitting median, rows are used as they are. If not, tape steps are divided by the person's own time per row, measured on rows 1 to 6,000. Durations in the write-up are the measured ones.
- Guard: a rate "changes inside a recording" if any full block of 6,000 consecutive rows has a rate more than 2% away from the recording's overall rate. If that is so for more than 4 of the 48 people, the work returns to the lead.
- S1 fill-in: the median rate is 100.02 rows a second, and the rates run from 99.07 to 100.03. Every rate lies within 2% of the median, so rows are used as they are and tape steps are not divided. No person's rate changes inside the recording: the largest difference between a full block's rate and the rate of its whole recording is 1.0%. Measured, 4 rows last 0.0400 s, 20 rows 0.2000 s, 100 rows 0.9998 s, 200 rows 1.9995 s, 400 rows 3.999 s, 500 rows 4.999 s, 3,000 rows 29.99 s and 6,000 rows 59.99 s, almost exactly the nominal durations. The recordings of persons 2, 33, 42, 72 and 77 end with a single row written about 10 s after the row before it; that row is at a rail and falls in no full block. S1 completion (2 December 2026): a "full block of 6,000 consecutive rows" in the guard is read as one of the fixed blocks that follow each other without overlap, rows 1 to 6,000, rows 6,001 to 12,000 and so on; the separate reviewer of stage S1 accepted this reading.

**2. The gap G between time stamps that splits a recording.**
- Rule: 0.1 s.
- Guard: G is confirmed if splits remove at most 2% of the issue rows (9,000 to E) in the median fitting person.
- S1 fill-in: G = 0.1 s is confirmed. In the median fitting person no issue row is lost to a split; 10 people have one or two splits.

**3. The noise of the three pressure counts, and the three noise bands.**
- Rule: for each of the three pressure series and each person, take the differences between each row's count and the next over rows 1 to 6,000, take their standard deviation, and divide it by the square root of 2. The noise n of a series is the median over people. The band of a series is the larger of 2 counts and 8 x n, rounded up to a whole count. A row is "device not breathed through" if it lies in 1,501 consecutive rows in which each series' highest minus lowest count is within its band.
- Guard: the rule marks more than 5% of rows 9,000 to E in the median fitting person.
- S1 fill-in: the noise is 7.46 counts for the gauge pressure, 1.40 counts for the inspiratory limb and 1.83 counts for the expiratory limb, which gives bands of 60, 12 and 15 counts. In the median fitting person the rule marks no row from 9,000 to E, so the guard does not trip.

**4. The end row E.**
- Rule: for each person, L is the last row at which the median gauge pressure over the 500 rows ending there is above 2.0 cmH2O. This is where the mask pressure ends. Z is the first row of the last "device not breathed through" stretch of the cut recording, if that stretch starts after L; otherwise Z is T. This is where the person stopped breathing through the device, or where the recording ends. E is the smallest Z over the fitting people, rounded down to a full thousand, and at most 100,000. A person with no row above 2.0 cmH2O is listed and left out of this rule.
- Guard: E below 80,000.
- S1 fill-in: E is 100,000. The smallest Z, 101,064, is person 69's, and no person is left out. The guard does not trip.

**5. Sensor-zero facts.**
- Rule: for each limb's sensor, the share of fitting people whose most frequent count in rows 1 to 6,000 is more than one count away from the authors' idle reading (8,178.02 and 8,186.03).
- Guard: none. The judge's correction 5 would switch to each person's own zero if either share were above one quarter and the device papers confirmed that an idle limb reads zero. The papers do not confirm it (see "What the two device papers say"). The authors' offsets therefore stand whatever the shares are, and the alternative is not used in version 1. The shares are reported.
- S1 fill-in: the share is 0.50 for the inspiratory sensor (24 of the 48 people) and 1.00 for the expiratory sensor (all 48). As the guard says, the authors' offsets stand all the same.

**6. The smallest tape range that counts as moving.**
- Rule: 1 mm over 3,000 rows.
- Guard: confirmed if this rule removes at most 2% of the issue rows in the median fitting person.
- S1 fill-in: 1 mm over 3,000 rows is confirmed. In the median fitting person the rule removes no issue row.

**7. Tape faults per person, and the number of fitting people with at least 15,000 common rows.**
- Rule: counted with the rules of "Which rows count".
- Guard: fewer than 40 of the 48 fitting people have at least 15,000 common rows.
- S1 fill-in: 41 of the 48 fitting people have at least 15,000 common rows, so the guard does not trip. Persons 31, 33, 37, 43, 44, 47 and 53 have fewer. Persons 43 and 44 have none, because rule 4 of the common rows (each tape must move at least 1 mm) removes every one of their issue rows. The median number of tape faults per person is 1.

**8. The noise of the target when nobody is breathing through the device.**
- Rule: for each person, the standard deviation of the raw 20-row mean of the flow over the rows marked "device not breathed through" anywhere in the cut recording. The number is the median over the people who have at least 1,500 such rows. It shows how much the target moves from the sensors' noise alone, which no model can tell.
- Guard: the number is above 0.05 L/s, or fewer than 24 people have such rows. In the second case the number is reported as not measurable. Either case returns to the lead.
- S1 fill-in: 0.041 L/s, the median over the 42 people who have at least 1,500 marked rows. The guard does not trip.

**9. Steady flow under mask pressure, and the highest pressure step present.**
- Rule: for each pressure step, the mean raw flow and each limb's mean pressure drop, as the median over people.
- Guard: none. These are descriptive.
- S1 fill-in: the highest step present is 8.0 cmH2O, reached by 4 people; for the median person the highest step is 7.0 cmH2O. The table gives the median over people for each step. Each person's means are taken over the person's rows 500 to T, each row in the step defined under "Results reported without a verdict". The mean raw flow is the mean of F over the rows of the step. a and b are the pressure drops of the inspiratory and expiratory limbs, defined under "How a recording file becomes readings".

| Step (cmH2O) | People | Mean raw flow (L/s) | Mean a (cmH2O) | Mean b (cmH2O) |
|---|---|---|---|---|
| no mask pressure | 48 | 0.161 | 0.123 | 0.031 |
| 2.0 | 48 | 0.235 | 0.410 | 0.186 |
| 2.5 | 48 | 0.185 | 0.417 | 0.222 |
| 3.0 | 48 | 0.189 | 0.494 | 0.288 |
| 3.5 | 47 | 0.212 | 0.616 | 0.364 |
| 4.0 | 47 | 0.204 | 0.705 | 0.438 |
| 4.5 | 47 | 0.235 | 0.808 | 0.522 |
| 5.0 | 46 | 0.290 | 0.892 | 0.591 |
| 5.5 | 46 | 0.263 | 1.026 | 0.672 |
| 6.0 | 41 | 0.299 | 1.110 | 0.753 |
| 6.5 | 39 | 0.295 | 1.133 | 0.793 |
| 7.0 | 31 | 0.104 | 1.034 | 0.850 |
| 7.5 | 11 | -0.145 | 0.943 | 0.980 |
| 8.0 | 4 | -0.452 | 0.791 | 1.088 |


**10. The shutter flag.**
- Rule: a closure of the shutter blocks breathing out, so the flow stops and the pressure rises. A candidate row r is one where the flow ten rows earlier, F(r-10), was at or below -0.3 L/s (the person was breathing out) and the flow now, F(r), is within 0.1115 L/s of zero. The pressure rise of a candidate is P(r) - P(r-10). The rises of all candidates are sorted into bins of 0.25 cmH2O from 0 to 10, with each person weighing the same. The rule expects two kinds of rises if closures exist: small ones from ordinary breathing and large ones from closures, with empty bins between them. R is the middle of the widest run of empty bins that starts above 0.5 cmH2O and is at least 1 cmH2O wide. A closure starts at a candidate row whose rise is at or above R. The flag covers that row and the next 100 rows.
- Guard: if there is no such run of empty bins, R is 1.0 cmH2O and the flag is reported as uncertain. If flags cover more than 10% of the scored rows in the median fitting person, the flag is dropped and the write-up says so. Neither case returns to the lead, because a flag never removes a row.
- S1 fill-in: R is 6.625 cmH2O, the middle of the run of empty bins from 3.25 to 10 cmH2O. No candidate's pressure rise is above 3.19 cmH2O, so the flag covers no row of any fitting person. The flag is neither uncertain nor dropped. S1 completion (2 December 2026): the rule expects two groups of rises if the shutter closed, and it found one, so it cannot show whether shutter closures happened. It does not show that none happened.

**11. The movement flag.**
- Rule: for each tape, take each fitting person's 99th percentile of the absolute change over 100 rows, on issue rows 9,000 to E, and then the median of those values over the fitting people. A row is flagged if either tape exceeded its value at any issue row in the last 500 rows.
- Guard: none. Descriptive.
- S1 fill-in: 4.80 mm for the chest tape and 4.73 mm for the belly tape, as changes over 100 rows.

**12. The time of one fit of each arm, with the real pipeline and the measured E.**
- Rule: wall-clock seconds, the time a clock on the wall would show, on CPUs 8 to 15 with 8 threads (see "Software, computer use and measured times").
- Guard: the slow-fit rule of "When work stops". A fit that takes more than 120 s (A2) or 240 s (A3) is stopped, and the arm's number of updates is halved once. If a fit is still over the limit, the arm leaves the candidates. The number of updates is then set by this rule and frozen at C1. The time estimates themselves do not change.
- S1 fill-in: each arm was fitted once on the 41 fitting people with at least 15,000 common rows, with E = 100,000, on a machine shared with other work. R1 took 0.02 s, R1d 0.39 s for its 26 delays, U1 0.09 s for 48 people, A1 3.5 s for its five penalties, A2 16.1 s and A3 21.4 s. No fit passed its limit, so the updates stay at 20,000 for A2 and 10,000 for A3. S1 completion (2 December 2026): the fits were timed twice, and both runs are reported. The first run was made before a change that stores each batch of the networks in one block of memory; the change leaves the arithmetic as it was and makes the convolutions faster. Other work was also running on CPUs 8 to 15 at the time. In that run R1 took 0.02 s, R1d 0.38 s, U1 0.06 s, A1 4.8 s, A2 109.7 s, close to its limit of 120 s, and A3 157.1 s. The second run gave the times above, and the slow-fit rule was applied to it. It started only after three samples of 10 s in a row had each found CPUs 8 to 15 less than 15% busy on average; the wait was limited to 60 minutes. Both runs are under the limits, so the number of updates is the same whichever run is used, and the slow-fit rule stays as written. Stage S2 runs with CPUs 8 to 15 kept free of other work.

A rule that has to change between C0 and C1 makes a new protocol version. A separate reviewer admits it again while the test people stay unopened.

## Stages and seals

The work goes through stages. Between stages lies a seal: a commit on the public main branch that fixes what the next stage may not change. A seal also opens the next set of files or the next kind of work (Technical section 18).

| Stage or seal | What happens | What it opens |
|---|---|---|
| **C0 seal** | The allocation rule, `allocate.py`, the pins, `ALLOCATION.json`, this protocol with every fixed choice and the S1 rules (both editions and the machine-readable form), and the refusing downloader are on the public main branch. A separate reviewer has admitted the protocol and has recomputed the allocation. | The 96 files of the fitting people. |
| D1 | The count and unit files of the 48 fitting people are downloaded. | |
| S1 | Facts are measured on fitting people (the twelve items above) and the numbers are filled in. The pipeline code is written, with tests on invented data. Fit times are measured. A separate reviewer admits. | |
| **C1 seal** | The protocol with the S1 numbers, issued again in both editions and in its machine-readable form. | Fitting. |
| S2 | The folds, the choice of M\*, the final fits, the twin fits and the gates. | |
| **C2 seal (freeze)** | `FREEZE.json`. It holds the fingerprints of the allocation and of the protocol's two governing files (`PROTOCOL.md` and `PROTOCOL.json`) as they stand at the freeze; the fingerprints of the code, the weights, the fold tables and the environment (the pinned software); which candidate became M\* and every chosen setting; the expected half-widths and the detectable effect for V1; and the Simple sentence for each outcome. A separate reviewer checks the freeze. | The 64 files of the test people. |
| D2 | The files of the 32 test people are downloaded, and only once the freeze commit is on the public main branch. | |
| S3 | The quality report on the test people, made with the frozen rules, is completed and fingerprinted before any estimate is computed. Then the causality test. Then the estimates of every arm. | |
| **C3 seal** | The quality report and the score lock (the fingerprints of the estimates, of the tables of common rows and of the report), before any error is computed. | Scoring. |
| S4 | One scoring run; `results.json`; the Technical and Simple editions of the results; an independent repeat of the scoring; a separate reader for each text. | |
| **C4 seal** | The results. | |

The lead pushes each seal. Any change after C1 is a numbered deviation, with its reason and time, listed in `DEVIATIONS.md` in this folder. A method that is changed after a test result has been seen is labelled exploratory.

The order matters. The models are frozen before a test person's file is downloaded. The quality report on the test people is sealed before any estimate is computed. The estimates are sealed before any error is computed. Each rule is sealed in public before any result that could influence it exists.

## When work stops

These rules say in advance what happens when something goes wrong (Technical section 19).

| If | Then |
|---|---|
| The licence, the manifest, the subject table or one of the five page texts differs from its pin at a download | The stage stops and the difference is reported. |
| The count file and the unit file disagree in 5 or more of the 48 fitting people | Work stops before C1. |
| A guard of items 1, 2, 3, 4, 6, 7 or 8 trips | Return to the lead before C1. |
| The sensitivity gate fails | The pipeline is at fault. The test people stay unopened. Return to the lead. |
| The detectable effect for V1 is above 20% | Return to the lead. The test people stay unopened. |
| The causality test fails | Before D2: the code is corrected and the freeze is made again. After D2: a numbered deviation, and the results are labelled. |
| A fit runs more than twice its estimate. The estimates are 60 s for one A2 fit and 120 s for one A3 fit, so the limits are 120 s and 240 s. This holds whether the fit is timed at S1 or run at S2. | We stop our own process. The updates of that arm are halved once, for every fit of the arm: A2 to 10,000 and A3 to 5,000. If a fit is still over, the arm leaves the candidates. At S1 the change is written into the protocol issued again at C1. At S2 it is a numbered deviation. All of this happens before the freeze. This one rule also keeps the judge's outer limit of 1,200 s for one A3 fit, because no fit runs past 240 s. |
| Fewer than 26 test people are assessable | The verdicts are "not assessable". |
| A download returns status 429 or a status from 500 to 599 (the server is busy or has failed) | One retry after 60 s, then halt and report. |
| A download answers with a redirect that the rule in "Downloading" does not allow | Halt and report. Nothing is followed. |
| Somebody views a test person's data before the freeze is public | That person is dropped and the event is recorded. |
| C-swap beats R0, meaning that the lower end of the 95% interval of the mean d against R0 is above zero | The write-up flags "schedule leak" beside every result. |

## Downloading

`fetch.py` is the only route to the dataset's files. It uses only the standard library of Python, the modules that come with Python itself, so that no extra package has to be installed to run it. It has three stages (Technical section 20). It is called the refusing downloader because it refuses a stage whose conditions are not met.

| Stage | Files | Opens when |
|---|---|---|
| `pins` | The licence, the manifest, the subject table and the dataset page. No recording. | Always. |
| `D1` | The count and unit files of the 48 fitting people: 96 files, 789,114,719 bytes | `ALLOCATION.json`, `PROTOCOL.md`, `PROTOCOL.json` and `fetch.py`, each byte for byte as in this folder, are on the public main branch. |
| `D2` | The same files of the 32 test people: 64 files, 530,384,910 bytes | In addition, `FREEZE.json` is in this folder, is byte for byte on the public main branch, and names this allocation and the SHA-256 of `PROTOCOL.md` and of `PROTOCOL.json` as in this folder. |

- **The list of files** comes from `ALLOCATION.json` and from nowhere else (graft 5). A file of a test person is refused while the D2 gate is closed. No other file of the dataset can be requested through the script.
- **The freeze file.** `FREEZE.json` must hold `"schema": "interoceptomics-freeze/1"`, `"study": "chest-belly-airflow"`, `"allocation_sha256"` equal to the SHA-256 of `ALLOCATION.json`, and `"protocol_md_sha256"` and `"protocol_json_sha256"` equal to the SHA-256 of `PROTOCOL.md` and of `PROTOCOL.json` in this folder. The test people's files therefore open only for the protocol under which the freeze was made. If the protocol were changed after the freeze, the fingerprints would no longer match and the stage would stay closed.
- **How the gate is judged.** A real run asks the public repository for the tip, the newest commit, of its main branch. A dry run (`--dry-run`) makes no request and judges the gate from the local copy of that branch. Before C0 is public, the dry run prints "REFUSED: stage D1 is closed" and makes no request.
- **Pace.** One request at a time, at least 2.5 s between requests, a declared user agent (the script says who it is), and no download of the dataset's archive. On status 429 or a status from 500 to 599 there is one retry after 60 s, then a halt.
- **Redirects.** A redirect is an answer that says "the file is at this other address". PhysioNet answers some file addresses with a redirect to its open storage host. The script follows one redirect per file, and only when the `Location` header, the line of the answer that holds the new address, equals exactly `https://physionet-open.s3.amazonaws.com/respiratory-dataset/1.0.0/` followed by the same relative file name. Any other `Location`, a redirect without one, a second redirect, or a redirect of the dataset page halts the stage. A redirect can therefore lead only to the file that was asked for, and never to another person's file. The request to the storage host has its own two log lines and waits its 2.5 s like every other request. The SHA-256 check is the same whichever host sent the file, and the receipt names the address that sent it.
- **What was observed.** On 1 December 2026 the `pins` stage ran twice with this rule, once by the protocol writer and once by the separate reviewer, and made six requests each time. Both times PhysioNet answered the licence and the subject table with a redirect (status 302) to the storage address, and sent the manifest and the dataset page directly. Every file equalled its pin. Both kinds of answer occur, and the rule covers both. No recording address has been requested, so how PhysioNet answers those is not known before D1. S1 completion (2 December 2026): at stage D1 PhysioNet answered each of the 96 recording addresses with a redirect to the allowed storage address (see "What has already been looked at, and by whom").
- **The log.** A line is written to the private request log before every request (address, byte range, time) and one after it (status, bytes, SHA-256). The script refuses a destination or a log file that is equal to or inside the repository's top folder, so that neither a recording nor the log can be committed by accident.
- **Pins are checked again.** The licence, the manifest, the subject table and the page are read again and compared with the pins before D1 and before D2. Any difference stops the stage.
- **Where files go.** Each file goes into its own new directory outside the repository. It is kept only if its SHA-256 equals the value in `ALLOCATION.json`, and it gets a receipt. Code that reads the files lives elsewhere and runs with `python -I`, an isolated mode in which Python does not pick up code that happens to lie beside a script or a data file.
- **Numbers of requests.** With no retry, D1 makes at least 100 requests: 4 for the licence, the manifest, the subject table and the page, and 96 for the files. It makes at most 199, which is the case when each of the 99 file addresses redirects once. D2 makes at least 68 and at most 135. One file never takes more than three requests: the first, one redirect and one retry. The largest file is 12,290,780 bytes. Both stages together are 1.32 GB. The script stops if less than 3 GB of disk is free.
- **What the gates are for.** The gates guard against mistakes. They do not stop a person who edits the script. The reviews named in "Stages and seals" are the check on that.

## Software, computer use and measured times

The software is pinned so that the fits can be repeated (Technical section 21).

| Item | Pin |
|---|---|
| Interpreter | CPython 3.14.8 |
| Packages | NumPy 2.5.5; PyTorch 2.15.0, CPU build (`2.15.0+cpu`) |
| Full package list | Twelve packages with versions, in `PROTOCOL.json`. The SHA-256 of the list is `6bd4184809472e6a647e2de67306146da1e5c731fd1d85d98f29c2a74d4a7675` |
| Processor use | CPUs 8 to 15 by `taskset`, 8 threads, no graphics processor |
| System | Linux, x86_64 |

The interpreter is the program that runs code written in Python; CPython is its standard form. PyTorch is the library that fits the networks. The operating system numbers the processor's units of work as CPUs, and `taskset` is a command that keeps a program on chosen CPUs; this study uses CPUs 8 to 15. Threads are lines of work that run side by side; the fits use 8 of them. x86_64 is the common family of 64-bit processors. NumPy came from PyPI, the public index of Python packages. The CPU build of PyTorch came from the library's own index of CPU builds (`https://download.pytorch.org/whl/cpu`), because the build that PyPI offers for this system is the one with graphics-processor support.

**The timing probe.** `timing_probe.py` measures how long one fit of each arm takes. It uses invented arrays of the shape this plan expects: 48 people, 100,000 rows each, 22,750 estimates for each person. The probe numbers its invented rows from 0, so its issue rows run from 9,000 to 99,996. With rows numbered from 1 and E at 100,000, as this plan numbers them, a person has 22,751 issue rows. The probe reads no recording and no file of the dataset. It was run twice on 1 December 2026, on a machine shared with other work. After the first run the line that computes the loss of the network fits was simplified to the rule in "How the models are fitted", and the second run is the one recorded in `TIMING-PROBE.json`. After the admission review the sentence that states the slow-fit rule was reworded, in the script and by hand in `TIMING-PROBE.json`, to the rule in "When work stops", and the limit that the script compares its A3 time with became 240 s. No measured number changed, and the probe was not run again.

| Step | First run, s | Second run, s |
|---|---|---|
| Build inputs and target, 48 people | 4.5 | 45.8 |
| R1, one fit | 0.03 | 0.15 |
| R1d, 26 delays | 0.74 | 1.98 |
| U1, all people | 0.03 | 0.21 |
| A1, five penalties | 1.4 | 7.4 |
| A2, one fit (20,000 updates, batch 1,024) | 14.3 | 12.4 |
| A3, one fit (10,000 updates, batch 256) | 22.8 | 19.4 |

The steps that depend on memory varied about tenfold between the two runs, because other work shared the machine. The network fits were steady. At these times the 36 network fits of the budget take under 15 minutes in all. The estimates of 60 s and 120 s leave room for a busy machine.

## What will be published

In this folder, at the seals listed above (Technical section 22): this protocol in its Technical and Simple editions (`PROTOCOL.md`, `PROTOCOL-SIMPLE.md`) and its machine-readable form; the allocation and its script; the unchanged manifest (`pins/SHA256SUMS.txt`); the downloader; the timing probe and its result; the freeze; the quality report; the score lock; the results; the weights as NumPy arrays; the fold tables; tables of each person's errors under the dataset's own subject numbers and without health groups; a predictor, which is a short program that computes estimates from the published weights and needs NumPy only; invented examples; the Technical and Simple editions of the results; and `NOTICE.md`. The lead adds a row to the repository's `RIGHTS.md`, its table of licences and credits.

No recording, no waveform and no estimate for single rows is committed. The subject table is not committed.

The project's own code is under the repository's CC0 1.0 dedication, which places it in the public domain. The dataset keeps its CC BY 4.0 licence, and its attribution stays with the weights and results derived from it.

## Limits

These limits hold whatever the result is (Technical section 23).

- **One laboratory, one device, one session each.** Every person was recorded once, with the same home-built device, by the same research team. Nothing shows how the result carries over to another device, another tape or another laboratory.
- **Young adults.** Ages run from 21 to 58 and the median age is 23. All sat upright with a full-face mask and a CPAP machine, and with a belt of electrodes around the chest below the chest tape.
- **The order of pressures is tied to time.** The mask pressure always rises in the same order. An effect of pressure and an effect of the time spent in the session therefore cannot be told apart.
- **The target is the device's own flow value.** In the authors' own test the device read flow about 9% too high against a reference meter, and no correction is applied. The value includes any leak at the face mask.
- **Flow through both limbs.** The authors' formula takes one square root of the difference of the two limbs' pressure drops. If air passes through both limbs at once while the machine holds pressure, that is not the same as the difference of the two limbs' flows. Whether this happens is measured at S1. The primary target takes away the running mean, which removes a steady part of such a flow, but not the part that changes within a breath.
- **The baseline of V1 is fitted by squared error and scored by absolute error.** R1's two gains are the least-squares gains. Every arm is scored by mean absolute error, and the two networks are fitted by absolute error. Two gains fitted by absolute error could score slightly better than R1 does. V1 therefore compares M\* with two fixed gains as least squares gives them, and not with the best two gains for the error that is scored.
- **Zero and small flows.** Near zero flow one count of pressure is 0.11 L/s, and the two sensor offsets are fixed values from the authors' script.
- **32 test people.** People are the unit of this study. Rows within a person follow one another and are not independent. They describe that person's error and are never counted as separate cases. A cell holds four test people, so results by health group are rough.
- **The size block rests on self-report and hand measurement.** Height, weight, chest depth and chest width are as the subject table gives them.
- **What was known before the split.** The designer who wrote the salt had seen the subject table, the file sizes and the authors' alignment seconds.
- **The schedule is partly unclear.** The dataset page gives the top pressure as 12 cmH2O in one place and as 20 in another.
- **No reserve.** After this study the 80 people are spent for confirmatory tests, which are tests whose plan is fixed before the data are seen, as here. Any later method tried on them is exploratory.

## Changes from the reviewed design, completed rules and decisions

The design of this study was reviewed by a judge, who wrote an outline with fourteen points (P1 to P14), sixteen corrections and six grafts. The project lead added decisions. This section says where each is applied, where the protocol departs from them, which rules the protocol writer had to complete, and which decisions were written into this version (Technical section 24).

**Where each correction, graft and decision is applied.** The section numbers are those of the Technical edition.

| Item | Applied in |
|---|---|
| Correction 1, cut at the first negative time stamp | 8 |
| Correction 2, rows as time base; measured rate | 8, 9, 17 item 1 |
| Correction 3, one end row E; "device not breathed through" | 8, 10, 17 items 3 and 4 |
| Correction 4, device papers read before C1 | 6 |
| Correction 5, sensor-zero rule | 6, 8, 16, 17 item 5 |
| Correction 6, target relative to its running mean, no switch | 9 |
| Correction 7, V3 removed; Holm over V1 and V2 | 11, 15 |
| Correction 8, R1d | 11 |
| Correction 9, second set removed and unopened | 5 |
| Correction 10, expected half-width at the freeze | 14 |
| Correction 11, wording | 3, 9, 11 |
| Correction 12, what was seen before allocation | 4 |
| Correction 13, person 69 used; no special rule for 43 and 44 | 7 |
| Correction 14, environment pinned and checked on invented arrays | 21 |
| Correction 15, common rows; sensitivity gate | 10, 14, 19 |
| Correction 16, resampling inside the eight cells | 15 |
| Graft 1, more sealed at C0 | 1, 17, `PROTOCOL.json` |
| Graft 2, common rows | 10 |
| Graft 3, sensitivity gate | 14 |
| Graft 4, expected half-width and Simple sentences in the freeze | 14 |
| Graft 5, downloader takes its list from the allocation and refuses test files | 20 |
| Graft 6, a changed method is a new method | 16, 18 |
| Lead: no reserve; thresholds; second set unopened; environment; health details | 1, 5, 15, 21, 23 |

Correction 7 removed a third verdict, V3, on the body-size values that the design had proposed. The comparison stays as the arm C-nosize, without a verdict.

**Departures.** These are the places where this protocol does something other than the judge's text or the lead's decisions say.

1. The protocol, in both editions and in its machine-readable form, is written at C0 and not at S1. Every fixed choice is thereby sealed before a single byte of a recording exists (graft 1 and the lead's decision on reviews).
2. The judge's text names CPUs 0 to 7. The lead's decision names CPUs 8 to 15, and that is used.
3. The subject table is not committed, and `ALLOCATION.json` carries no person's cell, although the licence would allow both (the lead's decision on health details). The manifest is committed unchanged in `pins/`.
4. The dataset page is checked by five pieces of text and not by a fingerprint.
5. `fetch.py` also refuses stage D1 until `ALLOCATION.json`, `PROTOCOL.md`, `PROTOCOL.json` and the script itself are on the public main branch, and it requires `FREEZE.json` to name the allocation and the SHA-256 of the protocol's two governing files. The judge's graft asks only that test files are refused until the freeze is public.
6. The default for the sensor zero stands, because the papers do not give the confirmation in words.
7. Three requests were not logged before they were made: one request for the headers of the licence file, and two requests to the public repository of the project, which did not go to the dataset (see "What has already been looked at, and by whom").
8. The CPU build of PyTorch came from the library's own index and not from PyPI.
9. The timing probe was edited once after its first run, and both runs are reported. After the admission review its rule sentence was reworded without a new run.
10. The judge's outline names `https://physionet.org/files/respiratory-dataset/1.0.0/` as the address of every download. PhysioNet answers some of those addresses with a redirect to its open storage host. `fetch.py` therefore follows one redirect per file, to the same file name under one fixed storage address and to nothing else.
11. The judge's outer limit of 1,200 s for one A3 fit is not a separate rule. The slow-fit rule stops any fit at 240 s, which keeps the outer limit.
12. The judge's outline gives C-swap the tape readings of the next test person. This protocol gives it all the inputs of that person, the level values and the size values included. No input of the person being scored then enters the estimate, so the estimate can follow that person only through what the two people share, such as the timetable of the session.

**Rules the protocol writer had to complete.** The judge's outline and the design left these points open. Each is fixed above and is part of this version. The separate reviewer read all fifteen at the admission review of 1 December 2026 and accepted them, with small notes on ties, on the percentile method and on the slow-fit rule. The note on ties is applied in "How settings and the final model are chosen", the note on the percentile method in "How error is measured and how the verdicts are reached", and the note on the slow-fit rule in "When work stops" (Technical sections 13, 15 and 19).

1. One set of common rows for all arms and both verdicts, with input rules that reach back 3,400 rows.
2. The running mean of the target is taken over target-valid rows and needs at least 3,000 of them.
3. The equal weight of people in the network fits is carried by the way batches are drawn.
4. Scaling of inputs: one mean and one standard deviation per tape for the tape steps.
5. U1's rows, its smallest number of rows, and the use of its offset.
6. The layer sizes of A2 and A3 and the settings of the one-cycle schedule.
7. M\* by the order A1, A2, A3 inside 1%.
8. The index tables of the bootstrap and of the sign-flip test, the sign-flip seed 20261129, the Holm formula and the order of the labels.
9. The formulas of the expected half-width and of the detectable effect.
10. The fixed tolerances of the check of counts against the unit file, and the limit of 5 of 48 people.
11. Every rule and guard of the twelve items set at S1, among them the noise band, the end row E, the shutter flag and the movement flag.
12. The fit-time estimates and the halving of updates.
13. The horizon ladder, the raw form and the own-zero form are limited to arms whose fits have an exact solution, so that no network fit is added to the budget.
14. The handling of a file that cannot be read and of a missing size value.
15. The seeds, the noise and the tolerances of the causality test.

**Decisions written into this version.** The draft that the reviewer read left four points as questions. The admission review asked that the sealed text hold no open question. Each point is therefore settled here, on the cautious side. A different answer needs a new protocol version, admitted again while the test people stay unopened.

1. One-way valves are not taken as the papers' confirmation that an idle limb reads zero. The authors' offsets stand, and the alternative of correction 5 is not used in version 1.
2. No flow value is formed for each limb separately. Possible flow through both limbs under mask pressure is measured at S1 (item 9) and stays among the limits.
3. The device's program in the authors' record of design files (10.17632/7mshy2kcf3.3, CC BY 4.0) is not read. Rows stay the time base, and each person's rate is measured (item 1).
4. The fifteen completed rules above stand as written.

**Notes for the lead.**

1. The subject table stays out of the repository.
2. The dataset page gives the top pressure as 12 cmH2O and as 20 cmH2O. Nobody writes to the authors. The highest step present is reported at S1.
3. Disk: about 14 GB were free on the working machine on 1 December 2026. D1 and D2 need 1.32 GB.
4. The row in `RIGHTS.md` lies outside this folder and is the lead's to add.

## Fingerprints

These are the SHA-256 fingerprints named in this protocol. `PROTOCOL.json` lists the fingerprints of the other files of this folder, this page among them.

| File | SHA-256 |
|---|---|
| `SHA256SUMS.txt`, the dataset's manifest | `6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319` |
| `subject-info.csv`, the subject table | `21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8` |
| `LICENSE.txt` | `9a78e7f22742dde9f66ae235ec793ba2212019dc4d0ced75c4da09ced0b35fb2` |
| `README.txt` | `c73e2fed77c6c81857e0d02224df978a9c4e4c6876fea70c7a23872bb6147f54` |
| `Code/DataCollection_30MAR23.m` | `09e3ce14202255f717701fc598f6efcedb11153c95df86641574db21d638aa51` |
| `Code/DataConversion_07AUG23.m` | `b42aa266a85a3dfb8c3809768ccb3f06b1179d7b7c5a2e7053aa540e4ae1488d` |
| `Code/DataProcessing_29AUG23.m` | `d1e66f2aefad4688c4dc69406701dbbbb71749f3ba334f1de7a1178831ecbbb5` |
| `ALLOCATION.json` | `046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65` |
| `allocate.py` | `1b7414895abe216f194bfd95aae51bbeac2d17f6d212fee299b1c8da73a4fb87` |
| The list of twelve packages | `6bd4184809472e6a647e2de67306146da1e5c731fd1d85d98f29c2a74d4a7675` |
