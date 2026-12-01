# Chest and belly tape measures and device airflow: protocol

Technical edition, protocol version 1, 1 December 2026. [Simple edition](PROTOCOL-SIMPLE.md) · [Machine-readable protocol](PROTOCOL.json) · [Allocation script](allocate.py) · [Allocation output](ALLOCATION.json) · [Downloader](fetch.py) · [Timing probe](timing_probe.py) · [Data credit](NOTICE.md)

`PROTOCOL.json` governs where this text differs from it.

**S1 fill-in.** Re-issued for seal C1. On 1 December 2026 stage D1 fetched the count and unit files of the 48 fitting people, and stage S1 set the numbers of section 17 from those files alone, by the rules written there. Each value added at S1 is marked "S1 fill-in"; the rules have not changed. The test people's files have not been fetched. Per-person values are in `PROTOCOL.json`.

**S1 completion (2 December 2026).** The separate review that admitted stage S1 left eight points to the lead. The lead's decisions are written in where they apply, in passages marked "S1 completion (2 December 2026)": the record of stage D1 (section 4, and `NOTICE.md`); the rows fitted and scored for the later target windows (section 9); the draws of the causality test, the margin of the sensitivity gate and the standard deviation in two gates (section 14); the reading of the guard of item 1, what item 10 can show, and both timing runs of item 12 (section 17). They are the lead's decisions, not numbers set at S1, and are marked apart from the S1 fill-in for that reason. They settle readings that the text left open and add records; no rule written at C0 and no number set at S1 has changed.

## 1. What this protocol fixes

This study measures how well two tape measures, one around the chest and one around the belly, tell the airflow in the breathing device at the face mask at the same moment, for a seated adult whom the model has never seen and with no calibration on that person. It also tests whether a model fitted on other people does better than two fixed gains.

The data are the 80 adults of the "Respiratory dataset from PEEP study with expiratory occlusion", version 1.0.0, published on PhysioNet (DOI 10.13026/d767-e709, CC BY 4.0). Each person sat with a full-face mask for one recording of nominally 1,200 s. A CPAP machine, which holds a set air pressure in the face mask, raised that pressure in steps. A flow meter between the face mask and the machine gave the airflow; two spring-loaded tape measures with rotary encoders gave the chest and belly circumference.

48 people are fitting people and 32 are test people. No reserve is kept. The order was computed once (section 7).

Two comparisons carry verdicts:

- **V1 (primary).** The chosen model M* against the two-gain rule R1. Threshold: 10% lower error.
- **V2.** M* against the same model refitted with every tape input 4.0 s older (C-stale). Threshold: 30% lower error. V2 asks whether the skill comes from the present breath or from rhythm alone.

This file is written at seal C0, before anybody on this track has fetched or opened a byte of any recording. It fixes the question, the allocation, how a recording is read, the inputs and the target, the quality rules, the arms, the budgets, the seeds, the statistics, the labels, the stop rules and the stages. Twelve groups of numbers can only be set from recordings. They are left for stage S1 and listed in section 17, each with the rule that sets it and the people it may be set on, which are the fitting people only. Stage S1 may fill in those numbers and nothing else. At seal C1 this protocol is re-issued with the numbers filled in; the text of the rules does not change.

The protocol becomes binding when a separate reviewer has admitted it, has recomputed the allocation with code of their own, and the commit that adds it is on the public main branch.

The protocol follows the outline of the judge who chose this track (points P1 to P14), with the judge's sixteen corrections, the six grafts and the lead's decisions applied. Section 24 says where each one is applied.

| Outline point | Section here |
|---|---|
| P1 question and names | 1, 3 |
| P2 data and rights | 5 |
| P3 allocation | 7 |
| P4 reading a recording | 8 |
| P5 task | 9 |
| P6 quality rules | 10 |
| P7 arms | 11, 12 |
| P8 model choice | 13 |
| P9 gates before the freeze | 14 |
| P10 metrics and success rule | 15, 16 |
| P11 stages and seals | 18 |
| P12 downloads | 20 |
| P13 limits | 3, 23 |
| P14 published | 22 |

## 2. Terms

- **Row:** one line of a recording. Rows are numbered from 1. The device was meant to write 100 rows per second; the true rate is measured at stage S1 (section 17). Every window in this protocol is a number of rows. A duration in seconds beside it is the nominal one at 100 rows per second.
- **Count:** the whole number a sensor's converter or a tape's encoder wrote into the count file.
- **Issue row:** a row at which an estimate is made: rows 9,000, 9,004, 9,008 and so on up to the end row E.
- **Tape length:** `C(r)` for the chest tape and `B(r)` for the belly tape at row r, in mm.
- **Gauge pressure:** `P(r)`, the pressure at the face mask side of the device relative to room air, in cmH2O.
- **Device airflow, or flow:** `F(r)`, the airflow the device's flow meter gives, in L/s, breathing in positive.
- **Limb:** one of the device's two branches. The inspiratory limb leads from the CPAP machine to the person; the expiratory limb leads from the person to room air.
- **Fitting people, test people:** the 48 people whose recordings may be used to set numbers and fit models, and the 32 people opened once, after the freeze, for scoring.
- **Cell:** one of the eight groups the dataset's "Trial Classification" column forms (women or men; normal, asthmatic, smoker or vaper). Cells balance the split and the resampling. They are never a model input.
- **Arm:** one rule or model that produces estimates.
- **Twin:** a refit of the chosen model with one thing changed.
- **Common rows:** the issue rows of a person that pass every quality rule for every arm (section 10). All fitting and scoring uses common rows only.
- **Seal:** a commit on the public main branch that fixes something before the next stage begins (section 18).
- **Return to the lead:** work stops, the facts are reported, nothing changes without a decision, and the test people stay unopened.

## 3. Claim limits

- A tape reads circumference, in mm. It is not airflow and it is not lung volume.
- The target is airflow in the device at the face mask, leak included, in L/s. It is not flow in the airways.
- An estimate here is for the same moment as its inputs (horizon zero). It is not a forecast. The word "forecast" is used only for the descriptive rows of section 16 whose target window ends later.
- U1 is "the rule calibrated on the person". It is not an upper reference: it is calibrated without mask pressure and applied under it.
- Nothing here is a medical device or a diagnosis. No statement is made about flow inside the airways, lung volume, asthma, smoking or vaping, use in care, other postures, speech, sleep, children, patients, elastic bands or other devices.
- Results carry the labels of section 15. They are never called "validated" and never said to "prove" anything.

## 4. What has been seen so far, and by whom

No count file, unit file, processed file, impedance file or figure of the dataset has been fetched or opened by anybody who has worked on this track: the survey reader, the designer, the judge, the protocol writer, the writer of the Simple edition, the separate reviewer or the separate reader of the two editions. Their saved request logs and source lists name no address of such a file. S1 completion (2 December 2026): this paragraph and the table below describe the state before stage D1; what D1 fetched, and every request it made, is recorded at the end of this section.

| Who | What they read before the allocation was computed |
|---|---|
| The survey reader | On 28 November 2026, for the survey of open datasets that came before the two designs: the dataset page, the licence page, and the folder pages of the count and unit files and of the processed files (names and sizes). |
| The designer | The dataset page, README, licence, checksum manifest, the subject table (all rows), the public storage listings of the count and unit files and of the processed files (names and sizes), and the authors' three scripts. The processing script holds a number of seconds per person that aligns the two recording systems. |
| The judge | The dataset page, licence, checksum manifest and the storage listing of the count and unit files (names and sizes); from the designer's saved copies, the subject table, the README and the three scripts. |
| The protocol writer | The checksum manifest, the storage listing (names and sizes), the dataset page, the README, the licence and the three scripts, from saved copies whose hashes equal the pins. Of the subject table: its layout, its column names and the count of people per cell; `allocate.py` read the subject number and the "Trial Classification" column. Both device papers in full (section 6). |

So three kinds of facts about single people were known before the order existed: the subject table, the file sizes, and the authors' alignment seconds. The designer wrote the salt and the key rule after seeing them. The key of a person depends on the salt, the subject number and the manifest's hash of that person's count file; none of the three kinds of facts enters it.

The order was computed once, by `allocate.py`, on 1 December 2026 at 08:38:34 UTC, and is in `ALLOCATION.json`.

Three more reads of the allowed files were made on 1 December 2026, after the order existed. In the first round of the admission review the separate reviewer made seven requests of their own for the dataset page, the licence, the manifest and the subject table, recomputed the allocation with code of their own, and ran the `pins` stage of `fetch.py` once; that run halted at its first request, on a redirect (section 20). After that round the protocol writer ran the `pins` stage once with the redirect rule of section 20: six requests, for the licence, the manifest, the subject table and the dataset page. In the second round the separate reviewer ran the `pins` stage once more: six requests, for the same four items. That reviewer also asked the public repository once for its list of branches. The writer of the Simple edition fetched once from the same repository to see the tip of its main branch; that request was entered in the private request log after it was made. The separate reader of the two editions made one dry-run fetch from it, which changed nothing and was not logged before it was made. These three requests went to the code host, not to the dataset. Apart from these, the lead fetched three times from the same repository on 1 December 2026, at 08:11:34, 09:51:49 and 10:10:16 UTC, the first before the allocation was computed; the fetches were made in a clone shared with other work, for that work, to check the repository's current main branch, and requested the repository's code only, not the dataset and no recording. None of these requests named a recording.

The designer also read the page, licence, manifest and storage listing of the second breathing set (10.13026/25q9-y416), and the judge read the page of that set and, through a mistyped address, the page of the share-alike record (10.13026/xfae-vv63). No recording of either was fetched. From this protocol on neither record is fetched at all.

One request by the protocol writer was not logged before it was made: a header-only request for `LICENSE.txt` on 1 December 2026, with no body received. It was entered in the private request log afterwards and is marked there as logged after the fact.

**S1 completion (2 December 2026): stage D1.** Stage D1 ran on 1 December 2026, with seal C0 (commit 7057236) on the public main branch. Its first request was made at 12:22:54 UTC and its last answer arrived at 12:37:48 UTC. `fetch.py` made 199 requests, each logged before and after it was made: one to the public repository for the tip of its main branch; 6 for the pins, that is the licence, the manifest, the subject table and the dataset page, with the licence and the subject table sent by redirect; and 192 for recordings, 96 first requests, each answered by a redirect, and the 96 requests that followed those redirects. It received the 96 count and unit files of the 48 fitting people, 789,114,719 bytes, and each file equalled its SHA-256 in `ALLOCATION.json`. All 98 redirects led to the allowed storage address of section 20, and no request was retried. Before the run, the runner of stage D1 made one git fetch from the public repository, at 12:22:25 UTC, logged before and after; it requested the repository's code only, and the main branch stayed at commit 7057236. No request named a file of a test person, and the private request log holds no request after D1. S1 completion (2 December 2026): the lead fetched twice more from the same repository on 1 December 2026, at 12:20:48 and 13:51:22 UTC, the first while pushing seal C0, just before the merge that became the seal was made, and the second after D1, in a read-only check of the public sites run for other work; both fetches were made in the clone shared with other work, neither is in the private request log, and both requested the repository's code only, not the dataset and no recording. Departure 7 (section 24) counts this track's own requests that were not logged before they were made; like the lead's three earlier fetches, these two were not made as requests of this track, so the count stays at three.

## 5. Data and rights

| Item | Value |
|---|---|
| Dataset | Respiratory dataset from PEEP study with expiratory occlusion, version 1.0.0, PhysioNet, published 10 November 2023 |
| DOI | 10.13026/d767-e709 |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| People | 80 adults, 40 women and 40 men, aged 21 to 58 (median 23), ten per cell |
| Ethics | University of Canterbury Human Research Ethics Committee, HREC 2023/04/LR-PS |
| Files address | `https://physionet.org/files/respiratory-dataset/1.0.0/` |

Pinned files (SHA-256):

| File | SHA-256 | Bytes |
|---|---|---|
| `SHA256SUMS.txt` (329 entries) | `6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319` | 31,949 |
| `subject-info.csv` | `21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8` | 80,700 |
| `LICENSE.txt` | `9a78e7f22742dde9f66ae235ec793ba2212019dc4d0ced75c4da09ced0b35fb2` | 14,842 |
| `README.txt` | `c73e2fed77c6c81857e0d02224df978a9c4e4c6876fea70c7a23872bb6147f54` | |
| `Code/DataCollection_30MAR23.m` | `09e3ce14202255f717701fc598f6efcedb11153c95df86641574db21d638aa51` | |
| `Code/DataConversion_07AUG23.m` | `b42aa266a85a3dfb8c3809768ccb3f06b1179d7b7c5a2e7053aa540e4ae1488d` | |
| `Code/DataProcessing_29AUG23.m` | `d1e66f2aefad4688c4dc69406701dbbbb71749f3ba334f1de7a1178831ecbbb5` | |

The dataset page carries counters that change, so it is not pinned by a hash. It is checked by five texts that must be present: the dataset title, "Version: 1.0.0", "10.13026/d767-e709", "Creative Commons Attribution 4.0 International Public License" and "Anyone can access the files, as long as they conform to the terms of the specified license." On the page as fetched on 1 December 2026, "Version: 1.0.0" stands inside a comment of the page's source text; the visible header reads "Version 1.0.0", without the colon. If PhysioNet changes the page's template, the check can fail on this text alone. The stage then halts before any recording is requested.

**Used.** For each person the count file `PQ_rawData/Subject{n}_raw.csv` (inputs and target) and the unit file `PQ_rawData/Subject{n}.csv` (a check of our conversion): 160 files, each with its hash in `ALLOCATION.json`. From the subject table: the subject number, the cell, and the five size values of section 9.

**Not used and never fetched.** The impedance files (`EIT_rawData/`), the processed files (`Processed_Dataset/`), the figures, the second breathing set (10.13026/25q9-y416, kept unopened for a later outside check) and the share-alike record 10.13026/xfae-vv63.

**Health details.** The subject table holds self-reported health details (asthma, medication, smoking and vaping history). It is not copied into this repository; it stays at PhysioNet under its pin. `ALLOCATION.json` gives each person's role, fold, key and file hashes, and gives the cells as counts only. Results by group are reported for groups. Per-person tables carry the subject number and the scores and do not repeat the person's group beside them. Code that needs a person's cell reads it from the pinned subject table at run time.

**Credit.** The dataset citation and the PhysioNet platform citation that the page asks for are in `NOTICE.md`, with the list of our changes.

## 6. What the two device papers say

Both papers are open access and were read in full on 28 November 2026 from the full text at Europe PMC; the four requests are in the private request log.

- **The 2023 paper** describes the device used for this dataset: Guy, Clifton, Knopp, Holder-Pearson and Chase, "Respiratory pressure and split flow data collection device with rapid occlusion attachment", HardwareX 16, e00489 (doi 10.1016/j.ohx.2023.e00489).
- **The 2022 paper** describes the earlier one-tube device and the two tapes: Guy, Chase and Holder-Pearson, "Respiratory bi-directional pressure and flow data collection device with thoracic and abdominal circumferential monitoring", HardwareX 12, e00354 (doi 10.1016/j.ohx.2022.e00354).

| Point | What the papers say | Rule that applies |
|---|---|---|
| Where the flow meter sits | The 2023 device has two limbs joined by one-way valves into a Y. Each limb holds its own venturi (a tube that narrows from 15 mm to 10 mm) with its own differential pressure sensor. The inspiratory limb's inlet is connected to the CPAP machine's tubing, or left open when no CPAP is used. The expiratory limb's outlet opens to room air through the shutter housing. The third port goes to the filter and the face mask. The paper does not say whether air passes through both limbs at once while the machine holds pressure; the layout permits it. | The target keeps the name "device airflow at the face mask, leak included". Steady flow under mask pressure is measured on fitting people at S1 (section 17, item 9) and named in the limits (section 23). Version 1 forms no flow value limb by limb: the target is the authors' formula of section 8 and nothing else. |
| How good the flow value is | 2023: against a reference flow meter the inspiratory venturi read flow 8.95% high on average (5.95% to 10.20%) and gauge pressure 1.69% low. 2022: the earlier device read flow with a steady offset of 8.6% on average, and the correction for it "is not included in the attached code". | No correction is applied. The target is the device's flow as the authors' formula gives it. Section 23 names this. |
| Sensor zero and noise | 2023 names the differential pressure sensor part (SSCDRRN001PD2A5) and a 5 V supply, and says that the sensor's operating range limits gauge pressure measurements to plus or minus 70 cmH2O. Neither paper gives a zero reading or a noise figure, and neither says in words that a sensor reads its zero when its limb carries no flow. The two offsets in the dataset's processing script (-0.150 and -0.064 cmH2O) come without an account of how they were found. | Correction 5 allows each person's own zero only if the papers confirm that a sensor reads its zero when its limb carries no flow. They do not. The papers name one-way valves between the limbs but give no idle reading, and a valve in the parts list is not taken as that confirmation. The authors' two fixed offsets therefore stand for every person, and the alternative is not used in version 1, whatever stage S1 finds (section 17, item 5). Each person's own zero is a descriptive row (section 16). Noise is measured on fitting people at S1 (item 3). |
| The sampling loop | Neither paper prints the loop of the device's firmware. 2022 says the collection code records "at a frequency of 100 Hz". The dataset's collection script reads one line from the device per pass and stamps it with the host computer's clock. | Only the nominal rate is documented, so correction 2 applies: rows are the time base and each person's rate is measured at S1 (item 1). The firmware lies in the authors' design-file record (10.17632/7mshy2kcf3.3), which is not on this track's list of allowed sources. It was not fetched and is not read in version 1. |
| When the shutter closes | 2023: a camera shutter in a housing on the expiratory limb; open when not powered, closed when powered; closures shorter than 100 ms. Neither the paper nor the dataset page says when or how often it closes. | Closures are found at S1 by a rule fixed on fitting people (item 10). They are flagged, never removed, and errors are reported inside and outside the flag. |
| The tapes | 2022: a fibreglass dressmaker's tape on a spring-loaded barrel with a rotary encoder; 108 mm reads as fully wound; checked at 100 mm steps over 200 to 1,500 mm with a mean error of 0.5 mm (chest) and 0.4 mm (belly). The dataset page says the impedance belt sat around the chest below the chest tape. The 2023 paper says the authors treat a jump above 1 mm in 0.01 s as slippage. | The tape-fault rule of section 10 uses the same 1 mm in one row. |

## 7. Allocation

The rule, as the judge fixed it:

```
SALT   = "interoceptomics|chest-belly-airflow|v1|10.13026/d767-e709|"
         "6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319"
key(n) = lowercase hex SHA-256 of the UTF-8 text  SALT + "|" + n + "|" + h(n)
h(n)   = the SHA-256 the pinned manifest lists for PQ_rawData/Subject{n}_raw.csv
cell   = the "Trial Classification" text of person n in the pinned subject table
```

The subject number n is written in decimal without leading zeros. Person 1 is a fitting person by declaration, because the dataset page plots that person. In each of the eight cells the other people are ordered by ascending key: the first four are test people, the rest are fitting people with fold numbers 1 to 6 in that order. Person 1 is fold 1 of its cell.

`allocate.py` reads only the pinned manifest and the pinned subject table, has a self-test on invented tables, and refuses to overwrite its output. It was run once. Its opening comment calls the rule "protocol section 3"; the rule is this section. The script is kept byte for byte as it was run, because its SHA-256 is given below.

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
| Each cell | 10 people: 4 test, 6 fitting; each fold holds one person from each cell |
| `ALLOCATION.json` SHA-256 | `046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65` |
| `allocate.py` SHA-256 | `1b7414895abe216f194bfd95aae51bbeac2d17f6d212fee299b1c8da73a4fb87` |

Anybody can check the result: `python3 -I fetch.py --stage pins` obtains the subject table, and `python3 -I allocate.py --check --subject-table PATH` recomputes the order and compares it byte for byte. A separate reviewer recomputes it with code of their own before C0 is pushed.

People weigh equally everywhere. Person 69 is used like everybody else. Persons 43 and 44 get no special rule; the rule of 15,000 common rows (section 10) applies to everyone.

## 8. Reading a recording

Nobody has seen a recording, so the reading rules are written from the authors' scripts and are firm about what happens when a file differs.

1. **Columns.** Both files have eight columns, read by position: time stamp (s), gauge pressure, inspiratory-limb differential pressure, expiratory-limb differential pressure, chest tape, belly tape, chest depth, chest width. The last two hold a value in the first row only and are not used after it. If the first line does not parse as numbers it is taken as the header and skipped. Any later line whose first six fields are not numbers makes the file unreadable: the person is excluded and listed.
2. **Cut (correction 1).** The collection script reserves 120,000 rows and leaves unfilled rows with a negative time stamp. A recording is cut before the first row with a negative time stamp, before any other rule is applied. `T` is the last row kept.
3. **Time base (correction 2).** Rows are the time base. A person's rate is the number of rows minus one, divided by the time stamp of the last row minus that of the first. Section 17, item 1 says how the measured rates are used.
4. **Pressures.** Pressure in cmH2O = (count - 8,192) x 0.010727990391484985. This is the authors' constant: a 14-bit converter, a sensor range of -1 to +1 psi spread over 10% to 90% of the counts, and 70.306957829636 cmH2O per psi.
5. **Limb pressure drops.** `a(r)` = inspiratory-limb pressure + 0.150 cmH2O and `b(r)` = expiratory-limb pressure + 0.064 cmH2O. These are the authors' two fixed offsets, subtracted (-0.150 and -0.064 cmH2O; in counts, idle readings of 8,178.02 and 8,186.03).
6. **Flow.** With `D(r) = b(r) - a(r)`: `F(r) = +K x sqrt(-D)` if D is below zero, otherwise `F(r) = -K x sqrt(D)`. K = 1.0761052198330656 L/s per square root of cmH2O, from the authors' discharge coefficient 0.97, air density 1.225 kg/m3, a bore of 15 mm narrowing to 10 mm, and 98.0665 Pa per cmH2O. Breathing in is positive. Near zero flow one count of pressure is 0.11 L/s.
7. **Tape length.** With `t = counts / 4096` (turns of the barrel): `L = 108 + 2 x pi x (22 x t - 0.075 x t^2)` mm. This is the spiral formula. The authors' own formula holds the barrel radius fixed within a turn (`r = 22 - 0.15 x floor(t)` mm, `L = 108 + 2 x pi x r x t`), which jumps at each full turn; the spiral formula is the same radius law without the jump. One count is about 0.034 mm.
8. **Scored span (correction 3).** Issue rows run from row 9,000 to one end row E, the same for everybody. E is fixed at C1 from the fitting people's gauge pressure (section 17, item 4). It is never above 100,000. S1 fill-in: E = 100,000, so the issue rows are rows 9,000 to 100,000. Neither E nor any other reading rule uses a tape or a model output.

The dataset page gives this schedule: 60 s without CPAP, 30 s to connect the machine, pressure steps of 0.5 cmH2O held for 30 s with 20 s between them, 30 s to disconnect, and a closing 60 s without CPAP. The abstract says the steps run from 4 to 12 cmH2O and the methods say 4 to 20; the collection script and the nominal length fit 4 to 12 (17 steps, ending near 920 s, the closing period near 940 to 1,000 s). The highest step present is reported at S1 (item 9). The pressure always rises in the same order.

## 9. Estimates, inputs and target

One estimate is made at every issue row i. Every input uses rows up to and including i and nothing later.

**Tape steps.** `sC(i, k) = C(i - 4k) - C(i - 4k - 4)` and the same for the belly, for k = 0, 1, 2 and so on: the change of each tape over 4 rows (0.04 s), going back in time. The linear arm and the small network use 50 steps of each tape (200 rows, 2.0 s). The sequence network uses 125 steps of each tape (500 rows, 5.0 s).

**Level block (4 values).** For each tape: its length at row i minus its mean over rows i-2,999 to i (30 s), and its highest minus its lowest length over those rows.

**Size block (7 values).** The chest tape's mean length over rows 1 to 500, the belly tape's mean length over rows 1 to 500, height (cm), weight (kg), sex (0 for a woman, 1 for a man), chest depth (cm) and chest width (cm). The last five come from the pinned subject table. Its two chest columns are headed "[mm]" but hold centimetres, as the collection script's own comment says. A missing or non-numeric value is replaced by the mean over the people of the fit, and the person is listed.

**Never an input.** Gauge pressure, any flow value, any differential pressure, age, cell, group, and anything from the health history.

**Target (correction 6).** `y(i)` = the mean of F over rows i-19 to i (20 rows, 0.2 s) minus the mean of F over rows i-5,999 to i (6,000 rows, 60 s), in L/s, breathing in positive. This form, flow relative to its own running mean, is the primary form for every person; no rule switches it. The running mean is taken over the target-valid rows of its window (section 10).

**Raw form.** The mean of F over rows i-19 to i without the running mean taken away. It is reported beside the primary form and carries no verdict.

**Later windows.** Target windows that end 20, 50 and 100 rows after the issue row (0.2, 0.5 and 1.0 s) are descriptive (section 16). S1 completion (2 December 2026): for the window that ends h rows after the issue row (h = 20, 50 or 100), the target of issue row i is y(i + h), the primary target computed at row i + h. Row i is fitted and scored for that window if it is a common row (section 10), row i + h is not after T, and common-row rules 1 and 2 also hold at row i + h: rows i+h-19 to i+h are all target-valid, and rows i+h-5,999 to i+h hold no split and at least 3,000 target-valid rows. Row i has to be a common row because all fitting and scoring uses common rows only (section 2); rules 3 and 4 are not checked again at row i + h, because they concern the inputs, which stay at row i. The people are those with at least 15,000 common rows. For each window one set of these rows serves R0, R1 and A1, in fitting and in scoring, and in the fits each row weighs 1 over its person's number of these rows (section 12).

**If the rates differ (correction 2).** If section 17, item 1 finds that the fitting people's rates are not all within 2% of their median, every tape step is divided by the time it spans (the person's own row period measured on rows 1 to 6,000, times the number of rows), giving mm per second. The level block and the target do not change. S1 fill-in: every fitting person's rate lies within 2% of the median, 100.02 rows per second, so tape steps are not divided.

An estimate is computed wherever its history exists. The quality rules choose which rows are fitted and scored. They never change an estimate.

## 10. Quality rules

The rules read counts and time stamps only. None reads a model output, and no rule that makes the target invalid reads a tape. Common-row rules 3 and 4 read the tapes alone; they decide which issue rows are fitted and scored, never which rows are target-valid.

**Before a person is used.**

- Each file's SHA-256 equals its value in `ALLOCATION.json`.
- **Counts agree with the unit file.** Pressures rebuilt from the count file equal the unit file's within 0.0001 cmH2O on at least 99.9% of rows. For consecutive rows in the same turn of the barrel, the unit file's tape step equals `2 x pi x (22 - 0.15 x floor(t)) x (change in counts) / 4096` within 0.001 mm on at least 99.9% of such rows. A person who fails is excluded as "source mismatch". The two tolerances are fixed here and are not S1 numbers.

**Marks on rows.**

- **Split.** A split lies between two rows whose time stamps differ by more than G = 0.1 s or go backwards (G is confirmed at S1, item 2). No window may span a split. S1 fill-in: G = 0.1 s is confirmed.
- **Rail.** A row is at a rail if any of its three pressure counts is at or below 1,638 or at or above 14,746 (10% and 90% of the 16,384 counts).
- **Device not breathed through.** A row is marked if it lies in a window of 1,501 consecutive rows (more than 15 s) in which the gauge count and both differential counts each stay inside their noise band. The bands are fixed on fitting people at S1 (item 3). S1 fill-in: the bands are 60 counts for the gauge, 12 for the inspiratory and 15 for the expiratory differential pressure. This mark looks ahead: whether a row is marked can depend on the three pressure counts of up to 1,500 later rows. It reads no tape. It decides which rows are fitted and scored and which rows enter the target's running mean (section 9), and it never changes an input or an estimate. The causality test of section 14 covers inputs and outputs, not marks.
- **Target-valid row.** A row that is neither at a rail nor marked "device not breathed through".
- **Tape fault.** A row at which either tape changes by more than 1 mm from the row before. Its fault zone is that row and the next 100 rows (1 s).

**Common rows (graft 2, correction 15).** An issue row i is a common row if all of these hold:

1. Rows i-19 to i are all target-valid.
2. Rows i-5,999 to i hold no split, and at least 3,000 of them are target-valid.
3. Rows i-3,399 to i hold no row of a fault zone.
4. Each tape's highest minus lowest length is at least 1 mm over rows i-2,999 to i, and also over rows i-3,399 to i-400 (the 1 mm is confirmed at S1, item 6). S1 fill-in: 1 mm is confirmed.

Rules 3 and 4 reach back 3,400 rows because the level block looks back 30 s and the stale twin looks 4.0 s further. One set of common rows serves every arm, both verdicts and every twin, so each verdict is scored on rows that are valid for all of its arms. This is stricter than a set per verdict.

**People.** A person needs at least 15,000 common rows (600 s at the nominal rate) to be fitted or scored. A verdict needs at least 26 of the 32 test people; with fewer it is "not assessable".

**Flags, not exclusions.** Shutter closures and gross movement are flagged by the rules of section 17, items 10 and 11. Flagged rows stay in every score, and errors are also reported inside and outside each flag. S1 fill-in: the shutter flag uses R = 6.625 cmH2O and flags no row of any fitting person; the movement flag uses changes over 100 rows of 4.80 mm (chest) and 4.73 mm (belly).

**The chest depth and width in the count file's first row** are compared with the subject table at S1 and differences are listed. The subject table is the source.

## 11. Arms

| Arm | What it is | Role |
|---|---|---|
| R0 | Always 0 L/s. | Floor. |
| R1 | Two fixed gains: `gC x (C(i) - C(i-20)) + gB x (B(i) - B(i-20))`, in L/s per mm of change over 20 rows; no offset. | Baseline of V1. |
| R1d | R1 with one delay shared by both tapes: the change is taken between rows i-D-20 and i-D, with D from 0 to 25 rows chosen in the folds. | Descriptive. |
| A1 | Linear model with a ridge penalty on the 100 tape steps of the last 2.0 s. | Candidate. |
| A2 | Small network: two hidden layers of 64 units on the tape steps of the last 2.0 s (or 1.0 s), the level block and the size block; 111 inputs and 11,393 weights with 2.0 s. | Candidate. |
| A3 | Sequence network: five causal one-dimensional convolutions (kernel 5, dilations 1, 2, 4, 8 and 16, 16 channels) over the 125 tape steps of the last 5.0 s, joined at the end with the level and size blocks; 5,825 weights. | Candidate. |
| M* | The candidate chosen in section 13. | Carries V1 and V2. |
| U1 | The rule calibrated on the person: two gains and an offset fitted on the person's own rows 1 to 6,000, which lie before any mask pressure. | Descriptive. It needs device airflow recorded from that person, so it is not available for a person never measured. |
| C-stale | M* refitted with every tape input 4.0 s older: tape steps and level block are computed at row i-400. The size block and the target stay. | Comparator of V2. |
| C-swap | The frozen M* fed the complete input of another test person (tape steps, and the level and size blocks where M* uses them): the next one in key order in the same cell, wrapping round. | Descriptive; flagged as "schedule leak" if it beats R0. |
| C-nosize | M* refitted without the size block. | Descriptive (correction 7). |
| chest-only, belly-only | M* refitted with one tape: the other tape's steps, level values and mean length are removed. | Descriptive. |

Details that complete the table:

- **R1 and R1d** are fitted by least squares on the fitting people's common rows, each row weighted by 1 over its person's number of common rows.
- **R1d** shows whether an older tape change lowers the error of two fixed gains, and so how much of a fitted model's advantage over R1 one shared delay could give (correction 8).
- **A1** has an offset that is not penalised.
- **A2 and A3** use the ReLU non-linearity. A3 uses no padding, so its last output sees exactly 125 steps; that output (16 values) is joined with the 11 level and size values, then a layer of 16 units, then one output. The networks give the target in L/s directly.
- **U1** is fitted on the person's issue rows 24, 28 and so on up to 6,000, against the raw 20-row mean flow, using rows that are target-valid, free of fault zones and of splits within the last 20 rows. With fewer than 500 such rows U1 is "not available" for the person. Its estimate of the primary target uses the two gains only; its estimate of the raw form uses the gains and the offset.
- **C-swap** is scored against the person's own target on rows that are common rows for both people.
- **C-nosize** does not apply if M* is A1, which has no size block.

## 12. Fitting

- **People weigh equally.** In the closed-form fits each row has weight 1 over its person's number of common rows. In the network fits a batch draws a person at random with equal chance among the people of the fit, then one of that person's common rows with equal chance, with replacement; the loss is the plain mean of the absolute error over the batch.
- **Loss.** R1, R1d, U1 and A1 minimise squared error. A2 and A3 minimise absolute error.
- **Scaling of inputs.** Tape steps are divided by one standard deviation per tape after one mean per tape is taken away, the same pair for every step back. Each level and size value has its own mean and standard deviation. All of these are person-weighted and come from the people of the fit: 40 in a fold fit, 48 in a final fit.
- **A1.** The fit minimises the person-weighted mean squared error (the mean over people of each person's mean squared error on common rows) plus the penalty `k x v x (sum of squared weights)`, with v the mean person-weighted variance of the scaled inputs and k one of 0.1, 1, 10, 100, 1000, chosen by the folds (section 13).
- **A2.** AdamW with learning rate 0.001 and weight decay 0.0001; the library's one-cycle schedule with a top rate of 0.001 over all updates and its other settings as the pinned version ships them; batch 1,024; 20,000 updates. Two settings are compared in the folds: 25 or 50 tape steps (1.0 s or 2.0 s). The lower fold error wins; a tie goes to 25.
- **A3.** The same optimiser and schedule; batch 256; 10,000 updates; one setting.
- **No early stopping.** Every fit runs its full number of updates.
- **Seeds.** 20261128, 20261129, 20261130. The library's seed is set before a model is built, and a generator with the same seed draws the batches. A fold fit uses 20261128. A final fit is made three times, once per seed, and the arm's estimate is the mean of the three outputs.
- **Twins** use the settings, updates and seeds of M* (for A1, the same k).
- **Budget.** At most 36 network fits: 12 fold fits of A2, 6 of A3, 6 final fits, and up to 12 twin fits (four twins, three seeds each). Nothing else is tuned.
- **Export.** Final weights are written as NumPy arrays. Scoring uses a forward pass in NumPy alone, checked against the library within 0.00001 L/s before the freeze.

## 13. Model choice inside the fitting people

All choices are made inside the 48 fitting people, with the six folds of `ALLOCATION.json`: fit on five folds, estimate the sixth, and take each person's mean absolute error on their common rows. The fold error of an arm is the mean of these per-person errors.

1. A1's k, A2's history setting and R1d's delay D are each chosen by lowest fold error. A tie means fold errors that are equal as computed, in 64-bit floating point. A tie goes to the larger k, to 25 tape steps and to the smaller D.
2. M* is the simplest candidate, in the order A1, A2, A3, whose fold error is at most 1.01 times the lowest fold error among the three.
3. Final models of every arm are then fitted on all 48 fitting people.

Fold tables are published. Fold errors are labelled as fold errors on fitting people. They are not test results.

## 14. Gates before the freeze

Each gate is run on fitting people. If one fails, the test people stay unopened.

- **Causality test.** For each fitting person, 200 issue rows are drawn from the person's common rows with `numpy.random.default_rng([20261128, subject number])`. For each drawn row the recording is changed in two ways: every later row is replaced by noise, and every later row is cut off. The noise is a whole number from 0 to 16,383, drawn with equal chance for each of the six count columns of each later row by `numpy.random.default_rng([20261128, subject number, issue row])`; the time stamps are kept. Inputs must not change by more than 0.000000001 in their own units, and outputs by not more than 0.000001 L/s, for every arm. The test is repeated on the test people at stage S3, before any error is computed. S1 completion (2 December 2026): the 200 rows are drawn without replacement, as `numpy.random.default_rng([20261128, subject number]).choice(the person's common rows in ascending order, size=200, replace=False)`; a person with fewer than 200 common rows has every common row tested. A count file holds a time stamp and five count columns, so "each of the six count columns" is read as follows: the noise of the later rows is `numpy.random.default_rng([20261128, subject number, issue row]).integers(0, 16384, size=(number of later rows, 6))`, six numbers per row drawn in one call; the first number of each row, in the time stamp's column, is not used, because the time stamps are kept, and the other five replace the gauge, inspiratory, expiratory, chest and belly counts, in that order.
- **Sensitivity gate (graft 3).** R1, estimated by the folds, and U1 must each have lower error than R0 on the primary target in at least 40 of the 48 fitting people. A fitting person who is excluded, or for whom U1 is not available, counts as not beating R0. If the gate fails, the pipeline is at fault, not the question. S1 completion (2 December 2026): only 41 of the 48 fitting people have at least 15,000 common rows (section 17, item 7) and the other 7 count as not beating R0, so R1 and U1 must each beat R0 in at least 40 of those 41; the margin is small, and the rule stays as written.
- **Expected half-width (graft 4, correction 10).** The freeze records, for each verdict, the half-width its 95% interval is expected to have: `1.96 x s / sqrt(32)`, with s the standard deviation over fitting people of `d` (section 15). For V1, d comes from the fold estimates of M* and R1. For V2 it comes from the final M* and the final C-stale on the fitting people and is labelled in-sample. If an expected half-width is above the verdict's threshold, the freeze says in advance that this verdict is unlikely to separate its threshold from no difference.
- **Detectable effect.** For V1 the smallest mean effect detectable with 80% power is taken as `0.545 x s`, and the freeze records it. If it is above 0.20 the track returns to the lead. S1 completion (2 December 2026): in the expected half-width and in the detectable effect, s is the sample standard deviation of the fitting people's values of d: the sum of their squared differences from their mean is divided by n - 1, n being the number of those values, before the square root is taken.
- **Fit time.** Section 21 gives the measured time of one fit of each arm on invented arrays. One A3 fit took about 20 s, against the limit of 240 s in section 19. The judge's outer limit of 1,200 s for one A3 fit is kept by that rule, because no fit runs past 240 s. The times are measured again with the real pipeline at S1 (item 12). S1 fill-in: with the real pipeline, one A2 fit took 16.1 s and one A3 fit 21.4 s; both are under their limits, so the updates stay at 20,000 and 10,000.
- **The freeze also holds** M* and every chosen setting (section 13), and the Simple sentence for each possible outcome of each verdict, written by the writer of the Simple edition from the meanings in section 15.

## 15. Scoring, statistics and verdicts

**Error.** `E(a, p)` is the mean absolute error of arm a for person p over that person's common rows, against the primary target, in L/s.

**Effect.** For arm a against arm b: `d(p) = 1 - E(a, p) / E(b, p)`. The statistic is the mean of d(p) over the assessable test people, reported with the count of people whose d(p) is above zero.

**Order of people.** Cells in the order `ALLOCATION.json` lists them; inside a cell, ascending subject number.

**Interval (correction 16).** A paired bootstrap that resamples people inside each of the eight cells. `U = numpy.random.default_rng(20261128).random((10000, 8, 4))`. In resample b, cell c with m assessable people draws the people at positions `floor(U[b, c, j] x m)` for j = 0 to m-1. The statistic is the mean over all people drawn. The interval runs from the 2.5th to the 97.5th percentile of the 10,000 values, computed by `numpy.percentile` with its default linear method. The same U serves every comparison. A cell with no assessable person adds nothing, and the write-up says so.

**p-value.** A two-sided sign-flip test. `S = numpy.random.default_rng(20261129).integers(0, 2, size=(100000, 32)) x 2 - 1`, one column per test person in the order above; the column of a person who is not assessable is dropped. `p = (1 + the number of rows of S for which |mean(S x d)| is at or above |mean(d)|) / 100,001`. The same S serves both tests.

**Two tests.** Holm's correction over V1 and V2 at family level 0.05: the smaller p is doubled; the larger becomes the larger of itself and the doubled smaller; both are capped at 1.

**Labels.** The rules are tried in this order, with T the verdict's threshold (0.10 for V1, 0.30 for V2):

1. **Supported:** mean d at or above T, adjusted p below 0.05, and d(p) above zero in at least 22 of 32 people (with fewer assessable people, two thirds of them, rounded up).
2. **Harmed:** mean d at or below -T and adjusted p below 0.05.
3. **Practically no change:** both ends of the 95% interval lie strictly inside -T to +T: the lower end is above -T and the upper end is below +T.
4. **Inconclusive:** anything else.

With fewer than 26 assessable test people the label is "not assessable".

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

There is one scoring run. `results.json` is written once and is never re-issued. Scoring is replayed independently before the results are written up.

## 16. Descriptive results

These carry intervals from the same resampling and no label.

- The error in L/s of every arm of section 11.
- The share of the gap between R1 and U1 that M* closes: `(E(R1) - E(M*)) / (E(R1) - E(U1))`, from the mean errors over people; "not defined" if U1 is not better than R1.
- Errors by pressure step. The step of an issue row is the median gauge pressure over the 500 rows ending at it: below 2.0 cmH2O is "no mask pressure", otherwise the nearest 0.5 cmH2O.
- Errors inside and outside the shutter flag and the movement flag.
- Errors by sex and by group, as group means only. No per-person value is placed beside a group.
- The raw target form: R0, R1, A1 and U1 refitted in closed form; the frozen M* scored without a refit and labelled so.
- Each person's own sensor zero (correction 5): the same four closed-form arms on a target in which each differential sensor's zero is the person's most frequent count in rows 1 to 6,000.
- The horizon ladder: R0, R1 and A1 refitted in closed form for target windows ending 20, 50 and 100 rows after the issue row. These rows are forecasts and are called so. No network is fitted for them. S1 completion (2 December 2026): section 9 sets the rows that are fitted and scored for each window.
- R1d, C-swap, C-nosize, chest-only and belly-only.
- The facts measured at S1 (section 17) and the count of rows each quality rule removes.

A method tried after a test result has been seen is a new method and is labelled exploratory (graft 6).

## 17. Numbers left for stage S1

Each number below is set on the 48 fitting people only, by the rule beside it, and is frozen at C1. S1 may fill in these numbers and nothing else. The per-person values are published with the C1 seal under the dataset's subject numbers, without groups. Where a rule has a guard and the guard trips, the track returns to the lead before C1.

| # | Number | Rule that sets it | Guard |
|---|---|---|---|
| 1 | Each person's last row T and rate; the fitting median rate; the measured duration of 4, 20, 100, 200, 400, 500, 3,000 and 6,000 rows | Rate = (T - 1) / (last time stamp - first time stamp). If every fitting person's rate is within 2% of the fitting median, rows are used as they are. If not, tape steps are divided by the person's own row period measured on rows 1 to 6,000 (section 9). Durations in the write-up are the measured ones. | A rate "changes inside a recording" if any full block of 6,000 consecutive rows has a rate more than 2% from the recording's overall rate. More than 4 of 48 such people: return to the lead. |
| 2 | Time-stamp gap G that splits a recording | 0.1 s. | Confirmed if splits remove at most 2% of issue rows (9,000 to E) in the median fitting person. |
| 3 | Noise of the three pressure counts, and the three noise bands | For each series and person: the standard deviation of row-to-row count differences over rows 1 to 6,000, divided by the square root of 2. The noise n is the median over people. The band is the larger of 2 counts and 8 x n rounded up to a whole count. A row is "device not breathed through" if it lies in 1,501 consecutive rows in which each series' highest minus lowest count is within its band. | The rule marks more than 5% of rows 9,000 to E in the median fitting person. |
| 4 | End row E | For each person: L = the last row at which the median gauge pressure over the 500 rows ending there is above 2.0 cmH2O; Z = the first row of the last "device not breathed through" run of the cut recording, if that run starts after L, otherwise T. E = the smallest Z over fitting people, rounded down to a thousand, and at most 100,000. A person with no row above 2.0 cmH2O is listed and left out of this rule. | E below 80,000. |
| 5 | Sensor-zero facts | For each differential sensor: the share of fitting people whose most frequent count in rows 1 to 6,000 is more than one count from the authors' idle reading (8,178.02 and 8,186.03). | None. Correction 5 would switch to each person's own zero if either share were above one quarter and the device papers confirmed the idle-limb zero. The papers do not confirm it (section 6), so the authors' offsets stand whatever the shares are, and the alternative is not used in version 1. The shares are reported. |
| 6 | Smallest tape range that counts as moving | 1 mm over 3,000 rows. | Confirmed if this rule removes at most 2% of issue rows in the median fitting person. |
| 7 | Tape faults per person; the number of fitting people with at least 15,000 common rows | Counted with the rules of section 10. | Fewer than 40 of 48 fitting people. |
| 8 | Noise of the target with nobody breathing | For each person: the standard deviation of the raw 20-row mean flow over rows marked "device not breathed through" anywhere in the cut recording. The number is the median over people who have at least 1,500 such rows. | Above 0.05 L/s; or fewer than 24 people have such rows, in which case it is reported as not measurable. |
| 9 | Steady flow under mask pressure; the highest pressure step present | For each pressure step: the mean raw flow and each limb's mean pressure drop, as the median over people. | None; descriptive. |
| 10 | Shutter flag | A candidate row r has `F(r-10)` at or below -0.3 L/s and `F(r)` within 0.1115 L/s of zero. Its pressure rise is `P(r) - P(r-10)`. The rises of all candidates form a histogram with bins of 0.25 cmH2O from 0 to 10, each person weighing equally. R is the middle of the widest run of empty bins that starts above 0.5 cmH2O and is at least 1 cmH2O wide. A closure starts at a candidate row whose rise is at or above R. The flag covers that row and the next 100. | No such run: R = 1.0 cmH2O and the flag is reported as uncertain. Flags cover more than 10% of scored rows in the median fitting person: the flag is dropped and the write-up says so. Neither returns to the lead; a flag never removes a row. |
| 11 | Movement flag | For each tape: the median over fitting people of each person's 99th percentile of the absolute change over 100 rows, on issue rows 9,000 to E. A row is flagged if either tape exceeded its value at any issue row in the last 500 rows. | None; descriptive. |
| 12 | Time of one fit of each arm with the real pipeline and the measured E | Wall-clock seconds on CPUs 8 to 15 with 8 threads. | The slow-fit rule of section 19: a fit above 120 s (A2) or 240 s (A3) is stopped and the arm's updates are halved once; if a fit is still over, the arm leaves the candidates. The number of updates is then set by this rule and frozen at C1. The estimates of section 19 do not change. |

**S1 fill-in: values set on the 48 fitting people.** Set on 1 December 2026 by the rules above. Every file was readable and every person passed the check of counts against the unit file. Per-person values are in `PROTOCOL.json` under `s1_numbers`.

| # | Value set at S1 | Guard |
|---|---|---|
| 1 | Median rate 100.02 rows per second (range 99.07 to 100.03). Every rate lies within 2% of the median, so rows are used as they are and tape steps are not divided. No rate changes inside a recording: the largest difference between a full block's rate and its recording's rate is 1.0%. Measured durations: 4 rows 0.0400 s, 20 rows 0.2000 s, 100 rows 0.9998 s, 200 rows 1.9995 s, 400 rows 3.999 s, 500 rows 4.999 s, 3,000 rows 29.99 s, 6,000 rows 59.99 s. The recordings of persons 2, 33, 42, 72 and 77 end with a single row written about 10 s after the row before it; that row is at a rail and belongs to no full block. S1 completion (2 December 2026): the guard's "full block of 6,000 consecutive rows" is read as the fixed blocks of rows 1 to 6,000, 6,001 to 12,000 and so on, the reading that the separate reviewer of S1 accepted. | Not tripped (0 of 48). |
| 2 | G = 0.1 s. In the median fitting person splits remove 0% of issue rows; 10 people have one or two splits. | Confirmed. |
| 3 | Noise: 7.46 counts (gauge), 1.40 (inspiratory), 1.83 (expiratory). Bands: 60, 12 and 15 counts. The mark covers 0% of rows 9,000 to E in the median fitting person. | Not tripped. |
| 4 | E = 100,000. The smallest Z is 101,064 (person 69); nobody is left out. | Not tripped. |
| 5 | Share more than one count from the idle reading: 0.50 for the inspiratory sensor (24 of 48), 1.00 for the expiratory sensor (48 of 48). The authors' offsets stand. | None. |
| 6 | 1 mm over 3,000 rows. The rule removes 0% of issue rows in the median fitting person. | Confirmed. |
| 7 | 41 of 48 fitting people have at least 15,000 common rows. Persons 31, 33, 37, 43, 44, 47 and 53 have fewer; 43 and 44 have none, because common-row rule 4 removes all their issue rows. Median tape faults per person: 1. | Not tripped (41). |
| 8 | 0.041 L/s, the median over the 42 people with at least 1,500 marked rows. | Not tripped. |
| 9 | Highest step present: 8.0 cmH2O (4 people); the median person's highest step is 7.0 cmH2O. The medians over people for each step are in the table below; each person's means are over rows 500 to T, each row taking the step of section 16. | None. |
| 10 | R = 6.625 cmH2O, the middle of the run of empty bins from 3.25 to 10 cmH2O. No candidate rise exceeds 3.19 cmH2O, so the flag covers no row of any fitting person. Not uncertain, not dropped. S1 completion (2 December 2026): the rule expects two groups of rises if the shutter closed, and it found one, so it cannot show whether shutter closures happened; it does not show that none happened. | Neither applies. |
| 11 | 4.80 mm (chest) and 4.73 mm (belly) per 100 rows. | None. |
| 12 | One fit of each arm on the 41 fitting people with at least 15,000 common rows, at E = 100,000, on a machine shared with other work: R1 0.02 s; R1d, 26 delays, 0.39 s; U1, 48 people, 0.09 s; A1, five penalties, 3.5 s; A2 16.1 s; A3 21.4 s. The updates stay at 20,000 (A2) and 10,000 (A3). S1 completion (2 December 2026): the fits were timed twice, and both runs are reported. The first run was made before each network batch was stored in one contiguous block of memory (the same arithmetic, slower convolutions) and while other work also ran on CPUs 8 to 15; its times were R1 0.02 s, R1d 0.38 s, U1 0.06 s, A1 4.8 s, A2 109.7 s, near the limit of 120 s, and A3 157.1 s. The second run gave the times above, and the slow-fit rule was applied to it; it started only after three consecutive samples of 10 s had each found CPUs 8 to 15 below 15% busy on average, with a wait of at most 60 minutes. Both runs are under the limits, so the updates are the same whichever run is used, and the slow-fit rule stays as written. Stage S2 runs with CPUs 8 to 15 kept free of other work. | Neither limit passed. |

Item 9: medians over people for each pressure step (a and b are the limb pressure drops of section 8).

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

A rule that has to change between C0 and C1 makes a new protocol version, which a separate reviewer admits again while the test people stay unopened.

## 18. Stages and seals

| Stage or seal | What happens | What it opens |
|---|---|---|
| **C0 seal** | The allocation rule, `allocate.py`, the pins, `ALLOCATION.json`, this protocol with every fixed choice and the S1 rules (both editions and the machine-readable form), and the refusing downloader are on the public main branch. A separate reviewer has admitted the protocol and recomputed the allocation. | The 96 files of the fitting people. |
| D1 | The 48 fitting people's count and unit files are fetched. | |
| S1 | Facts on fitting people (section 17); the numbers are filled in; pipeline code and its tests on invented data are written; fit times are measured; a separate reviewer admits. | |
| **C1 seal** | The protocol with the S1 numbers, re-issued in both editions and in its machine-readable form. | Fitting. |
| S2 | Folds, the choice of M*, final fits, twin fits, the gates of section 14. | |
| **C2 seal (freeze)** | `FREEZE.json`: the SHA-256 of the allocation and of the protocol's two governing files (`PROTOCOL.md`, `PROTOCOL.json`) as they stand at the freeze; hashes of the code, weights, fold tables and environment; M* and every chosen setting; the expected half-widths and the detectable effect for V1; the Simple sentence for each outcome. A separate reviewer checks the freeze. | The 64 files of the test people. |
| D2 | The 32 test people's files are fetched, only once the freeze commit is on the public main branch. | |
| S3 | The quality report on the test people from the frozen rules, completed and hashed before any estimate is computed; the causality test; the estimates of every arm. | |
| **C3 seal** | The quality report and the score lock (hashes of the estimates, the common-row tables and the report), before any error is computed. | Scoring. |
| S4 | One scoring run; `results.json`; Technical and Simple editions of the results; an independent replay of the scoring; a separate reader for each text. | |
| **C4 seal** | Results. | |

The lead pushes each seal. Any change after C1 is a numbered deviation with its reason and time, listed in `DEVIATIONS.md` in this folder. A method changed after a test result has been seen is labelled exploratory.

## 19. Stop rules and deviations

| If | Then |
|---|---|
| The licence, the manifest, the subject table or one of the page texts differs from its pin at a download | The stage stops and the difference is reported. |
| Counts and unit files disagree in 5 or more of the 48 fitting people | Stop before C1. |
| A guard of section 17 trips (items 1, 2, 3, 4, 6, 7, 8) | Return to the lead before C1. |
| The sensitivity gate fails | The pipeline is at fault; test people stay unopened; return to the lead. |
| The detectable effect for V1 is above 20% | Return to the lead; test people stay unopened. |
| The causality test fails | Before D2: the code is corrected and the freeze is made again. After D2: a numbered deviation, and the results are labelled. |
| A fit runs more than twice its estimate (estimates: 60 s for one A2 fit, 120 s for one A3 fit; so above 120 s or 240 s), whether it is timed at S1 (section 17, item 12) or run at S2 | We stop our own process. The updates of that arm are halved once, for every fit of the arm (A2 to 10,000, A3 to 5,000). If a fit is still over, the arm leaves the candidates. At S1 the change is written into the protocol re-issued at C1; at S2 it is a numbered deviation. All of this happens before the freeze. This one rule also keeps the judge's outer limit of 1,200 s for one A3 fit, because no fit runs past 240 s. |
| Fewer than 26 test people are assessable | The verdicts are "not assessable". |
| A download returns status 429 or a 5xx status | One retry after 60 s, then halt and report. |
| A download answers with a redirect that section 20 does not allow | Halt and report. Nothing is followed. |
| Somebody views a test person's data before the freeze is public | That person is dropped and the event is recorded. |
| C-swap beats R0 (the lower end of the 95% interval of mean d against R0 is above zero) | The write-up flags "schedule leak" beside every result. |

## 20. Downloads

`fetch.py` is the only route to the dataset's files. It uses the standard library only and has three stages.

| Stage | Files | Opens when |
|---|---|---|
| `pins` | Licence, manifest, subject table, dataset page (no recording) | Always. |
| `D1` | Count and unit files of the 48 fitting people: 96 files, 789,114,719 bytes | `ALLOCATION.json`, `PROTOCOL.md`, `PROTOCOL.json` and `fetch.py`, each byte for byte as in this folder, are on the public main branch. |
| `D2` | The same files of the 32 test people: 64 files, 530,384,910 bytes | In addition, `FREEZE.json` is in this folder, is byte for byte on the public main branch, and names this allocation and the SHA-256 of `PROTOCOL.md` and of `PROTOCOL.json` as in this folder. |

- The list of files comes from `ALLOCATION.json` and from nowhere else (graft 5). A file of a test person is refused while the D2 gate is closed. No other file of the dataset can be requested through the script.
- `FREEZE.json` must hold `"schema": "interoceptomics-freeze/1"`, `"study": "chest-belly-airflow"`, `"allocation_sha256"` equal to the SHA-256 of `ALLOCATION.json`, and `"protocol_md_sha256"` and `"protocol_json_sha256"` equal to the SHA-256 of `PROTOCOL.md` and of `PROTOCOL.json` in this folder. So the test people's files open only for the protocol the freeze was made under.
- A real run asks the public repository for the tip of its main branch. A dry run (`--dry-run`) makes no request and judges the gate from the local copy of that branch. Before C0 is public the dry run prints "REFUSED: stage D1 is closed" and makes no request.
- One request at a time, at least 2.5 s between requests, a declared user agent, no archive download. On status 429 or 5xx there is one retry after 60 s, then a halt.
- **Redirects.** PhysioNet answers some file addresses with a redirect to its open storage host. The script follows one redirect per file, and only when the `Location` header equals exactly `https://physionet-open.s3.amazonaws.com/respiratory-dataset/1.0.0/` followed by the same relative file name. Any other `Location`, a redirect without one, a second redirect, or a redirect of the dataset page halts the stage. A redirect can therefore lead only to the file that was asked for, never to another person's file. The request to the storage host has its own two log lines and waits its 2.5 s like every other request. The SHA-256 check is the same whichever host sent the file, and the receipt names the address that sent it.
- On 1 December 2026 the `pins` stage ran twice with this rule, once by the protocol writer and once by the separate reviewer, with six requests each time. Both times PhysioNet answered the licence and the subject table with a redirect (status 302) to the storage address and sent the manifest and the dataset page directly; every file equalled its pin. Both kinds of answer occur, and the rule covers both. No recording address has been requested, so how PhysioNet answers those is not known before D1. S1 completion (2 December 2026): at D1 PhysioNet answered each of the 96 recording addresses with a redirect to the allowed storage address (section 4).
- A line is written to the private request log before every request (address, byte range, time) and one after it (status, bytes, SHA-256). The script refuses a destination or a log file that is equal to or inside the repository's top folder.
- The licence, manifest, subject table and page are read again and compared with the pins before D1 and before D2. Any difference stops the stage.
- Each file goes into its own new directory outside the repository, is kept only if its SHA-256 equals the value in `ALLOCATION.json`, and gets a receipt. Code that reads the files lives elsewhere and runs with `python -I`.
- With no retry, D1 makes at least 100 requests (4 for the licence, the manifest, the subject table and the page, and 96 for the files) and at most 199, when each of the 99 file addresses redirects once. D2 makes at least 68 and at most 135. One file never takes more than three requests: the first, one redirect and one retry. The largest file is 12,290,780 bytes. Both stages together are 1.32 GB. The script stops if less than 3 GB of disk is free.
- The gates guard against mistakes. They do not stop a person who edits the script. The reviews named in section 18 are the check on that.

## 21. Environment and measured fit times

| Item | Pin |
|---|---|
| Interpreter | CPython 3.14.8 |
| Packages | NumPy 2.5.5; PyTorch 2.15.0, CPU build (`2.15.0+cpu`) |
| Full package list | Twelve packages with versions, in `PROTOCOL.json`; SHA-256 of the list `6bd4184809472e6a647e2de67306146da1e5c731fd1d85d98f29c2a74d4a7675` |
| Processor use | CPUs 8 to 15 by `taskset`, 8 threads, no graphics processor |
| System | Linux, x86_64 |

NumPy came from PyPI. The CPU build of PyTorch came from the library's own index of CPU builds (`https://download.pytorch.org/whl/cpu`), because PyPI's build for this system is the one with graphics-processor support.

`timing_probe.py` times one fit of each arm on invented arrays with the shape this protocol expects: 48 people, 100,000 rows each, 22,750 estimates per person. The probe numbers its invented rows from 0, so its issue rows run from 9,000 to 99,996; with rows numbered from 1 and E at 100,000, as in section 8, a person has 22,751 issue rows. The probe reads no recording and no file of the dataset. It was run twice on 1 December 2026 on a shared machine. After the first run the loss line of the network fits was simplified to the rule of section 12, and the second run is the one in `TIMING-PROBE.json`. After the admission review the sentence that states the slow-fit rule was reworded, in the script and by hand in `TIMING-PROBE.json`, to the rule of section 19, and the limit the script compares its A3 time with became 240 s. No measured number changed and the probe was not run again.

| Step | First run, s | Second run, s |
|---|---|---|
| Build inputs and target, 48 people | 4.5 | 45.8 |
| R1, one fit | 0.03 | 0.15 |
| R1d, 26 delays | 0.74 | 1.98 |
| U1, all people | 0.03 | 0.21 |
| A1, five penalties | 1.4 | 7.4 |
| A2, one fit (20,000 updates, batch 1,024) | 14.3 | 12.4 |
| A3, one fit (10,000 updates, batch 256) | 22.8 | 19.4 |

The steps bound by memory varied about tenfold between the runs because other work shared the machine. The network fits were steady. At these times the 36 network fits of the budget take under 15 minutes in all. The estimates of section 19 (60 s and 120 s) leave room for a busy machine.

## 22. What will be published

In this folder, at the seals of section 18: this protocol in its Technical and Simple editions (`PROTOCOL.md`, `PROTOCOL-SIMPLE.md`) and its machine-readable form, the allocation and its script, the unchanged checksum manifest (`pins/SHA256SUMS.txt`), the downloader, the timing probe and its result, the freeze, the quality report, the score lock, the results, the weights as NumPy arrays, the fold tables, per-person error tables under the dataset's own subject numbers and without groups, a predictor that needs NumPy only, invented examples, the Technical and Simple editions of the results, and `NOTICE.md`. The lead adds a row to the repository's `RIGHTS.md`.

No recording, no waveform and no per-sample estimate is committed. The subject table is not committed.

The project's own code is under the repository's CC0 1.0 dedication. The dataset keeps its CC BY 4.0 licence, and its attribution stays with the weights and results derived from it.

## 23. Limits

- **One laboratory, one device, one session each.** Every person was recorded once, with the same home-built device, by the same group. Nothing shows how the result carries over to another device, another tape, or another laboratory.
- **Young adults.** Ages run from 21 to 58 with a median of 23. All sat upright with a full-face mask and a CPAP machine, with an impedance belt around the chest below the chest tape.
- **Pressure order is tied to time.** The mask pressure always rises in the same order, so the effect of pressure and the effect of time in the session cannot be told apart.
- **The target is the device's own flow value.** In the authors' own test the device read flow about 9% high against a reference meter, and no correction is applied. The value includes any leak at the face mask.
- **Flow through both limbs.** If air passes through both limbs at once while the machine holds pressure, the authors' formula, which takes one square root of the difference of the two pressure drops, is not the difference of the two limb flows. Whether this happens is measured at S1. The primary target takes away the running mean, which removes a steady part of such a flow but not its change within a breath.
- **The baseline of V1 is fitted by squared error and scored by absolute error.** R1's two gains are the least-squares gains (section 12). Every arm is scored by mean absolute error, and the two networks are fitted by absolute error. Two gains fitted by absolute error could score slightly better than R1 does, so V1 compares M* with two fixed gains as least squares gives them, not with the best two gains for the scored error.
- **Zero and small flows.** Near zero flow one count of pressure is 0.11 L/s, and the two sensor offsets are fixed values from the authors' script.
- **32 test people.** People are the unit. Rows within a person follow one another and are not independent; they describe that person's error and are never counted as separate cases. A cell holds four test people, so results by group are rough.
- **The size block rests on self-report and hand measurement.** Height, weight, chest depth and chest width are as the subject table gives them.
- **What was known before the split.** The designer who wrote the salt had seen the subject table, the file sizes and the authors' alignment seconds (section 4).
- **The schedule is partly unclear.** The dataset page gives the top pressure as 12 cmH2O in one place and 20 in another.
- **No reserve.** After this track the 80 people are spent for confirmatory tests. Any later method tried on them is exploratory.

## 24. Departures from the reviewed design, completed rules and decisions

**Where each correction, graft and decision is applied.**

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

**Departures.**

1. The protocol, in both editions and in its machine-readable form, is written at C0, not at S1, so that every fixed choice is sealed before a recording byte exists (graft 1 and the lead's decision on reviews).
2. The judge's text names CPUs 0 to 7; the lead's decision names CPUs 8 to 15, which is used.
3. The subject table is not committed and `ALLOCATION.json` carries no person's cell, although the licence would allow both (the lead's decision on health details). The manifest is committed unchanged in `pins/`.
4. The dataset page is checked by five texts, not by a hash.
5. `fetch.py` also refuses stage D1 until `ALLOCATION.json`, `PROTOCOL.md`, `PROTOCOL.json` and the script itself are on the public main branch, and requires `FREEZE.json` to name the allocation and the SHA-256 of the protocol's two governing files. The judge's graft asks only that test files are refused until the freeze is public.
6. The sensor-zero default stands because the papers do not give the confirmation in words (section 6).
7. Three requests were not logged before they were made: the header-only request for the licence, and two requests to the public repository on the code host (section 4).
8. The CPU build of PyTorch came from the library's own index, not from PyPI (section 21).
9. The timing probe was edited once after its first run, and both runs are reported. After the admission review its rule sentence was reworded without a new run (section 21).
10. The judge's outline names `https://physionet.org/files/respiratory-dataset/1.0.0/` as the address of every download. PhysioNet answers some of those addresses with a redirect to its open storage host, so `fetch.py` follows one redirect per file, to the same file name under one fixed storage address and to nothing else (section 20).
11. The judge's outer limit of 1,200 s for one A3 fit is not a separate rule. The slow-fit rule of section 19 stops any fit at 240 s, which keeps the outer limit.
12. The judge's outline feeds C-swap "the tapes" of the next test person. This protocol feeds it that person's complete input, the level and size blocks included (section 11). No input of the person being scored then enters the estimate, so the estimate can follow that person only through what the two people share, such as the session's schedule.

**Rules the protocol writer had to complete.** The judge's outline and the design left these open. Each is fixed above and is part of this version. The separate reviewer read all fifteen at the admission review of 1 December 2026 and accepted them with small notes on ties, the percentile method and the slow-fit rule; those notes are applied in sections 13, 15 and 19.

1. One set of common rows for all arms and both verdicts, with input rules that reach back 3,400 rows (section 10).
2. The running mean of the target is taken over target-valid rows and needs at least 3,000 of them (section 10).
3. Person weights in the network fits are carried by how batches are drawn (section 12).
4. Scaling of inputs: one mean and standard deviation per tape for the tape steps (section 12).
5. U1's rows, its smallest number of rows, and the use of its offset (section 11).
6. The layer sizes of A2 and A3 and the one-cycle settings (sections 11 and 12).
7. M* by the order A1, A2, A3 inside 1% (section 13).
8. The index matrices of the bootstrap and the sign-flip test, the sign-flip seed 20261129, the Holm formula and the order of the labels (section 15).
9. The formulas of the expected half-width and of the detectable effect (section 14).
10. The fixed tolerances of the count-to-unit check and the limit of 5 of 48 people (sections 10 and 19).
11. Every rule and guard of section 17, among them the noise band, the end row E, the shutter flag and the movement flag.
12. The fit-time estimates and the cut of updates (section 19).
13. The horizon ladder, the raw form and the own-zero form are limited to arms with closed-form fits, so that no network fit is added to the budget (section 16).
14. The handling of a file that cannot be read and of a missing size value (sections 8 and 9).
15. The seeds, the noise and the tolerances of the causality test (section 14).

**Decisions written into this version.** The draft that the reviewer read left four points as questions. The admission review asked that the sealed text hold no open question, so each is settled here on the cautious side. A different answer needs a new protocol version, admitted again while the test people stay unopened.

1. One-way valves are not taken as the papers' confirmation that an idle limb reads zero. The authors' offsets stand, and the alternative of correction 5 is not used in version 1 (section 6; section 17, item 5).
2. No flow value is formed limb by limb. Possible flow through both limbs under mask pressure is measured at S1 (section 17, item 9) and stays among the limits (section 23).
3. The device's firmware in the authors' design-file record (10.17632/7mshy2kcf3.3, CC BY 4.0) is not read. Rows stay the time base and each person's rate is measured (section 17, item 1).
4. The fifteen completed rules above stand as written.

**Notes for the lead.**

1. The subject table stays out of the repository (section 5).
2. The dataset page's top pressure of 12 against 20 cmH2O: nobody writes to the authors; the highest step present is reported at S1.
3. Disk: about 14 GB were free on the working machine on 1 December 2026; D1 and D2 need 1.32 GB.
4. The row in `RIGHTS.md` lies outside this folder and is the lead's to add.
