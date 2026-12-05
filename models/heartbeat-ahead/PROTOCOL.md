# Heartbeat ahead: what a chest belt and an eye tracker add to a 2-second heart-period forecast: protocol

Technical edition, protocol version 1, fifth draft, 5 December 2026, not yet admitted. [Simple edition](PROTOCOL-SIMPLE.md) · [Machine-readable protocol](PROTOCOL.json) · [Fetch plan](FETCH-PLAN.json) · [Allocation script](allocate.py) · [Downloader](fetch.py) · [Stages S2 to S4](run.py) · [Timing probe](TIMING-PROBE.json) · [Data credit](NOTICE.md) · [Deviations](DEVIATIONS.md)

`PROTOCOL.json` governs where this text differs from it.

**Status.** This text was written before anybody on this track fetched or opened a byte of any recording of the dataset. It is the fifth draft. A separate admission reviewer did not admit the third draft, because the lead's answers to decisions L1 to L11 were not yet in it. The fourth draft carried the lead's answers of 5 December 2026 (section 26), what the four metadata reads of L10 show (sections 4 to 6 and 21), and the repairs of eleven minor findings; the reviewer admitted it in a third round and found five minor problems. The lead had those repaired before seal C0, and this draft carries the repairs: C-interp tests each recording of the belt, the pupil and the head against the stream's floor over the development recordings, takes the level of the ECG and the belt about their median, and returns a belt that cannot be checked to the lead (section 14); the downloader recomputes the allocation with the `allocate.py` of the seal C0 commit, and the D2 lease refuses any person received at D1 (sections 7 and 21); a download run records its end however it stops (section 21); and three terms of the Simple edition are explained where they first appear. `PROTOCOL.json` has therefore changed, and its new SHA-256 is admitted again before the seal. The protocol fixes the question, the data and their pins, who is eligible, the rule that allocates people, the inputs and the target, the quality rules, the arms and controls, the fitting, the statistics, the labels, the fetch lease, the stages and the stop rules. The code, its tests on invented data, the timing probe and its record, the fetch plan, the data credit, the list of deviations and `.gitattributes` are in this folder, and the four C0 fill-ins are made (section 26). Numbers that can only be set from development people's files are listed in section 14, each with the rule that sets it. This text becomes binding when a separate reviewer has admitted it and seal C0 (section 20) is on the public main branch.

## 1. What this protocol fixes

**Question.** For a seated adult the models have never met, watching a short educational video: beyond the heart's own recent beats, how much does each further signal add to a forecast of the heart period 2 s ahead, namely (1) chest-wall movement under a breathing belt and (2) pupil size, blinks and head movement from an eye tracker? And is what each adds tied to that person at that moment, or only to the person's slow state, or to the video everyone saw?

**Why.** The project's earlier tracks each relate one surface signal to one target. None says which of several signals recorded together carry information about an interior organ's next state. A later combined model needs that ranking to decide which streams are worth carrying. Breathing is known to change the heart period within each breath, so the belt step is also a check that the method is sensitive.

**Data.** The Brain, Body, and Behavior Dataset (BBBD), version 1.2 on Zenodo (10.5281/zenodo.24024314), CC BY 4.0. Experiments 4 and 5, which have the belt, give the development and test people. Experiments 2 and 3, which have no belt, give the people of a secondary transfer check. Experiment 1 is not used.

**Groups.** 42 development people, 30 test people, 24 transfer-test people, and reserve people who are never fetched (18 with the belt, 30 without). The allocation comes from the SHA-256 of this protocol's `PROTOCOL.json` as sealed at C0 (section 7).

**Verdicts.**

- **P1, chest belt.** Arm 2 (heart timing and belt) against arm 1 (heart timing alone), and against two twins: the belt read 16 s earlier (2d) and the belt of another person watching the same video at the same moment (2s).
- **P2, eye tracker.** Arm 3 (heart timing, belt and eye tracker) against arm 2, and against its twins 3d and 3s.
- **S1, transfer (secondary).** Arm 6 (heart timing and eye tracker, no belt), fitted on development people, applied unchanged to the transfer-test people of experiments 2 and 3, separately for attentive and distracted viewing. S1 never changes P1 or P2.

The statistic is the typical person's log ratio of forecast errors: the Hodges-Lehmann estimate with the exact signed-rank test and interval (section 15). Thresholds: 2% lower error against the reference and 1% against each twin. Labels: Supported, Not supported (naming the condition that failed), Bounded no, Not assessable.

**No scalp step.** The design's third step (scalp EEG, after eye-region electrodes) is left out by the lead's decision: with it the fetch plan was about 4.94 GB, at the limit and only estimated; without it, about 1.1 GB; and the project's earlier studies found scalp signals mostly raised forecast error. No EEG or eye-region electrode file is fetched. A scalp step, if any, is a later track on people this track never fetches.

## 2. Terms

| Term | Meaning |
|---|---|
| Recording | The files of one person watching one video in one session. Released signals have 128 samples per second; sample i is at i/128 s from the start of the file, which is the start of the video. |
| ECG (measured) | Voltage at the skin from one lead (below the left collarbone to the left lumbar region), recorded at 2,048 Hz and released by the authors at 128 Hz (`recording-ecg_physio`), in mV. |
| Belt signal (measured) | Voltage from a SleepSense 1387 effort belt around the chest, through the same amplifier, released at 128 Hz (`recording-respiration_physio`), in mV, with its sign set by the authors. It reflects chest-wall movement under the belt; it is not airflow or lung volume. |
| Pupil size (measured) | The eye tracker's pupil measure in camera sensor pixels (`pupil_eyetrack`), recorded at 500 Hz, released at 128 Hz. A camera measurement of the eye, not a nerve recording. |
| Head position (measured) | The eye tracker's forehead-target position: x and y in camera pixels, z in mm (`head_eyetrack`), recorded at 500 Hz, released at 128 Hz. |
| Reference R peaks (derived) | The authors' R-peak times (`desc-rpeak_timestamps`), found by an algorithm on the filtered 2,048 Hz ECG and corrected by hand, in seconds from the start of the recording. |
| Heart period, HP (derived) | The length in ms of one reference R-R interval. |
| Detected beats (derived) | Beats found by this track's own causal detector on the released ECG (section 9). Inputs use these, never the reference R peaks. |
| Issue time t | A time at which a forecast is made: every 0.5 s within a recording. |
| Guard gap g | Inputs use only samples stamped at or before t − g. g = 0.25 s unless check C-reach raises it (section 14). |
| Horizon h | How far ahead the forecast looks. h = 2 s carries the verdicts; 1, 4 and 8 s are descriptive. |
| Target | HP(t + h): the reference R-R interval that contains t + h (section 9). |
| Block | A group of inputs: H (heart timing), B (belt), E (eye tracker). |
| Arm | One rule or model that makes forecasts. |
| Twin | An arm refitted with one block replaced: read 16 s earlier (delayed twin), taken from another person (swapped twin), or read at a random earlier time (shuffled twin). |
| Mask | The rows on which a verdict's arms are fitted and scored: the rows valid for every arm of that verdict, twins included (section 10). |
| Development people | The 42 people whose files set the numbers of section 14, choose models inside folds, and fit the final models. There is no separate selection group: every choice is made on development people. |
| Test people | The 30 people of experiments 4 and 5 fetched once, after the freeze, and scored once for P1 and P2. |
| Transfer-test people | The 24 people of experiments 2 and 3 fetched once, after the freeze, and scored once for S1. |
| Reserve people | Eligible people never fetched by this track, kept for one later test of a changed method under a new protocol. |
| Seal | A commit on the public main branch that fixes something before the next stage (section 20). |
| Return to the lead | Work stops, the facts are reported, nothing changes without a decision, and no test or transfer-test person's file is fetched. |

## 3. Claim limits

- A forecast here is a statement about the next heart period from earlier signals of the same person, not about cause. "Adds" means "lowers the forecast error"; it does not mean that breathing, the pupil or head movement drives the heart.
- The belt signal is chest-wall movement under a belt, in voltage. It is not airflow, lung volume or nerve activity.
- Pupil size is a camera measurement of the eye. It does not read autonomic nerves. Head position partly moves with breathing, and may carry breathing that the chest belt misses (for example belly breathing).
- The target is the authors' hand-corrected R peaks, a derived signal. Inputs come from this track's own beat detection on the released ECG.
- The people are seated adults aged 18 to 57, recruited through Craigslist (New York City region) and the student mailing lists of the City College of New York and recorded at that college, many of them students, not screened for neurological, cardiovascular or other conditions, watching videos. Nothing here concerns other postures, ages, patients, sleep, exercise or use in care.
- Results carry the labels of section 15 and the words "forecast" and "adds information". They are never described with words of proof or confirmation.

## 4. What has been seen so far, and by whom

Nobody on this track has fetched or opened a byte of any recording, derived signal or event table of BBBD, except the judge's over-read declared below. Every request was logged with its UTC time, address, byte range, status, size and SHA-256.

| Who, when | What they read |
|---|---|
| Designer, 28 November 2026 | The project page and its `llms-full.txt`; the Zenodo record of version 1.2; the central directories (tables of contents: names, sizes and CRC-32 of every member) of `experiment2.zip` to `experiment5.zip` and the last 64 KiB of each archive (central directory and end records only); in experiments 4 and 5, `README.md`, `dataset_description.json` and `participants.json` by byte range. In each of those two archives the `participants.json` range also returned the 46-byte local header and the first 18 bytes of `participants.tsv` (most likely within its header row), and the README range returned 64 bytes of the next member's local header and no data. |
| Judge, 28 November 2026 | The Zenodo record, the project page, `llms-full.txt`, the record's website DOI (a redirect to the same page), and bytes 0 to 17,999 of `experiment4.zip` (SHA-256 `b68a2cd6316cfb28a7c0726f6790a83cd3c973db1d69242e5505e7d5062fa45c`). That range holds `.bidsignore`, `dataset_description.json`, `participants.json`, the whole of experiment 4's `participants.tsv` (archive bytes 2,765 to 6,032; one row per person: sex, age, occupation, tiredness, hearing, study time, grade average, caffeine), `README.md`, a 108-byte local header, and the first 546 bytes (archive bytes 17,454 to 17,999) of the 139,276 stored bytes of `derivatives/sub-01/ses-01/beh/sub-01_ses-01_task-stim04_desc-breathrate.tsv.gz`. The judge recorded that these 546 bytes were never decompressed or looked at; whether the participant rows were displayed is not recorded. |
| Preparation reader, 5 December 2026 | The Zenodo record and its list of versions; the data descriptor's full text through Europe PMC (the journal page asked for a cookie step, which was not followed; the preprint answered 403); the four central directories again, each with the 98 bytes of end records after it; the experiment 4 README taken from the judge's saved bytes by its exact member span; `llms-full.txt` from the judge's saved copy. No member data. Eleven requests, 5,084,217 bytes. |
| Protocol writer, 5 December 2026 | Saved copies only, no network request: the four central directories, from which members, ranges and eligibility were recomputed with code of the writer's own (equal to the preparation's for every person); both saved Zenodo records (canonical form recomputed: equal); `llms-full.txt`; the data descriptor's text; the experiment 4 README; the design and the judge's decision. |
| Admission reviewer, round 1, 5 December 2026 | Saved copies only, no network request: the second draft's three files; the preparation record, the design and the judge's decision; the four central directories, both saved records, the descriptor's text and `llms-full.txt`; and `.bidsignore` and `dataset_description.json` decoded from the judge's saved bytes 0 to 17,999 of `experiment4.zip`, which the designer and the judge had already read. No allocation key computed; no `participants.tsv` opened. |
| Protocol writer, repair round, 5 December 2026 | The same saved copies, no member decoded. New requests, each logged: the Zenodo record once (the C0 fill-in of section 5) and 24 requests to the Python package index and the PyTorch index for the track's environment (section 23). No byte of any archive was requested. The code was tested on invented data only: the allocation script ran on invented tags, and the downloader's gate tests used an invented `PROTOCOL.json`, so no key of this protocol has been computed. |
| Admission reviewer, round 2, 5 December 2026 | Saved copies; one new request, logged: the Zenodo record (status 200, 10,624 bytes; canonical SHA-256 equal to the pin, `is_last` true). No byte of any archive; no allocation key computed; no `participants.tsv` opened. |
| Protocol writer, round 3, 5 December 2026 | The four metadata reads of L10, each logged, after the lead's answer: `README.md` and `dataset_description.json` of experiments 2 and 3, each by its exact member span from the pinned central directories (section 5); four requests, 8,533 bytes, each answered 206; each member's local header, sizes and CRC-32 equal the central directory. Each range holds that member's local header and data and nothing else: no participant row and no recording byte. The code was tested on invented data only, and the causality test's run time was measured on invented data (section 23). |
| Admission reviewer, round 3, 5 December 2026 | Saved copies only, no network request. No allocation key of this protocol computed (invented tags and an invented `PROTOCOL.json` only); no `participants.tsv` opened. |
| Protocol writer, round 4, 5 December 2026 | Saved copies only, no network request. The repairs of round 3 were tested on invented data only, and the downloader's gate tests used an invented `PROTOCOL.json`, so no key of this protocol has been computed. |

**Per-person facts known before the allocation.** From the central directories: every person's file names, sizes and CRC-32 values. From the judge's request: experiment 4's participant table. The two READMEs read under L10 hold no per-person fact. None of these enters a key, which depends on the SHA-256 of the sealed `PROTOCOL.json` (section 7). A writer could in principle try wordings of `PROTOCOL.json`, or re-run the timing probe whose times it carries, until an allocation looked favourable. Nobody on this track has computed a key. The admission record names the SHA-256 of the admitted `PROTOCOL.json`; seal C0 must carry exactly that file; at stage A the allocation reviewer checks that the TAG in `ALLOCATION.json` equals that SHA-256 (the downloader's gate can check the commit but not the admission record); before each download stage the downloader recomputes every key, rank and group from TAG with the `allocate.py` of the seal C0 commit (section 21); and `allocate.py` runs once, after seal C0. The timing probe ran once for the fill-ins, and `PROTOCOL.json` carries its times rounded to whole seconds. The residual risk is stated in section 25.

**Experiment 4, sub-01.** The 546 over-read bytes belong to this person. By the lead's decision the person goes to development by declaration. The person has no eye-tracker file in any recording, so is not eligible (section 7), is in no group, and none of their files is fetched. The decision therefore changes no group.

## 5. Data and rights

| Item | Value |
|---|---|
| Dataset | The Brain, Body, and Behavior Dataset (BBBD): Multimodal Recordings during Educational Videos, version 1.2, published 6 November 2026 |
| Version DOI | 10.5281/zenodo.24024314 (all versions: 10.5281/zenodo.19241963) |
| Creators | Jens Madsen, Nikhil Kuppa, Lucas C. Parra |
| Licence | CC BY 4.0, in three places that agree: the Zenodo record's licence field (`cc-by-4.0`, open access), the project page, and `dataset_description.json` inside all four archives used (`"License": "CC BY 4.0"`; experiments 4 and 5 read by the designer and the judge, experiments 2 and 3 read before admission under L10) |
| Data descriptor | Madsen J, Kuppa N, Parra LC. The Brain, Body, and Behavior Dataset (BBBD): Multimodal Recordings during Educational Videos. Scientific Data 13, 920 (2026). doi:10.1038/s41597-026-07215-1. The project page spells the title "Behaviour". |
| People | 178 released in five experiments (186 recruited; 8 excluded by the authors before release, without per-person reasons); each person took part in one experiment; subject labels restart at sub-01 in each experiment |
| Files address | `https://zenodo.org/api/records/24024314/files/experimentN.zip/content`, read by byte range |

**Record pin.** The record's response carries view and download counters that change, so its raw SHA-256 is not a stable pin. The pin is the SHA-256 of a canonical form: the JSON object with keys `access_right`, `conceptdoi`, `doi`, `files` (objects with `checksum`, `key` and `size`, sorted by `key`), `id`, `license` (the licence identifier), `publication_date` and `version`, written with sorted keys, separators `,` and `:`, and ASCII escapes. Value: `7f1956e3bc11d21c08ca6705e14f62f8b24418e18cc0519e42b4ebadb3e4d891`. The judge's copy of 28 November and the preparation's copy of 5 December give the same value. Version 1.2 is the newest of three versions (`is_last` true). C0 fill-in: the record was read again when the fill-ins were made, on 5 December 2026 at 04:22:53 UTC; its canonical SHA-256 equals the pin and `is_last` is true. On the day of seal C0 it is read once more outside `PROTOCOL.json`: the seal record keeps the result, and the seal is not pushed if the canonical SHA-256 or `is_last` differs. It is read again before each download stage (section 21).

**Archive pins.**

| Archive | Size (bytes) | MD5 (record) | Central directory: offset, bytes, entries | SHA-256 of the central directory | SHA-256 of the last 98 bytes |
|---|---|---|---|---|---|
| experiment2.zip | 4,544,057,121 | bdecf4cac89bf9440cf766cf5adec75f | 4,542,871,061; 1,185,962; 9,546 | bc8e89d61a1bb2d010754bfca566632d5e5449448e98920a60004b7f0ea6ab77 | e5b8d0c329f9614fae7ea6b128630d25dd87b6ddb60721e46c2a41cce172660b |
| experiment3.zip | 6,296,694,769 | 2c2d306b9b98d73c4181e1e27b9f000f | 6,295,383,647; 1,311,024; 10,392 | e41b70a08435fb599cc11b7b9eece51e441f90717efdc24abbc122bb176d85d7 | d54e1797482ae2b54c57e8e283ab53c80d2fa7dd0d3e91113041f45bb759e2d6 |
| experiment4.zip | 5,466,045,891 | 545395d1b5fbe9bd02b4b45ac0afe9eb | 5,464,916,245; 1,129,548; 8,788 | 35003998fb399f8a61e3b5c6478ae6729f8bdd0df030bda057b68cf0e7eac9f6 | b98006547ad94a54c310c2335e6fe503fad12abdd57e0bbb235eae25067e6026 |
| experiment5.zip | 7,044,792,280 | 4702cbf271f875318be51e2f4e6df067 | 7,043,506,186; 1,285,996; 9,907 | 89a33002a9cd80130890daca43e9891862d2053d35dc1e282a236ab375e576a1 | ea3a044324b2766460e1164c49fadc6539060e639bfdc58bfc4ad8f8ae3823c8 |

The last 98 bytes are the zip64 end record, its locator and the end record; they point to the central directory. Every central-directory entry has general flag 0 (no data descriptor), so a member's bytes are its local header and its data, ending where the next member by offset begins. In experiments 4 and 5 every member is stored. In experiments 2 and 3 most members are deflated (7,422 of 9,546 and 8,216 of 10,392) and are inflated after the read. Version 1.2's archives of experiments 2 and 3 are 1.06 GB and 1.67 GB smaller than version 1.1's, while its notes name no change to signals; versions are never mixed.

**Project page pin.** The video durations of the integrity rule (section 8) come from section 7 of the project page's `llms-full.txt`, SHA-256 `914475c8369c13904115da6f26ee1a84af54527aab0ef92843378424e72974a7` (17,019 bytes).

**Used.** For each eligible person and each complete recording (section 7): the ECG, belt (experiments 4 and 5), pupil and head files with their JSON sidecars, and the reference R-peak table. Root members, read with the pins of a stage (section 21): at D1 only `.bidsignore` and `dataset_description.json` of experiments 4 and 5 (bytes 0 to 919 of each), for the licence check; at D2 the root-metadata range of each of the four archives (`dataset_description.json`, `participants.json` and `participants.tsv`; in experiments 4 and 5 also `.bidsignore` and `README.md`, which lie in the same bytes).

**Never fetched.** EEG, eye-region electrode (EOG) and gaze files; every derived file other than the R-peak table; phenotype tables; incomplete recordings; any file of a reserve person, of experiment 4's sub-01 or of experiment 1; any other Zenodo record (in particular 10.5281/zenodo.19388374) and any PhysioNet record. In experiments 2 and 3 some JSON sidecars (of gaze, EOG or incomplete recordings) and empty directory entries lie between wanted members; they are fetched inside joined ranges and never decoded (section 21).

**Participant tables.** `participants.tsv` holds one row per person of an experiment (sex, age, occupation and more), test people included. By the lead's answer to L8, each experiment's table is fetched with its root metadata at D2, is never a model input and is not parsed before stage S4. There it is read only if its SHA-256 equals the one recorded in `MEMBERS-D2.json`, and it gives, for each group, the counts by sex and the median and range of age, never a value beside a person; a table that is missing or differs gives no counts, and the reason is reported. It is not committed. The judge's earlier fetch of experiment 4's table is declared (section 4) and drops nobody.

**Metadata read before admission (L10).** By the lead's answer to L10, four members were read by exact byte range before admission, each span taken from the pinned central directory. The two `README.md` members lie outside the D2 root-metadata ranges and are not read again; the two `dataset_description.json` members lie inside them and are read and checked again at D2.

| Archive | Member | Bytes | Stored, uncompressed (method) | CRC-32 | SHA-256 of the uncompressed member |
|---|---|---|---|---|---|
| experiment2.zip | `README.md` | 3,481,860,845 to 3,481,864,501 | 3,618, 10,597 (deflated) | f074ba58 | 833ba74950f549fdc5e28d15e37a28933abfe3e7d773e064b8faf9f60825840c |
| experiment2.zip | `dataset_description.json` | 4,019,202,716 to 4,019,203,240 | 471, 792 (deflated) | c3c6ac01 | c601077768dbb5df4966ee865d1f232b1265af0d2ad923e0710a6ec6e70c2e6f |
| experiment3.zip | `README.md` | 4,633,321,706 to 4,633,325,531 | 3,787, 11,138 (deflated) | 3ae879dc | 298434ab847024cfabd29cafdcc1562242d06d3df038f7ba53bf93be07cafe11 |
| experiment3.zip | `dataset_description.json` | 5,797,431,049 to 5,797,431,573 | 471, 792 (deflated) | de4f65e7 | 674e30ec9173cca3dfa91203ae5f21d0851afd487ca68d098c36136c361f315a |

**Credit.** `NOTICE.md` gives the dataset citation, the data descriptor, the licence link and our changes. Nothing derived from BBBD is placed in any other folder of the project.

## 6. What the data descriptor says, and the rules that follow

The descriptor's full text was read on 5 December 2026 (journal version, through Europe PMC, PMCID PMC13284221). By the lead's answer to L9, the authors' code repository, named in its "Code availability", is not read: the development checks of the raw files (C-code, C-interp, C-reach, section 14) stand in for it, with their consequences fixed in advance. The last two rows come from the `README.md` and `dataset_description.json` of experiments 2 and 3, read under L10 (section 5).

| Point | What the descriptor says | Rule here |
|---|---|---|
| Resampling | All signals were brought to a common virtual clock and then downsampled to 128 Hz; the first sample of every released file is the start of the video and the last its end. The virtual clock's rate, the interpolation and the anti-alias filter are not named. Common choices reach about 0.08 s (a symmetric filter of 10 output samples at 128 Hz) or less. | Guard gap 0.25 s; checks C-interp and C-reach (section 14) can remove a stream or raise the gap. |
| Raw belt | "Signal polarity was corrected by detecting peaks and inverting the phase as needed. Signals were resampled to 128 Hz." No derived belt waveform exists. | Used as released. The sign is one value per recording, chosen by the authors with the whole recording; it moves no sample in time. The breath-peak tables are not fetched. |
| Pupil | Blinks and saccades from the eye tracker's own algorithm; further artefacts as outliers (4 times the IQR) of a pupil trace detrended with a 200 ms median filter; "Blinks, artifacts, and the 100 ms before and after these events, were corrected with linear interpolation"; about 32% (SD 25%) of each pupil file corrected. Table 3, the project page and the README put this in the derived pupil file; no sentence says outright that the raw pupil file was left uninterpolated. | Only the raw pupil file is used, under check C-interp and the pupil plausibility rule of C-code (section 14). The authors' interpolation tables are never used as a mask, because their end times are later information. |
| Raw head | First at 500 Hz, then resampled to 128 Hz; no filtering or interpolation stated. | Used as released, under C-interp. |
| ECG | High-pass 0.5 Hz and a 60 Hz notch on the signal used for the R-peak search, which is the derived `desc-filteredECG` (the project page calls it band-passed 0.5 to 25 Hz). The raw file is listed as raw. | The raw ECG is used, only through this track's causal detector. The filtered ECG is never fetched. |
| Clocks | ECG, belt and the R-peak search share the amplifier's clock. The eye tracker was joined to it by a linear fit (offset and rate) of device time stamps to the flash-and-beep triggers at the start and end of each video. The residual error, the number of triggers, and whether the eye tracker received the physical flash or a message are not stated. | The fit moves no sample value across time. A fixed offset of tens of ms stays inside the guard gap. At h = 2 s the target interval starts after t (section 9). |
| R peaks | MATLAB `findpeaks` on the filtered 2,048 Hz ECG, then corrected by hand; "for some participants and conditions there are residual artifacts in the HR signal due to missing data or movement artifacts in the ECG". Times from the video start at the source rate. | Target rule 2 (section 10). Check C-detect reports the offset and drift of our beats against the reference peaks; nothing is corrected. |
| Exclusions | 186 recruited, 8 excluded before release "(e.g., incomplete sessions or poor data quality)": three of 32 in experiment 3, three of 46 in experiment 4, two of 50 in experiment 5, none in experiment 2. No reasons per person. | Stated among the limits. |
| 16 Hz component | Some EEG of experiments 4 and 5 carries a 16 Hz electrical component (the project page attributes it to a skin-response sensor). Whether the ECG or belt carry it is not said. | C-detect would show it in the ECG. The belt band-pass ends at 1 Hz. |
| Sessions | "the experiment lasting between 1 and 2 h", which suggests both sessions in one visit; not said outright. The READMEs of experiments 2 and 3 say that session 2 shows "all of the videos again ... in the same order as Ses-01". | Stated among the limits. |
| Experiments 2 and 3: `README.md` | 31 and 29 subjects, two sessions each. Session 1 attentive: the videos watched with focus, questions after them. Session 2 distracted: all the videos watched again in the same order while silently counting backwards "from a random prime number in steps of 7", no questions. Experiment 2's set-up section calls it incidental learning, while its summary line says the subjects watched "knowing they'd be tested"; experiment 3 is intentional learning, with six videos in three presentation styles. Modalities: ECG, EEG, EOG, head, gaze and pupil; no respiration. No units, sampling rates, filtering, interpolation or known problems are stated. | Eligibility unchanged: the subject counts agree with the central directories (28 of 31 and 26 of 29 eligible, section 7). S1's attentive condition is session 1 and its distracted condition session 2, which is also a second viewing of the same videos (sections 17 and 25). Units as in the data descriptor (section 2). |
| Experiments 2 and 3: `dataset_description.json` | `"License": "CC BY 4.0"`, `"DatasetType": "derivative"`, named "The Brain, Body, and Behaviour Dataset (1.2.0) - Experiment N", made by a MATLAB conversion of `.mat` files to `.tsv.gz`; each CRC-32 equals the pinned central directory. | The licence statement is the same in all four archives. D2 reads both members again with the root metadata and checks them as before (section 21). |

## 7. People: eligibility, allocation and groups

**Complete recording.** A recording is complete when the pinned central directory lists, for that person, session and video: the ECG file and its sidecar, the belt file and its sidecar (experiments 4 and 5 only), the head file and its sidecar, the pupil file and its sidecar, and the reference R-peak table. Only complete recordings are fetched.

**Eligibility,** decided from the pinned central directories alone:

- **Experiments 4 and 5:** all six recordings complete. This selects the same people as the design's rule (at least four complete recordings): 42 of 43 in experiment 4 (sub-01 has no eye-tracker file) and 48 of 48 in experiment 5 (sub-01 to sub-49 without sub-09).
- **Experiments 2 and 3:** at least 3 complete recordings in each session, so that every transfer-test person enters both the attentive and the distracted analysis (the lead's answer to L4). This gives 28 of 31 in experiment 2 (sub-08 and sub-28 have no R-peak table; sub-27 has one complete recording in session 2) and 26 of 29 in experiment 3 (sub-15 has two complete recordings; sub-01 and sub-16 have none in session 2). The design's rule would give 29 and 28. The READMEs read under L10 give 31 and 29 subjects, as the central directories do.

**Key.** TAG is the lower-case hex SHA-256 of `PROTOCOL.json` as committed in seal C0. For each eligible person, the key is the lower-case hex SHA-256 of the UTF-8 text

```
interoceptomics/heartbeat-ahead/v1|TAG|BBBD-1.2|experimentN|sub-XX
```

with `experimentN` written `experiment4` and so on, and `sub-XX` as in the archive (two digits). Within each experiment, eligible people are ranked by ascending key (ties, which are not expected, by subject label).

| Experiment | Eligible | Test | Development | Reserve (never fetched here) |
|---|---|---|---|---|
| 4 | 42 | ranks 1 to 14 | 15 to 34 (20) | 35 to 42 (8) |
| 5 | 48 | 1 to 16 | 17 to 38 (22) | 39 to 48 (10) |
| 2 | 28 | 1 to 12 (transfer test) | none | 13 to 28 (16) |
| 3 | 26 | 1 to 12 (transfer test) | none | 13 to 26 (14) |

So 42 development people, 30 test people, 24 transfer-test people, and 18 reserve people with the belt and 30 without.

**Folds.** Development people are split into five folds within each experiment: fold = ((rank among the development people of that experiment) − 1) mod 5 + 1. Experiment 4 puts 4 people in each fold; experiment 5 puts 5 in folds 1 and 2 and 4 in folds 3 to 5. Whole people are held out.

**Partners (for the swapped twins).** A person's partner for a recording is the next person in key order within the same experiment and the same group (development, test or transfer test), wrapping round, whose same recording (same session and video) was fetched and passed the integrity checks of section 8. In fold fits a development person's partner may sit in another fold; the partner's block enters only as an input, and the partner's target is never used for that person's rows.

**Computing it.** `allocate.py` reads only `PROTOCOL.json` (for its SHA-256), the identity of the seal C0 commit, and `FETCH-PLAN.json`. It runs once, after seal C0 is on the public main branch, and writes `ALLOCATION.json`: TAG, the seal commit, every eligible person's key, rank and group, the folds, the fetch list of each download stage with its planned requests and bytes, and the request bounds of section 21. It refuses to overwrite its output. A separate reviewer recomputes the allocation with code of their own before seal C1, and checks that TAG equals the SHA-256 of the admitted `PROTOCOL.json` named in the admission record. Before every download stage the downloader recomputes every key, rank, group, fold and stage list from TAG and `FETCH-PLAN.json` with the `allocate.py` of the seal C0 commit, read from that commit with `git show`, and refuses an `ALLOCATION.json` that differs (section 21).

**Repairs after the seal.** TAG and the allocation are those of seal C0 for the whole of protocol version 1. A repair of the wording, or a revision admitted again before the freeze because a rule of section 14 has to change, edits the three protocol files in place, keeps version 1, and is a numbered deviation whose entry in `DEVIATIONS.md` names the new SHA-256 of every changed file. The downloader accepts a protocol file, `allocate.py` or `fetch.py` that differs from the seal C0 commit only if `DEVIATIONS.md` names its SHA-256 (a changed `allocate.py` still cannot change the allocation, which the downloader recomputes with the seal's `allocate.py`); stage S2 does the same for every protocol, plan and code file; and `FREEZE.json` then names the files as they stand. After the freeze the protocol files do not change: S3, S4 and the D2 gate refuse a protocol file that differs from `FREEZE.json`, so a wording fault found later is recorded in `DEVIATIONS.md` and corrected in the outcome.

**Reserve.** The reserve exists so that a method changed after any result of this track can be tested once on people nobody has fetched, and so that a scalp step, if one is ever designed, has people of its own. With 30 instead of 48 test people a verdict's interval is about 1.27 times wider; the lead accepted this cost (L5).

## 8. Reading a recording

1. **Members.** Each member is checked when fetched (section 21): name in the local header, sizes and CRC-32 equal to the pinned central directory.
2. **Decoding.** Each `.tsv.gz` is decompressed with gzip and read as tab-separated rows. Signal files have no header row; their columns are named in the sidecar's `Columns`. The head file's three columns are taken as x, y and z by the last letter of each name (in any order); if the names do not end in x, y and z, in the sidecar's order, and the names are reported. The R-peak table's first line must be exactly `timestamp`, its header; a table whose first line differs is unreadable, and if that happens to more than 5% of development recordings, return to the lead before any development check. The tokens `n/a`, `NaN`, `nan` and an empty field are missing values. Any other token that does not parse as a number makes the file unreadable.
3. **Integrity.** A recording is dropped and listed if any of these fails: every file decodes; the sidecar's `SamplingFrequency` is 128; the column count equals the sidecar's `Columns` (ECG 1, belt 1, pupil 1, head 3); the number of samples n satisfies |n/128 − D| ≤ 1 s, with D the duration that the pinned `llms-full.txt` gives for that experiment and video; the signal files of the recording have the same n (if they differ by one or two samples, all are cut to the shortest); the R-peak times increase strictly and lie between 0 and (n + 1)/128 s.
4. **Time base.** Sample i of a signal file is at i/128 s from the file start, which is the video start. Reference R-peak times are seconds from the same start.
5. **Missing samples.** A pupil sample is missing if it is not a finite number, is at or below 0, equals a code found by C-code, or lies outside the pupil's plausible range set by C-code. A head sample is missing if any of x, y, z is not a finite number, if all three are exactly 0, if any equals −32768, 32768 or 100,000,000 (the eye tracker's missing-data codes) or a code found by C-code, or if any lies outside its axis's plausible range set by C-code. An ECG or belt sample is missing if it is not a finite number or equals a code found by C-code. Codes and ranges are set at S2 before any other number (section 14); a resampled missing code, or the smeared edge of a blink, is no longer an exact value but falls outside the range.
6. **Missing ECG and belt samples before filtering.** A missing ECG or belt sample is replaced by the last valid sample before it (a causal hold) before any filter runs. An ECG interval that spans a run of more than 0.1 s of missing ECG is invalid (rule 3). More than 10% missing belt samples in the last 16 s makes block B invalid (rule 4).
7. **Scaling interval.** The first 16 s of each recording (samples 0 to 2,047) give each stream's scale: for the belt, the SD of the filtered belt; for the pupil, the mean and SD of its valid samples; for head x, y and z, the mean of their valid samples. A pupil or head stream with fewer than half of these samples valid has no scale in that recording, and block E is invalid in every row of it; the same holds for the belt and block B. No later sample enters a scale.

## 9. Issue times, inputs and target

**Issue times.** Every 0.5 s in each recording, from t0 to the last t for which t + h lies within the recording and a reference R peak follows t + h. t0 is the smallest multiple of 0.5 s that is at least 32 s + g: 32.5 s at g = 0.25 s, so that every window, the delayed twin's included, is complete. At h = 2 s this gives about 2,800 rows per person in experiment 4 and about 3,330 in experiment 5 before the quality rules: about 129,000 development rows and 92,500 test rows.

**Guard gap.** Every input at issue time t uses only samples stamped at or before t − g. A window of length W at issue time t holds the samples stamped in (t − g − W, t − g].

**Block H, heart timing (12 numbers).** Our own causal R-peak detector, on the released ECG:

1. Polarity: the ECG high-passed at 0.5 Hz (a second-order Butterworth section, run forward only, its state set at the start to the steady state for the first sample). s = +1 if the 99.5th percentile of this signal over the scaling interval exceeds the absolute value of its 0.5th percentile, otherwise −1.
2. Band-pass 5 to 20 Hz of the ECG: second-order Butterworth high-pass and low-pass sections, run forward only, each state set to the steady state for the first sample; multiplied by s.
3. Energy: e(i) is the mean of the squared first difference of the band-passed signal over samples i − 18 to i (19 samples, 0.15 s; zeros before the first sample).
4. Threshold: 0.3 times the median of e at the last 8 beats; before 8 beats exist, 0.3 times the 98th percentile of e over the scaling interval.
5. A sample m is a candidate if e(m) > e(m − 1) and e(m) > e(j) for every j from m + 1 to m + 19; it is confirmed at sample m + 19 (0.15 s). Candidates are taken in order; a candidate is a beat if e(m) is above the threshold and m is at least 32 samples (0.25 s) after the previous beat's m.
6. Beat time: the largest sample of s times the 0.5 Hz high-passed ECG from sample m − 19 to m + 2 (0.15 s before to 0.02 s after), refined by a parabola through it and its two neighbours.
7. A beat is available at issue time t only if its confirmation sample is stamped at or before t − g.

H holds the last 8 intervals between available beats in ms (I1 the most recent), their mean, their SD (divided by 8), their least-squares slope against beat order (oldest 0 to newest 7, ms per beat), and the time from the last available beat to t in s. Check C-detect (section 14) may lead to a repair of this detector before the freeze.

**Block B, belt (34 numbers).** The belt signal band-passed 0.05 to 1 Hz (second-order Butterworth high-pass and low-pass, forward only, state set to the steady state for the first sample), divided by its scaling SD. Inputs: the means of 32 bins of 32 samples (0.25 s) over the last 1,024 samples (8 s); the SD (divided by the count) over the last 2,048 samples (16 s); and the mean absolute difference between consecutive samples within those 2,048, times 128 (per second).

**Block E, eye tracker (69 numbers).**

- Pupil: (pupil − scaling mean) / scaling SD, as the means of the valid samples in 16 bins of 64 samples (0.5 s) over the last 1,024 samples (8 s). A bin with no valid sample takes the previous (earlier) bin's value, or 0 if there is none.
- The share of missing pupil samples over the last 256 samples (2 s) and over the last 1,024 (8 s).
- The blink count over the last 1,024 samples: runs of 11 to 64 missing pupil samples (0.08 to 0.5 s) whose first valid sample after the run lies in the window.
- Head x, y and z minus their scaling means, in their own units, as the means of valid samples in 16 bins of 64 samples over the last 1,024 for each (same fill rule).
- Head speed over the last 256 and the last 1,024 samples: the mean of sqrt(Δx² + Δy²) × 128 over the pairs of consecutive valid samples whose later sample lies in the window, in camera pixels per second; 0 if there is no such pair. z is left out of the speed because its unit differs.

The first 19 numbers are the pupil part (16 bins, 2 shares, the blink count) and the other 50 the head part (48 bins, 2 speeds). If C-interp removes a part, block E is the other part alone.

**Sequence form.** The sequence model (section 12) reads B and E as series of 64 bins of 32 samples (0.25 s) over the last 2,048 samples (16 s): B as one channel (the bin mean of the scaled filtered belt), E as seven: the scaled pupil (bin mean of valid samples, with the fill rule above), the share of missing pupil samples in the bin, the number of blink runs whose first valid sample after the run lies in the bin, head x, y and z displacement (as the pupil), and head speed (mean over the bin's pairs of consecutive valid samples, 0 if none). A part removed by C-interp removes its channels. H is joined after the recurrent layer.

**Target.** With the reference R peaks R(1) < R(2) < …, HP(t + h) = R(k+1) − R(k) in ms, for the k with R(k) ≤ t + h < R(k+1). Models forecast HP(t + h) − I1; the forecast is I1 plus the model's output. Errors are in ms of HP.

**Where the target interval lies.** A valid target interval is at most 2.0 s long (rule 2) and contains t + h, so at h = 2 s it starts after t. Inputs end at t − g. Information from the target interval could reach an input only through a filter or clock reach greater than g plus the time from t to the interval's start. At h = 1 s the interval may start before t; that horizon is descriptive.

**Never an input.** The reference R peaks or any other derived file of the authors; the participant tables; the condition, experiment number or subject label; video identity, except through arm 7's template and the choice of partner; any sample after t − g.

## 10. Quality rules and masks

None of these rules reads a forecast or an error.

1. **Integrity:** section 8.
2. **Target:** a reference interval counts if it is 300 to 2,000 ms long and within 30% of the median of its neighbours: the 5 intervals before it and the 5 after it that exist, at least 4 of them. This rule is on the target side; it reads no input and no output.
3. **Heart input:** the 8 intervals of H are each 300 to 2,000 ms and valid (section 8, item 6), and the last available beat is at most 2.5 s before t.
4. **Belt:** the SD of the scaled filtered belt over the last 16 s is between 0.05 and 20, and at most 10% of the belt samples in that window were missing.
5. **Eye tracker:** pupil and head are each valid in at least half of the last 8 s. If check C-interp removes one of them from block E, the rule applies to the other alone.

**A block wherever it is read.** Rules 4 and 5 apply to a block wherever it is read: at t for the arm, at t − 16 s for the delayed twin, at the drawn time for the shuffled twin, and in the partner's recording at t for the swapped twin.

**Masks.** A row belongs to a mask if rules 1 to 3 hold and:

| Mask | Used by | Block conditions |
|---|---|---|
| M1 | P1; arms 0, 0t, 1, 2, 2d, 2s, 2r; arm 7 where its template exists | B valid at t, at t − 16 s, at the shuffled time, and in the partner's recording at t |
| M2 | P2; arms 0, 0t, 1, 2, 3, 3d, 3s, 3r, 3p, 3h | B valid at t; E valid at t, at t − 16 s, at the shuffled time, and in the partner's recording at t |
| M6 | S1, and its descriptive rows on test people; arms 0, 0t, 1, 6, 6d, 6s, 6r | E valid at t, at t − 16 s, at the shuffled time, and in the partner's recording at t |
| M2(h), h = 1, 4, 8 s | the horizon curve; arms 0, 1, 2, 3 | as M2, with the target at t + h; M2(2) is M2 |

Every arm of a mask is fitted and scored on that mask's rows. Arms that belong to more than one mask (arms 1 and 2) are fitted separately for each. P1 has its own mask so that eye-tracker losses remove no row from it (the lead's answer to L7). M1 also requires the belt to be valid at the shuffled time, which belongs to a descriptive control: this keeps the shuffled control on the verdict's rows (equal treatment) at the cost of some rows, by a rule that reads no output.

**People.** A person's rows on a mask count only from recordings that give at least 50 rows of that mask; rows of other recordings are neither fitted nor scored for that person and mask. A person is fitted or scored on a mask if those rows number at least 600, from at least 3 recordings. Each main verdict needs at least 24 of the 30 test people; S1 needs at least 20 of the 24 transfer-test people in each condition. Otherwise the label is Not assessable, and nothing replaces it.

## 11. Arms and controls

| Arm | Inputs | Role |
|---|---|---|
| 0 | none: the forecast is I1, the last interval | persistence baseline (no weight) |
| 0t | none: I1 plus H's slope times m, the number of beats from the last available beat to t + h, m = round((t + h − last beat time) / I1), at least 1 | trend baseline (no weight), descriptive |
| 1 | H | reference of P1 and of S1 |
| 2 | H + B | P1's arm; P2's reference |
| 2d, 2s, 2r | H + B delayed, swapped, shuffled | P1's twins (2d, 2s); shuffled control (2r) |
| 3 | H + B + E | P2's arm |
| 3d, 3s, 3r | H + B + E, with E delayed, swapped, shuffled | P2's twins (3d, 3s); shuffled control (3r) |
| 3p, 3h | H + B + pupil and blinks; H + B + head | descriptive split of E |
| 6 | H + E | S1's arm; descriptive on test people |
| 6d, 6s, 6r | H + E, with E delayed, swapped, shuffled | S1's twins (6d, 6s); shuffled control (6r) |
| 7 | H + video template | descriptive: how much of the heart's course the video shares across people |

**Delayed twin.** The block is computed at issue time t − 16 s (its samples end at t − 16 s − g), in fitting and in testing. It keeps the person's slow state and removes the present moment. For a very regular breather, 16 s can span a whole number of breaths and keep the breathing phase, which makes the comparison with the delayed twin conservative (section 25). The belt's autocorrelation at a lag of 16 s on development people is reported.

**Swapped twin.** The block is taken from the person's partner (section 7) at the same issue time of the same session and video, in fitting and in testing. It keeps what the video does to everyone at that moment and removes what is personal.

**Shuffled twin.** The block is computed at issue time t − 16 s − V. With j the issue-time index within the recording (t = t0 + 0.5 j), V = 0.25 × `rng.integers(0, 2j + 1)`, drawn once for each j = 0, 1, 2, … in order while t ≤ (n − 1)/128, whether or not the row is later masked, with `rng = numpy.random.default_rng([20261207, N, S, session, stim])`: N the experiment number (2 to 5), S the subject number (7 for sub-07), session 1 or 2, and stim the number NN of the file name's `task-stimNN` (not the website's video number). The same V serves every shuffled block of that row. The block thus comes from a random earlier moment of the same recording, at least 16 s back. It keeps the person's own signal and breaks its timing relative to the target, including a breathing phase that a fixed 16 s delay may keep. It is a descriptive control with a flag (section 19), not part of a verdict (the lead's answer to L6).

**Video template (arm 7).** For each experiment, session, video and issue time: the mean target of the people in the fit who have a valid target there (each person once), minus that template's mean over the video. In fold fits it comes from the people of the four training folds; in final fits from all development people. It exists where at least 5 people contribute; arm 7 is fitted and scored on the M1 rows where it exists and is compared with arm 1 on the same rows. It never changes M1.

**Equal treatment.** An arm and its twins use the same rows, the same family, the same tuning grid, the same updates and the same seeds.

**Changes from the design's arms.** Arms 4 and 5 (eye-region electrodes and scalp) are removed with the scalp step. The trend baseline 0t and the shuffled twins are added. Arm 1 is also fitted on M2 and M6, and arm 2 on M2, because each mask has its own rows.

## 12. Fitting

**Families.** Three, the same for every arm:

- **Ridge.** Inputs standardised by their person-weighted mean and SD over the fit's rows; the target divided by its person-weighted SD. The fit minimises the mean over people of each person's mean squared error plus (k / N̄) times the sum of squared weights, where N̄ is the mean number of rows per person in the fit and k is chosen from {0.1, 1, 10, 100, 1000} by the folds. The offset is not penalised. Closed form.
- **Small network.** Two hidden layers of 64 units with ReLU; squared error; Adam with learning rate 0.001 and a coupled L2 penalty on the weights (not the biases) chosen from {0.0001, 0.01} by the folds, as the design specified (the penalty times the weight is added to the gradient before Adam's scaling); batch 512; exactly 4,000 updates. On invented data of the expected size the two penalties give final weight norms of about 10.9 and 1.7 (`TIMING-PROBE.json`), so the grid acts.
- **Sequence model.** One GRU layer of 32 units reading the series of section 9 (64 steps over 16 s); its last state joined with the standardised H; one hidden layer of 32 units with ReLU; one output. Squared error; Adam with learning rate 0.002 and no penalty; batch 256; exactly 3,000 updates. Arms without a series (1 and 7) use the head alone on H (and the template).

**Standardisation, from the fit's rows only.** For the small network, the inputs and the target (HP − I1) are standardised by their person-weighted mean and SD over the fit's rows (each row weighing 1 / (people × that person's rows)), and forecasts are mapped back to ms. For the sequence model, each channel of the series is standardised by its person-weighted mean and SD over all 64 bins of the fit's rows, and H (with arm 7's template) and the target as for the small network. An input with SD 0 is left unscaled.

**People weigh equally.** In ridge each row weighs 1 over its person's number of rows. In the networks a batch draws a person with equal chance among the people of the fit, then one of that person's rows with equal chance, with replacement.

**Seeds.** 20261201, 20261202 and 20261203. The library seed is set before a model is built, and a generator with the same seed draws the batches. A network forecast is the mean of the three seeds' outputs. No early stopping: every fit runs its full number of updates.

**Threads.** Each fit runs single-threaded with the library's deterministic algorithms (the numerical libraries are limited to one thread before they load), inputs in 64-bit and network arithmetic in 32-bit; eight processes run side by side on CPUs 8 to 15.

**Budget.** 28 arm-and-mask fits: M1: 1, 2, 2d, 2s, 2r, 7; M2: 1, 2, 3, 3d, 3s, 3r, 3p, 3h; M6: 1, 6, 6d, 6s, 6r; M2(h) for h = 1, 4, 8: 1, 2, 3. With the small network chosen, each takes 5 folds × 2 penalties × 3 seeds plus 3 final fits: 924 fits. With the sequence model chosen, 5 folds × 3 seeds plus 3 final fits: 504 fits. The family choice adds 30 small-network and 15 sequence-model fold fits. Ridge needs no budget. Nothing else is tuned.

**Export.** Final network weights are written as NumPy arrays. Scoring uses a NumPy forward pass, checked against the library within 1e-4 ms on every 25th mask row before the freeze.

## 13. Model choice inside the development people

All choices are made inside the 42 development people with the five folds: fit on four folds, forecast the fifth, and take each person's RMSE over their rows of the mask. The fold error of an arm is the mean of these RMSE values over the development people who meet the person rule on that mask.

1. **Family,** decided once from arm 3 on M2 at h = 2 s: ridge, unless the small network's fold error is at most 0.99 times ridge's; the sequence model replaces the winner only if its fold error is at most 0.99 times the winner's. Every arm, twin and control then uses that family. The fold errors of the other families for arm 3 are reported as development facts.
2. **Penalties,** for each arm and mask separately: ridge's k and the small network's L2 penalty by lowest fold error. A tie (equal as computed in 64-bit) goes to the larger penalty.
3. **Final fits** of every arm use all development people who meet the person rule on that mask.
4. **Ridge as a descriptive family.** If the chosen family is not ridge, ridge is also fitted for arms 1 and 2 on M1 and arms 2 and 3 on M2, and scored on test people as a descriptive row.

Fold tables are published and labelled as fold errors on development people. They are not test results.

## 14. Development checks, numbers set at S2, and gates before the freeze

Every check runs on development people's files only, at stage S2, before any test or transfer-test file is fetched. Each number is set by the rule written here and recorded in `FREEZE.json`. A rule that has to change makes a revision of protocol version 1, admitted again before the freeze while the test and transfer-test people stay unfetched; it keeps the C0 TAG and allocation, so the development people stay the same, and it is a numbered deviation that names the new SHA-256 of every changed file (section 7, "Repairs after the seal").

**Before any check.** S2 stops if `PROTOCOL.json` lacks the lead's answer or its date for any of L1 to L11, or records an answer other than the one the code implements (`pipeline/constants.py`, `LEAD_ANSWERS`; section 26). S2 also compares every protocol, plan and code file with the seal C0 commit named in `ALLOCATION.json` and stops if a file differs and `DEVIATIONS.md` does not name its SHA-256; the files that differ are listed in `FREEZE.json`.

**Order.** C-code; C-interp; C-reach (which sets g); C-detect; C-length; masks and C-mask; folds, family and penalties; final fits; gates; operating characteristics; freeze.

**C-code, missing codes, plausible ranges and the pupil's gaps.** For each stream (ECG, belt, pupil, head x, y, z), the share of samples that are not finite, zero, or equal to each code of section 8. A further code is any single finite value that occurs in runs of at least 13 samples (0.1 s) in more than half of the development people and, for each of them, lies outside the 0.1 to 99.9 percentile range of that person's other values of the stream (finite, not a fixed code, for the pupil above 0, and the candidate value itself left out, so that a frequent code cannot widen the range that should exclude it). For the pupil and each head axis, the plausible range is [A − W, B + W], where A and B are the medians over development people of each person's 2nd and 98th percentiles of the stream's finite samples (above 0 for the pupil, fixed codes excluded) and W = B − A. Pupil gaps: each development person's share of missing pupil samples and their blink rate (runs of 11 to 64 missing samples per minute), under the codes and ranges just set. Rule: if the median blink rate over development people is below 1 per minute, or their median missing share is below 0.25%, the raw pupil file is treated as filled and C-interp's consequence for the pupil applies. The descriptor's 32% is the corrected share of the derived pupil file, which includes saccades and 100 ms on each side of every event; it is not comparable with the share of samples missing in a raw file and does not set this threshold. People watching a screen usually blink several times a minute, so a median below once a minute would mean that blinks do not appear as gaps. Codes and ranges are set before any other number.

**C-interp, filled stretches.** A stretch filled with a straight line (or a constant) carries the value at the end of a gap back into it, which is later information. It is found relative to the stream's own noise floor, not to the printed digits: after resampling, a filled line is no longer exactly straight, but it is far smoother than any noise a sensor leaves. For each development recording and each stream (ECG, belt, pupil, head x, y, z), on its valid samples:

1. For every window of 17 consecutive valid samples (0.13 s), s is the RMS of its 15 second differences.
2. The fill level is ε = max(1.5 × 10^(−5) × L, 2q), with q = 10^(−d) the print step (d the largest number of decimals printed in the file's column) and L the level: for the pupil and the head, the median absolute value of the recording's valid samples; for the ECG and the belt, the median absolute difference of the valid samples from their median. A straight line stays below ε after a common resampler and after printing: on invented data, the ripple that a 32/125 polyphase filter leaves on a line is at most 1.06 × 10^(−5) of the level, linear interpolation to 2,048 Hz followed by decimation leaves almost none, and rounding to the print leaves about 0.7q. The level term is there for the eye tracker's resampling from 500 Hz: the phases of a polyphase filter differ slightly in gain, so its ripple on a line grows with the value itself. The ECG and the belt were recorded at 2,048 Hz, 16 times 128 Hz; brought to 128 Hz by a decimation by that integer factor, they keep no ripple on a line, because a decimation applies a single filter phase (section 25 states what follows if they were resampled otherwise). Their level is therefore taken about the median, so that a DC offset, which carries no signal, does not raise ε: with L the median absolute value, an invented belt with 0.5 µV of noise could not be checked at an offset of 2 mV or more.
3. A window is clean if its first differences are not all 0, s ≥ ε, and it shares no sample with a window below ε or with a window of equal values. The recording's floor ν is the 25th percentile of s over the clean windows. Fills whose roughness is below ε, and their edges, are thus kept out of ν, whatever share of the recording they cover, and ν stays at the noise floor while at least a quarter of the clean windows are quiet. Fills whose roughness is at or above ε, which a resampler leaves when its ripple on a line exceeds ε, count as clean windows; where they make up about a quarter of the clean windows or more, they pull ν down towards their own roughness. (The third draft's reference, the 75th percentile of s over all windows, measured the waves of an ECG or the transients of a pupil rather than their noise, so quiet stretches of real, unfilled streams fell below the threshold.)
4. For the belt, the pupil and each head axis, the stream's floor ν_S is the median of ν over the stream's development recordings, and each recording is tested against the reference ν* = max(ν, ν_S): heavy fills cannot pull a recording's reference below its stream's floor. The ECG keeps ν* = ν: quiet stretches between its waves fall below a raised reference (invented ECGs tested against a floor 2 to 4.9 times their own had up to 6.3% of their samples flagged), and the ECG under C-interp is reported only.
5. The test can decide if ν ≥ 10ε, that is, ν at least 20 print steps and at least 1.5 × 10^(−4) × L, and, for the belt, the pupil and the head, ν ≥ 0.2 ν_S: a recording whose floor is below a fifth of its stream's cannot be told from one whose floor heavy fills have pulled down. Then a window is too smooth if its first differences are all 0 or s < 0.1ν*, which is at most half of the recording's own floor; where the test cannot decide, only windows of exactly equal values are found.
6. A stretch is a maximal run of samples covered by too-smooth windows. A stretch of at least 33 samples (0.26 s, longer than the guard gap) counts as filled, whether its values slope or stay flat: a flat run holds its source sample at one end, so a forward hold of the value before a gap and a backward fill with the value after it give the same values and cannot be told apart.

Rules, per stream: **interpolated** if filled stretches cover more than 1% of the valid samples in more than a fifth of development people; **cannot be checked** if the noise test cannot decide in more than half of the recordings of more than a fifth of development people. Consequences: the pupil interpolated, not checkable, or filled by C-code's rule: the pupil and blink inputs leave block E, and P2 is asked of head movement; the head (any of x, y, z) interpolated or not checkable: the head inputs leave E; either way arms 3p and 3h are dropped. Both pupil and head: return to the lead. The belt interpolated or not checkable: return to the lead. A belt that cannot be checked would otherwise stay in block B unexamined, and a belt fill carries later breathing into the inputs of arm 2 but not into those of its delayed or swapped twins, so it would favour P1; the amplifier has no tracking loss and the descriptor names no filling of the belt, but it mentions missing data in the ECG for some participants, and the ECG and the belt share the amplifier. The ECG interpolated or not checkable: reported only, because block H reads the ECG only through the detector, and a straight stretch has no QRS energy, so a fill cannot place a beat (beats lost in a fill would show in C-detect). The outcome states every stream removed and every stream reported only.

**How the rule was tested** (section 27, invented data only).

| Invented signal | Result |
|---|---|
| 500 Hz signals with gaps filled by straight lines with 100 ms on each side (as the descriptor says of the derived pupil file), resampled to 128 Hz by a polyphase filter of the common kind and by linear interpolation to a 2,048 Hz clock followed by decimation, printed with 12 or 17 significant digits or 4 decimals; about 7% and about 30% of the samples filled | fills found: more than 3% and more than 25% of the samples flagged |
| The same signals with their gaps left as zeros | nothing flagged |
| An ECG at 2,048 Hz with P, QRS and T waves and quiet TP segments, 0.25 to 2 µV of noise, with and without 3 µV of 60 Hz hum and an offset of 15 or 50 mV, resampled to 128 Hz | at most 0.5% flagged (the third draft's rule: about 2%); with the level about the median the test decides in every case, and a 60-sample straight fill is found |
| A pupil with saccade-like transients of 2% to 13% of the level, 20 or 40 ms long, every 0.15 to 0.5 s, on noise of SD 0.5 or 1.5 at 500 Hz | nothing flagged (the third draft's rule: up to 75%); the same pupil with its blinks filled: found |
| A head-like stream at level 600 | noise of SD 0.1 at 500 Hz: the test decides, finds fills and flags nothing unfilled; SD 0.05: it cannot decide (reported as not checkable) |
| A pupil at level 3,000 with noise of SD 3.0 at 500 Hz, resampled by a polyphase filter to 2,048 Hz and then decimated by 16, which leaves a ripple of 6.6 × 10^(−5) of the level on a line (above ε); four people about 7% filled, one about 30% | against its own floor ν the 30% recording passes (0% flagged); against the stream's floor all five people are over 1%, so the pupil counts as interpolated |
| Unfilled belt-like (15 mV offset, 0.5 µV of noise), pupil-like and head-like recordings tested against a stream floor 1 to 4.9 times their own | nothing flagged; at 5.1 times their own, not decidable |
| A belt with 0.5 mV of breathing, offsets of 0, 2, 15 and 50 mV and 0.5 µV of noise, decimated from 2,048 Hz by 16; five people unfilled and five with eight straight 1 s fills each | decidable at every offset; unfilled: nothing flagged; filled: all five people over 1%, so the belt returns to the lead (the fourth draft's level, the median absolute value, could not decide from 2 mV on) |

On the same data the earlier drafts' rule (second differences within ±2q) found none of the polyphase-resampled fills.

**C-reach, the reach of the resampling, and the guard gap.** A filter that uses later samples leaves ringing before a step, such as the start of a gap. Around every run of at least 13 samples (0.1 s) of missing samples (for the ECG and the belt, of missing or exactly 0 samples) that follows at least 128 valid samples (1.0 s): d2(i) = x(i) − 2 x(i − 1) + x(i − 2) is the second difference; m and r are the median and 1.4826 times the median absolute deviation of d2 over the samples 128 to 65 before the run's first sample; the edge length is the distance from the run's first sample back to the furthest of the 64 samples before it whose d2 lies more than 4r from m (0 if none). Second differences ignore slow drift of the signal. A person's reach for a stream is the 90th percentile of their edge lengths, in seconds; a stream's reach is the median over development people with at least 10 runs, and a stream with no such person is reported as not measurable. The mean profiles of |d2 − m| / r over the 64 samples before onsets and after offsets are reported: a symmetric filter leaves the same profile on both sides, while an eyelid closing before a blink shows only before.

The ECG and the belt seldom have gaps, so their anti-alias transition is also estimated: in each development recording, the Welch spectrum (segments of 1,024 samples), its median level over 30 to 50 Hz, and the lowest frequencies above 50 Hz (58 to 62 Hz left out) at which it falls 3 dB and 20 dB below that level. If both are found in more than half of a stream's recordings, the medians f3 and f20 give an implied reach of 3 / max(f20 − f3, 0.125 Hz) seconds, because a windowed-sinc filter with that transition width reaches about that far on each side; it enters R as a stream reach. A transition wider than the band up to 64 Hz shows no long filter and adds nothing.

R is the largest reach found. Rule: g = max(0.25 s, R + 0.10 s), rounded up to a multiple of 0.05 s, the same for every stream, arm and mask; t0 follows (section 9). If nothing is measurable, g = 0.25 s, and the outcome says that the reach could not be measured. If g is above 1.0 s, return to the lead. On invented data the edge rule gives 0 for gaps without a filter and about 0.07 s for a polyphase resampler of the common kind, unaffected by drift (section 27). The rule may overstate the reach, because the eyelid can cover the pupil before a blink is detected; a larger g only makes every arm's forecast less fresh. At h = 2 s a valid target interval starts after t, typically 0.8 s or more after it, so a reach shorter than that cannot carry the target into an input.

**C-detect, our beats against the reference peaks.** Our detector runs on each development recording. Each reference peak from 16 s to the end of the recording is matched to the nearest detected beat within 0.1 s. Per recording: the share of reference peaks missed, the share of detected beats without a match (extra), the median and interquartile range of the time difference, and its drift (least-squares slope over the recording, ms per minute). Repair rule: if more than 2% of beats are missed or extra in more than a fifth of the development people, the detector is repaired using development data only; the repair is a numbered deviation, and the check runs again before the freeze. A median offset is reported, never corrected.

**C-length, the time base across people.** For each experiment, session and video, the median n over development recordings; a recording is off if |n − that median| > 128 samples (1 s). The distribution of n − 128 D is reported. If more than a fifth of development recordings are off, the files may not all start at the video start: the swapped twins and arm 7 are then dropped at the freeze, P1 and P2 rest on the reference and the delayed twin, the operating characteristics are simulated with those two comparisons, and both editions of the outcome say so.

**C-mask, the assessable share.** For each mask, the share of development people who meet the person rule. P(fewer than 24 of 30 assessable test people) is computed as a binomial tail at that share and recorded; if it is above 10%, the freeze says in advance that the verdict may read Not assessable (for orientation: 0.026 at a share of 0.90, 0.073 at 0.875, 0.15 at 0.85). If the share for M1 or M2 is below 0.8, return to the lead.

**Development facts reported.** The belt's autocorrelation at a lag of 16 s (median over development people); the rows each quality rule removes; each person's rows per mask; the family fold errors; the chosen penalties.

**Gates.** If one fails, no test or transfer-test person's file is fetched.

1. **Sensitivity gate.** On M1, the Hodges-Lehmann estimate of the development people's fold values of L = ln(RMSE(arm 1) / RMSE(arm 2)) is at least T_ref = ln(1/0.98). If it is not, the fault is looked for with development data only; if none is found, the outcome "pipeline not sensitive" is published and no test person is fetched.
2. **Causality test.** For each development person, the rows of the union of the person's masks are put in order of session, stim and j, and up to 200 are drawn by `numpy.random.default_rng([20261206, N, S]).choice(number of rows, size=min(200, number of rows), replace=False)` (N, S, session, stim and j as in section 11). For each drawn row, with E = floor((t − g) × 128) the last sample stamped at or before t − g, every sample after E of every stream of the person's recording, and of the partner's recording, is (a) replaced by noise from `numpy.random.default_rng([20261206, N, S, session, stim, j])` (for the partner, its own N, S, session and stim), normal with the raw stream's mean and SD over the finite samples of the scaling interval, and (b) cut off. Every input of every block (present, delayed, shuffled, partner's, and their series when the sequence model is chosen) must stay within 1e-9 in its own units, and every forecast of every arm and mask within 1e-6 ms; a computation that fails because removed samples are missing is a failure. The same test runs on test and transfer-test people at S3, before any error is computed. People are tested side by side in eight single-threaded processes; a person's record is the same as in one process. The tests (section 27) plant a dependence on a sample after E into each of the present, delayed, shuffled and partner's blocks of invented recordings, one at a time, and check that the test finds each.
3. **Export check** (section 12).
4. **Tests on invented data** pass (section 27).

**Operating characteristics (recorded, not gates).** From the development people's fold values of each verdict's comparisons (reference, delayed twin and swapped twin; reference and delayed twin alone when C-length drops the swapped twins), kept as one vector per person: n ~ Binomial(30, that verdict's C-mask share), a draw below 24 counting as Not assessable (neither Supported nor Bounded no); n people drawn with replacement; a normal jitter of SD 1e-9 that only breaks ties; a shift model that adds to every reference component the amount that moves its pseudo-median to δ and leaves the twin components (two, or one) as they are; the labels of section 15 with the verdict alone at level 0.05, and Holm's worst case (level 0.025) reported apart; 20,000 replicates per point; seeds `numpy.random.default_rng([20261205, verdict, point])`, verdict 1 for P1 and 2 for P2, point 0 at the fold values, 1 at δ = T_ref, 2 at δ = 0, 3 at δ = 0.3 and 4 to 15 for the steps of the bisection. Recorded: the pseudo-median of each component; P(Supported) at the fold values, at δ = T_ref and at δ = 0; P(Bounded no) at δ = 0; the δ with 80% power, found by bisection over [0, 0.3] in 12 steps (none if P(Supported) at 0.3 is below 0.8); the median half-width of the reference interval. If that half-width exceeds T_ref, the freeze says in advance that the verdict cannot separate 2% from nothing. These values are optimistic, because they come from the folds that chose the family.

**Freeze.** `FREEZE.json` holds: the SHA-256 of the three protocol files, `ALLOCATION.json`, `FETCH-PLAN.json` and every code file; the files that differ from the seal C0 commit, with their SHA-256 (each named in `DEVIATIONS.md`); the SHA-256 of `MEMBERS-D1.json` (the SHA-256 of every development member received); g and t0; the missing codes and plausible ranges; the streams kept in E; whether the swapped twins and arm 7 stand; the detector's version; the family and every chosen penalty; the SHA-256 of every weight file, of the fold tables and of arm 7's template from all development people (`TEMPLATE.json`); the environment's package list; the operating characteristics; the Simple sentences of section 16; a copy of the lead's answers from `PROTOCOL.json`; and the labelling of the results, with the labelling that applies if the causality test fails at S3 (section 22). A separate reviewer checks the freeze before seal C2.

**What S3 and S4 check against the freeze.** S3, before it reads a recording: the three protocol files, `ALLOCATION.json`, `FETCH-PLAN.json`, every code file (`pipeline/statistics.py` and `pipeline/results.py` included) and the lead's answers in `PROTOCOL.json` equal `FREEZE.json`, and so do the weights. S4, before it computes any error: the same check of the folder (without the weights), and `SCORE-LOCK.json` names this `FREEZE.json`, this `QUALITY-REPORT.json`, this `MEMBERS-D2.json` (in the folder and in the stage's data), `CAUSALITY.json` and every forecast file. Any difference stops the stage.

## 15. Scoring, statistics and verdicts

**Per-person error.** RMSE(a, p): the root mean squared error, in ms, of arm a's forecasts of HP(t + 2 s) for person p over p's rows of the verdict's mask. Final fits only.

**Comparison.** For arm a against comparator c: L(p) = ln(RMSE(c, p) / RMSE(a, p)). Positive values favour a. L = 0.0202 means a's error is 2% below c's.

**Estimate, test and interval** (the machinery of the chest and belly track's version 2, chosen here before any data; the lead's answer to L1):

1. HL is the median of the n(n+1)/2 Walsh averages (L_i + L_j)/2, i ≤ j, over the n assessable people; when their number is even it is the mean of the two middle values. It is reported as the typical error ratio exp(−HL) and as a percentage lower error 1 − exp(−HL).
2. W+ is the sum of the ranks of |L| over the people with L > 0. An L exactly 0 is dropped from the ranking and counted as not positive. Tied |L| take mid-ranks, and the null is enumerated over the doubled mid-ranks, which are whole numbers.
3. p = min(1, 2 min(P(W+ ≤ w), P(W+ ≥ w))) under the exact null in which each rank is positive with probability 1/2, enumerated by dynamic programming with 64-bit integer counts. No random number is used.
4. The 95% interval is [w(k), w(N+1−k)], the k-th smallest and k-th largest Walsh averages, with k − 1 the largest c for which P(W+ ≤ c) ≤ 0.025 under the null without ties for n people: k = 82, 90, 99, 108, 117, 127 and 138 for n = 24 to 30. Without ties and zeros, 0 lies outside the interval exactly when p < 0.05.

**A verdict's three comparisons.** For verdict v with arm a, reference r and twins d and s, on the same assessable people: the reference comparison (L_r, threshold T_ref = ln(1/0.98) = 0.0202) and the two twin comparisons (L_d and L_s, threshold T_twin = ln(1/0.99) = 0.0101). If the persistence error were near 50 ms (a guess, not measured), 2% would be about 1 ms. A comparison **passes** if its HL is at least its threshold, its p is below 0.05, and L > 0 in at least two thirds of the assessable people, rounded up (16 of 24, 20 of 30) (the lead's answer to L3).

**Two verdicts, one family.** The verdict's p is the largest of its three p values (intersection-union: every comparison must pass, so no correction is needed inside a verdict). Holm's correction over P1 and P2 at family level 0.05: the smaller p is doubled; the larger becomes the larger of itself and the doubled smaller; both are capped at 1. A Not assessable verdict enters with p = 1 (the lead's answer to L2: both questions are answered, and P2's "no" is read with the belt's own result beside it).

**Assessable people.** A test person is assessable for a verdict if they meet the person rule on its mask and every RMSE of the verdict's arms is finite and above 0. One set of assessable people serves the three comparisons of a verdict.

**Labels,** tried in this order:

1. **Not assessable:** fewer than 24 assessable people.
2. **Supported:** all three comparisons pass, and the verdict's Holm-adjusted p is below 0.05.
3. **Bounded no:** the upper end of the reference comparison's 95% interval is below T_ref; for P2 also the sensitivity condition: P1's reference comparison passes.
4. **Not supported:** anything else. The label names each condition that failed: the reference comparison; the delayed-twin comparison; the swapped-twin comparison; the correction for two verdicts (all three comparisons pass, but the adjusted p is 0.05 or more); for P2, the sensitivity condition (the interval lies below T_ref, but P1's reference comparison does not pass).

**What the labels mean.**

| Outcome | Meaning |
|---|---|
| P1 Supported | For seated adults like these, the typical person's 2 s heart-period forecast error with the belt is estimated at least 2% below that with the heart's own beats alone, at least 1% below that with the belt read 16 s earlier, and at least 1% below that with another viewer's belt; each test finds a difference, and the belt helps at least two thirds of the people in each comparison. |
| P2 Supported | The same for the eye tracker, beyond the heart's own beats and the belt. |
| Not supported, reference | The added signal was not shown to lower the error by the 2% that counts. |
| Not supported, delayed twin | The gain was not shown to come from the present moment: the block read 16 s earlier did about as well. |
| Not supported, swapped twin | The gain was not shown to be personal: another viewer's block at the same moment of the same video did about as well, so the gain may be what the video does to everyone. |
| Not supported, correction | Each comparison passed on its own, but not after the correction for asking two questions. |
| Bounded no | The whole 95% interval of the reference comparison lies below 2% lower error: the signal is estimated to add less than the smallest effect that counts. It does not say that the signal adds nothing. |
| Not supported, sensitivity (P2) | P2's interval lies below 2%, but the belt's own gain was not shown on these test people, so it is not read as a bound: the pipeline may have been insensitive. |
| Not assessable | Too few test people could be scored. |

**The design's labels.** "Adds, current and personal" is Supported here; "adds, but not shown to be current" and "not shown to be personal" are Not supported naming the delayed-twin or swapped-twin comparison, with the reference comparison reported beside it; "not shown" is Not supported naming the reference comparison; "bounded no" is Bounded no.

**Error rates.** The chance of any false Supported over P1 and P2 is held at 0.05. Supported is not "at least 2% with 95% confidence"; whether the whole reference interval lies above T_ref is reported beside the label. Each Bounded no rests on one end of a 95% interval, wrong at most 2.5% of the time for each verdict.

**One scoring run and a replay.** `results.json` is written once and never re-issued. An independent replay with separate code reads the test and transfer-test members itself and rebuilds from them, with its own code, the targets, the rows of every mask and the assessable lists; it takes only the forecasts from the files locked at S3, recomputes every error and every statistic, and must agree within 1e-9 ms on every per-person error and give identical labels. A disagreement becomes a numbered deviation, and `results.json` is not re-issued.

## 16. Rows beside each verdict, equal prominence and fixed sentences

**Mandatory rows,** beside each verdict with the same prominence as its label, and carrying no label:

- **Counts** over the assessable people: the arm helped (L_r > 0); the arm was at least 2% worse than the reference (L_r ≤ −T_ref); the arm's forecast was worse than persistence (RMSE(a) > RMSE(arm 0)). Each with an exact Clopper-Pearson 95% interval, computed with NumPy and the standard library only.
- **Errors in ms:** the mean and median RMSE of arms 0 and 0t, the reference, the arm and both twins.
- **Size in ms:** the HL of RMSE(r) − RMSE(a), with its Walsh interval.
- **Each twin comparison in full:** HL, 95% interval, p, and the count with L > 0.

**Equal prominence.**

1. The outcome's first paragraph gives P1 and P2 side by side, each with its label, its reference estimate and interval, its twin estimates, its counts and its errors in ms, whatever the labels. Neither verdict is put before the other in a title or a summary because of its label.
2. A Not supported or a Bounded no is stated as plainly and as early as a Supported.
3. The twin comparisons stand beside the reference comparison in every summary: "adds" is never stated without whether it was shown to be current and personal.
4. S1 is reported after P1 and P2, marked secondary, and never used to restate them.
5. Absolute errors in ms stand beside every relative figure.
6. Descriptive rows and flags are named as such and never stated as verdicts.

**Fixed sentences.** The freeze holds the Simple sentence of each outcome (`PROTOCOL.json`, `simple_sentences`): one lead sentence per verdict and label, one reason sentence per failed condition, and a template per verdict filled in at stage S4:

> For the typical seated adult like these, the 2-second heart-period forecast with {signal} had an estimated {size} {lower/higher} error than {reference} (95% interval {interval}); {signal} helped {a} of {n} people, made the error at least 2% worse for {b}, and the forecast was worse than repeating the last beat-to-beat interval for {c}. Against the same model fed {signal} from 16 seconds earlier the error was {size_d} {lower/higher}, and against {signal} of another person watching the same video it was {size_s} {lower/higher}.

The outcome's first sentence: "The chest-belt question (P1) reads {label 1} and the eye-tracker question (P2) reads {label 2}." The transfer sentence: "The secondary transfer check, which cannot change either answer, reads {label} for attentive viewing and {label} for distracted viewing, in other people without a belt."

## 17. Secondary verdict S1: transfer to other people without a belt

The final fits of arms 1, 6, 6d, 6s and 6r (M6, development people of experiments 4 and 5) are applied unchanged to the transfer-test people of experiments 2 and 3, with every number set at S2 (g, missing codes, streams kept). The swapped twin's partner is the next transfer-test person in key order within the same experiment, wrapping round, whose same recording was fetched and passed the integrity checks. If a root member or licence statement of experiment 2 or 3 differs at D2, no transfer-test member is fetched and S1 is reported as not run (section 21).

S1 is judged separately for attentive viewing (session 1) and distracted viewing (session 2: all the videos watched again, in the same order, while silently counting backwards from a random prime number in steps of 7, as the READMEs of experiments 2 and 3 say). In each condition: the person rule on M6 within that session's recordings; floor 20 of 24; the comparisons of arm 6 against arm 1, 6d and 6s with the thresholds of section 15; each condition's p is the largest of its three; Bonferroni over the two conditions, so that Supported needs that p below 0.025; 97.5% intervals (k from a tail of 0.0125: 46, 52, 58, 65 and 73 for n = 20 to 24); the count rule two thirds, rounded up. The labels follow section 15; Bounded no needs the upper end of the 97.5% interval below T_ref and P1's reference comparison passing.

S1 cannot change P1 or P2. It changes several things at once: the people, the video set, the screen and display, the condition (one is mental arithmetic, during a second viewing of the same videos), and the belt is absent, so head position may stand in for breathing. The missing codes and C-interp decisions come from experiments 4 and 5.

## 18. Descriptive results

These carry no label. Intervals are exact 95% Walsh intervals unless said otherwise.

1. Absolute RMSE in ms of every arm, mean and median over the assessable people.
2. The horizon curve: arms 0, 1, 2 and 3 at h = 1, 2, 4 and 8 s on M2(h): arm 2 against arm 1, arm 3 against arm 2, and each against arm 0. At h = 1 s the target interval may begin before t.
3. P1's and P2's comparisons within experiment 4, within experiment 5, and within each session.
4. Arm 7 against arm 1 on the rows where the template exists; arm 6 against arm 1 on test people; arms 3p and 3h against arm 2.
5. The shuffled twins: each arm against its shuffled twin, and each shuffled twin against the reference.
6. Ridge for arms 1, 2 and 3 when it is not the chosen family (section 13).
7. The design's statistic: for each comparison of P1 and P2, the mean over people of d = 100 (1 − RMSE(a)/RMSE(c)), with a paired bootstrap that resamples people within experiment, and the count of d > 0. `U = numpy.random.default_rng(20261205).random((10000, 30))`; with the assessable people ordered by experiment (4, then 5) and subject label, resample b draws, for experiment 4 with m4 people, positions floor(U[b, j] × m4) for j = 0 to m4 − 1, and for experiment 5 with m5 people, positions floor(U[b, m4 + j] × m5); the 95% interval runs from the 2.5th to the 97.5th percentile by `numpy.percentile` with its default method. Labelled "design's statistic, no verdict".
8. Robustness of the reference comparisons: the 20% trimmed mean of L (floor(0.2 n) people dropped at each end), and the label recomputed without the two largest L and without the two smallest L (with Holm against the other verdict's unadjusted p and without the floor).
9. The development facts of section 14, the rows each quality rule removes, and the assessable lists.
10. For the development, test and transfer-test groups: counts by sex and the median and range of age, from `participants.tsv`, never per person.

A method tried after a test result has been seen is a new method and is labelled exploratory.

## 19. Flags

Flags never change a label. Each is reported beside every result.

- **Sensitivity not shown.** P1's reference comparison does not pass on the test people. It blocks a Bounded no for P2 and for S1 (sections 15 and 17).
- **Gain without timing.** For a verdict, the lower end of the 95% Walsh interval of ln(RMSE(r) / RMSE(shuffled twin)) is above 0: the person's own block, read at a random earlier moment, already helps. The gain may then rest on slow or person-level properties of the block rather than on its timing, or on a fault.

## 20. Stages and seals

| Stage or seal | What happens | What it opens |
|---|---|---|
| **C0** | One public-main commit adding `models/heartbeat-ahead/` with exactly these files and no other: `.gitattributes` (`* -text`, so that git keeps the bytes that the SHA-256 and blob gates check), the three protocol files (with the admitted SHA-256 of `PROTOCOL.json`), `NOTICE.md`, `DEVIATIONS.md` with no deviation, `FETCH-PLAN.json`, `make_fetch_plan.py`, `allocate.py`, `fetch.py`, `run.py`, `timing_probe.py`, `TIMING-PROBE.json`, `pipeline/*.py` (13 files) and `tests/*.py` (11 files), without cache files. Pushed by the lead after the admission review, once the record has been read again that day (section 5). No recording byte exists before this. | The allocation. |
| A | `allocate.py`, run once, writes `ALLOCATION.json` from the SHA-256 of `PROTOCOL.json` at C0. A separate reviewer recomputes it with code of their own and checks that TAG equals the SHA-256 of the admitted `PROTOCOL.json` named in the admission record. | |
| **C1** | `ALLOCATION.json` on the public main branch. | The development people's members. |
| D1 | A dry run, then `fetch.py --stage D1`: 798 member requests for the 42 development people and 5 pin requests (section 21). | |
| S2 | The lead's answers and the comparison with the seal C0 commit (section 14); then in the order of section 14: reading, quality, the development checks and numbers, folds, family, penalties, final fits of every arm, gates, operating characteristics, `FREEZE.json`. A separate reviewer checks the freeze, rerunning the reading, the masks, C-detect and the ridge fits of arms 1 and 2 with code of their own. | |
| **C2** | `FREEZE.json`, `MEMBERS-D1.json`, weights, fold tables and the S2 record on the public main branch. | The test and transfer-test people's members. |
| D2 | A dry run, then `fetch.py --stage D2`: 570 member requests for the 30 test people, 630 to 751 for the 24 transfer-test people (fixed by the allocation; about 693 expected), and 9 pin requests. | |
| S3 | Checks of the folder and the weights against `FREEZE.json` (section 14); reading and integrity; the quality report with the masks and the assessable lists, written and hashed before any forecast; the causality test (`CAUSALITY.json`); the forecasts of every arm with each person's rows and targets, written privately; `SCORE-LOCK.json` with the SHA-256 of the quality report, the causality record, the freeze, every forecast file and `MEMBERS-D2.json`, and whether the causality test passed. No error is computed. | |
| **C3** | `QUALITY-REPORT.json`, `SCORE-LOCK.json` and `MEMBERS-D2.json` on the public main branch. | Scoring. |
| S4 | Refuses until C3 is public: the tip of the public main branch (`git ls-remote`) must equal the fetched local copy, and `FREEZE.json`, `QUALITY-REPORT.json`, `SCORE-LOCK.json` and `MEMBERS-D2.json` (and `DEVIATIONS.md` if the causality test failed) in that commit's tree must equal the folder's blob for blob. Before any error: the folder against `FREEZE.json` and the files of S3 against `SCORE-LOCK.json` (section 14); a failed causality test needs its deviation (section 22). One scoring run: every error, P1, P2, S1, the rows of sections 16 to 19, and the causality record; `results.json` written once, with the labelling recorded in `FREEZE.json`. Independent replay with separate code (section 15). Technical and Simple editions of the outcome, each read by a separate reader. | |
| **C4** | `results.json`, the per-person error tables (experiment and subject labels, no participant columns) and both editions of the outcome. | |

The lead pushes each seal. The labelling of the results is "held-out test under protocol version 1"; if the causality test failed at S3, it is "held-out test under protocol version 1, with a failed causality test at stage S3 (a numbered deviation)". Both are fixed here and in `FREEZE.json`; stage S4 copies the one that applies and writes no label of its own.

## 21. Fetch lease and downloader

The lease is fixed here. Nothing outside it is fetched.

**Host and addresses.** Only `zenodo.org`: the record `https://zenodo.org/api/records/24024314` and the archive addresses `https://zenodo.org/api/records/24024314/files/experimentN.zip/content` for N = 2 to 5, read by byte range. No redirect is followed; a redirect halts the stage.

**Members.** For each eligible person and each complete recording, the members of section 7: nine in experiments 4 and 5, seven in experiments 2 and 3. `FETCH-PLAN.json` lists, for every eligible person, each member's name, local-header offset, last byte, compressed and uncompressed size, CRC-32 and method, and the joined byte ranges. The plan script writes it at C0 from the four pinned central directories alone. Its member and range lists are pinned by a digest: the SHA-256 of `json.dumps({experimentN: {sub-XX: {"members": [[name, offset, last_byte, compressed_size, size, crc32, method], …] in offset order, "ranges": [[first, last], …]}}}, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` over all eligible people, CRC-32 as eight lower-case hex digits: `8603afc4e747bac6f442e86ec24e58611efe9027cf6a8942b164780e819dc45b`. The protocol writer computed this digest with code of their own from the pinned central directories, and found the preparation's plan equal for every person.

**Joining.** Spans of one person are joined into one range where one ends exactly where the next begins. In experiments 4 and 5 this gives exactly 19 ranges per person. In experiments 2 and 3 two ranges are also joined when every member between them is a JSON sidecar or an empty directory entry; those members are fetched and never decoded. No range spans a member that holds samples of another kind (EOG, gaze, EEG, derived files).

| Stage | People | Member ranges | Bytes |
|---|---|---|---|
| D1 | 42 development (20 of experiment 4, 22 of experiment 5) | 798 exactly | about 436.5 MB (424.1 to 448.0 MB by who is drawn) |
| D2, test | 30 (14 and 16) | 570 exactly | about 312.3 MB (298.3 to 321.3 MB) |
| D2, transfer test | 24 (12 of experiment 2, 12 of experiment 3) | about 693 (630 to 751) | about 352.4 MB (329.9 to 371.8 MB) |

Over all eligible people the plan holds 739, 814, 798 and 912 ranges (331,814,244; 455,383,480; 401,118,094 and 535,654,922 bytes) in experiments 2, 3, 4 and 5. About 1.1 GB is fetched in all.

**Pin requests per stage.** Before any member: the record (1 request); the last 98 bytes of each archive the stage uses (D1: experiments 4 and 5; D2: all four); and root members. In D1: bytes 0 to 919 of experiments 4 and 5 (`.bidsignore` and `dataset_description.json`), so that no participant table is fetched before the freeze. In D2: the root-metadata range of each archive, bytes 0 to 17,345 of experiment 4, 0 to 17,646 of experiment 5, 4,019,202,716 to 4,019,204,687 of experiment 2 and 5,797,431,049 to 5,797,432,990 of experiment 3 (the members listed in section 5). So 5 pin requests in D1 and 9 in D2. Checks: the record's canonical SHA-256 equals the pin and its licence is `cc-by-4.0`; each tail's SHA-256 equals its pin; each root member's local header, method, sizes and CRC-32 equal the plan, and each `dataset_description.json` is valid JSON with `"License": "CC BY 4.0"` (anything else counts as a licence difference). A difference in the record, a tail, or a root member or licence statement of experiment 4 or 5 stops the stage before any member request. A difference in a root member or licence statement of experiment 2 or 3 at D2 stops only the transfer part: no transfer-test member is requested, the test people's members are fetched, and S1 is reported as not run. (The four `dataset_description.json` members are all 792 bytes and the four `participants.json` members share one CRC-32, which suggests one template. Those of experiments 2 and 3 were read before admission under L10 and say `"License": "CC BY 4.0"`, with CRC-32 values equal to the plan, so a difference at D2 would mean that the archive changed.) If the record shows a newer version (`is_last` false), the stage continues on version 1.2 and the fact is reported.

**Request bound.** P is the stage's planned number of requests to the data host: member ranges plus pin requests, 803 for D1 and 1,209 to 1,330 for D2, fixed in `ALLOCATION.json`. On status 429 or 5xx, a dropped connection or a short body, a range is asked again after the time the server names (or 60 s), doubled at each repeat: at most 3 times per range and 20 times in a run; three failures in a row stop the run. So one run makes at most P + 20 requests.

**One resume (the lead's answer to L11).** A halted stage may be resumed once with the same downloader, under fixed conditions, and the resume is then not a deviation:

1. The stage has stopped (a halt, or a run that ended without completing).
2. Before the resume, the lead records the decision in `RESUME-DECISION.json` in the stage's directory: `"decision": "resume"`, who decided (`by`), the reason, and the UTC time (`YYYY-MM-DDTHH:MM:SSZ`), which must be after the halted run's end and not in the future. The downloader records the end of every run however it stops (a halt, an error it does not catch, or an interrupt); for a process killed before it could record one, the end is the last time the run saved its state.
3. The downloader refuses unless that record is there, and checks the SHA-256 of every file already received against the stage record; any difference refuses the resume and returns to the lead.
4. It reads the pins again and asks only for ranges not yet received and checked.

Both runs together make at most P + S + 40 requests, S being the stage's pin requests. The resume, the lead's record and the count of files checked are kept in the stage record. A second halt returns to the lead.

**Response checks.** The status and headers are checked before any body byte is read. A range must answer status 206 with a `Content-Range` equal to the requested range and the archive's size, a `Content-Length` (when sent) equal to the range's length, and a body of exactly that length. Status 200 to a range request (the whole archive), or any redirect, closes the connection before any body byte is read, keeps nothing and halts; the record request expects status 200. Each member in a range: local-header signature; name, method and compressed size equal to the plan; stored data, or inflated data, of exactly the uncompressed size; CRC-32 equal to the plan. A member that fails is asked again once (counted as a repeat); if it fails again, its recording is dropped and listed. The SHA-256 of each range body and of each member's uncompressed bytes is recorded.

**Pacing.** One connection, one request at a time, at least 3 s between requests (Zenodo's response header showed a limit of 133 per minute), and a user agent that names the project's public repository. About 40 minutes for D1 and 64 for D2.

**Logging.** A line in the private request log before every request (UTC time, address, byte range) and one after it (status, bytes, SHA-256 of the body). The destination and the log are outside the repository; each stage writes into its own new directory; code that reads the files lives elsewhere and runs with `python3 -I`.

**Gates.** D1 opens only if `PROTOCOL.md`, `PROTOCOL-SIMPLE.md`, `PROTOCOL.json`, `DEVIATIONS.md`, `FETCH-PLAN.json`, `ALLOCATION.json`, `allocate.py` and `fetch.py` are on the public main branch byte for byte as in this folder; `ALLOCATION.json` names the seal C0 commit, that commit is on the public main branch, and the `PROTOCOL.json` in it has the SHA-256 that `ALLOCATION.json` uses as TAG; each of the three protocol files, `allocate.py` and `fetch.py` is byte for byte as in the seal C0 commit, or `DEVIATIONS.md` names its SHA-256 (section 7, "Repairs after the seal"); `FETCH-PLAN.json` has the digest above and the SHA-256 that `ALLOCATION.json` names; and every key, rank, group, fold and stage list of `ALLOCATION.json` follows from TAG and `FETCH-PLAN.json`, recomputed with the `allocate.py` of the seal C0 commit (read with `git show`), so that no later change to `allocate.py` can change the allocation. D2 opens only if, in addition, `FREEZE.json` and `MEMBERS-D1.json` are on the public main branch byte for byte, and `FREEZE.json` has `"schema": "interoceptomics-freeze/1"`, `"study": "heartbeat-ahead"`, `"protocol_version": 1`, and the SHA-256 of `ALLOCATION.json` and of the three protocol files as in this folder. The gates are evaluated on the local copy of the public main branch (`refs/remotes/origin/main`), which the operator fetches just before the run (the fetch is logged in the stage record): each file is compared blob for blob with the tree of that commit. A real run then asks the public repository once for the tip of its main branch (`git ls-remote`, logged) and refuses unless it equals the local copy. A dry run asks nothing; a run whose local checks fail asks nothing. The list of ranges comes from `ALLOCATION.json` and `FETCH-PLAN.json` alone: a member of a person outside the stage's group, of a reserve person or of experiment 1 cannot be requested, nor at D2 a member of a person listed in `MEMBERS-D1.json` (a person received at D1): the D2 lease refuses such a person before any request. The run stops if less than 5 GB of disk is free. The gates guard against mistakes; they do not stop a person who edits the script, and the reviews are the check on that.

## 22. Stop rules and deviations

| If | Then |
|---|---|
| A pin or a licence statement differs at a stage (except as below) | The stage stops before any member request; the difference is reported; return to the lead. |
| A root member or licence statement of experiment 2 or 3 differs at D2 | No transfer-test member is fetched; S1 is reported as not run; P1 and P2 go on. |
| S2 finds that `PROTOCOL.json` lacks the lead's answer or its date for one of L1 to L11, or records an answer the code does not implement | S2 stops before any check. |
| S2 finds a protocol, plan or code file that differs from the seal C0 commit and is not named, with its SHA-256, in `DEVIATIONS.md` | S2 stops before any check. |
| A rule of section 14 has to change | A revision of protocol version 1, admitted again before the freeze; it keeps the C0 TAG and allocation; `DEVIATIONS.md` names the new SHA-256 of every changed file. |
| A wording repair is needed after the freeze | The protocol files are not changed; the repair is recorded in `DEVIATIONS.md` and made in the outcome. |
| A response is not 206 with the requested range; a redirect; status 200 | Halt. |
| The request bound would be passed | Halt; return to the lead. |
| A resume is wanted without the lead's recorded decision, or a file already received differs from its recorded SHA-256 | The downloader refuses; return to the lead. |
| A sealed file differs from the seal C0 commit without a deviation that names its SHA-256; `ALLOCATION.json` does not follow from TAG with the seal's `allocate.py`; or at D2 a person to be fetched has a member in `MEMBERS-D1.json` | The downloader refuses. |
| A member fails its checks twice | Its recording is dropped and listed. If more than 5% of a stage's recordings are dropped this way, return to the lead. |
| Somebody views a test or transfer-test person's data before seal C2 is public | That person is dropped and the event is recorded. |
| A development check says "return to the lead" | Return to the lead before the freeze. |
| The sensitivity gate fails | Look for a fault with development data only; if none is found, publish "pipeline not sensitive"; no test person is fetched. |
| The causality test fails | Before D2: the code is corrected, S2 runs again and the freeze is made again. After D2 (at S3): a numbered deviation in `DEVIATIONS.md` that names the SHA-256 of `CAUSALITY.json`; S4 refuses until that deviation is public, then copies the failing people and rows into `results.json` and labels the results "held-out test under protocol version 1, with a failed causality test at stage S3 (a numbered deviation)". |
| The timing probe predicts more than 3 hours for the sequence model's fits | The sequence model is dropped before C0 (C0 fill-in). |
| A fit at S2 takes more than twice its probe time | That family's updates are halved once for every fit of the family, as a numbered deviation; if still over, the family leaves the choice. |
| Fewer than 24 test people are assessable for a verdict; fewer than 20 transfer-test people in a condition | That label is Not assessable. |
| At S3 or S4 the protocol files, `ALLOCATION.json`, `FETCH-PLAN.json`, the code or the lead's answers differ from `FREEZE.json` (at S3 also the weights); at S4 a file named in `SCORE-LOCK.json` differs | The stage stops before it reads a recording (S3) or computes an error (S4). |
| The independent replay disagrees | A numbered deviation; `results.json` is not re-issued. |

**Deviations.** Any change after seal C0 is a numbered deviation in `DEVIATIONS.md`, with its reason and its UTC time; a deviation that changes a file names the file's new SHA-256, which the downloader's gates and stage S2 look for. The numbers of section 14, set at S2 by their rules, are not deviations; a detector repair is. A method changed after any test result has been seen is a new method: its results are exploratory, and it may be tested only on the reserve people under a new protocol.

## 23. Environment, processors and compute

| Item | Pin |
|---|---|
| Interpreter | CPython 3.14.8 (C0 fill-in) |
| Packages | NumPy 2.5.5, SciPy 1.18.1 (filters) and PyTorch 2.15.0, CPU build `2.15.0+cpu` (networks), with their dependencies: 13 packages in all (C0 fill-in) |
| Package list | The sorted lines `Name==version` of every installed package, one per line with a final newline, as `run.py` writes them into `FREEZE.json`; SHA-256 `653dd800b31602b282ce11188f2e03e7cab50bb7e5d2d84e1740ae84776fee98` (C0 fill-in) |
| How it was built | A virtual environment of this track, installed without network from wheels fetched from the Python package index and the PyTorch index; each fetch was logged and each wheel's SHA-256 checked against the index |
| Processors | CPUs 8 to 15 by `taskset`; eight single-threaded processes; no graphics processor |
| Determinism | Fixed seeds; `torch.use_deterministic_algorithms(True)`; one thread per process, the numerical libraries limited to one thread before they load |

**Timing probe (C0 fill-in).** `timing_probe.py` fitted each family once with its full budget on invented arrays of 129,000 rows (42 invented people; 115 inputs; 64 bins of 8 channels), on one CPU and one thread; its record is `TIMING-PROBE.json`. Measured: ridge 1 s; small network 4 s and 3 s (the two penalties); sequence model 49 s. Predicted on eight processes: 0.13 h for the small network's 954 fits and 0.89 h for the sequence model's 519. The rule drops the sequence model if its fits are predicted to take more than 3 hours; it stays in the family choice.

**Compute estimate.** The causality test was timed once on invented data: one invented person of experiment 4 (six recordings, 1,609 s), 200 drawn rows, and the forecasts of all 28 arm-and-mask fits with three seeds each took 18 s with the small network and 44 s with the sequence model, on one CPU. Run side by side in eight processes (section 14), it takes about 2 or 4 minutes for the 42 development people at S2 and about 2 or 5 minutes for the 54 test and transfer-test people at S3; in one process, as the third draft ran it, about 13 or 31 and 16 or 39 minutes. Reading, features and the development checks: under an hour (estimated). Fits as above. Under 3 hours on eight processes in all; under 8 GB of memory; under 3 GB of private disk for downloads and features.

## 24. What will be published

In `models/heartbeat-ahead/` of the Interoceptomics repository, at the seals of section 20: `.gitattributes`; both editions of this protocol and `PROTOCOL.json`; `FETCH-PLAN.json`; `ALLOCATION.json` and `allocate.py`; the downloader; the code and its tests; `timing_probe.py` and `TIMING-PROBE.json`; `FREEZE.json`, the S2 record and arm 7's template (`TEMPLATE.json`); `MEMBERS-D1.json` and `MEMBERS-D2.json`; the weights as NumPy arrays and the fold tables; the quality report; the score lock; `results.json`; the per-person error tables under the dataset's experiment and subject labels, without participant columns; the Technical and Simple editions of the outcome; `NOTICE.md`; `DEVIATIONS.md`. The lead adds a row to the repository's `RIGHTS.md`.

No recording, waveform, per-sample forecast or participant table is committed. The project's code is under the repository's CC0 1.0 dedication. The weights and results derive from the dataset, which keeps its CC BY 4.0 licence; its attribution stays with them.

## 25. Limits

- **One release, one laboratory.** All people were recorded at one college with one amplifier and one eye tracker. The release was converted from the authors' files (its description says `"DatasetType": "derivative"`), and version 1.2 is weeks old.
- **Who the people are.** Adults aged 18 to 57, many of them students, not screened for health conditions; 8 of 186 were excluded by the authors before release without per-person reasons. Results say nothing about older people, children or patients.
- **What the signals are.** The belt is chest-wall movement in voltage; pupil size is a camera measure; head position partly follows breathing, and a gain from head movement in P2 may still carry breathing that the chest belt misses. None is a nerve recording.
- **Undocumented processing.** The resampling filter and the residual error of the clock join are not documented. The development checks measure what the released files can show; they cannot exclude every look-ahead. C-interp cannot see: a fill shorter than 0.26 s; a fill in a recording that is not decidable (ν below 1.5 × 10^(−4) of the level or below 20 print steps, or, for the belt, the pupil and the head, below a fifth of the stream's floor ν_S), which in more than a fifth of development people makes the stream not checkable; or a fill left by a resampler whose ripple on a straight line exceeds both ε and a tenth of the reference ν*. Fills of the last kind count as clean windows, and where they cover about a quarter of a recording's clean windows or more they lower its ν: for the belt, the pupil and the head the reference then stays at ν_S unless most development recordings are filled that heavily; the ECG keeps its own floor. The level of the ECG and the belt is taken about the median on the ground that a decimation from 2,048 Hz by an integer factor leaves no ripple on a line; a resampler whose phases differ in gain would leave a ripple that grows with the DC offset, and a fill in a stream with a large offset could then pass. A stream whose floor varies more than fivefold between development people can be declared not checkable without any fill, which removes a part of block E or, for the belt, returns to the lead. At h = 2 s the target interval starts after t, which limits what a reach below g could carry.
- **The target is derived.** The reference peaks were corrected by hand and carry residual artefacts; our detected beats are a second derived signal.
- **The typical person.** The estimand is the pseudo-median of person-level log error ratios, not the mean error over people.
- **30 test people.** A true effect near 2% will often read Not supported. The 2% and 1% thresholds are judgements fixed before any data.
- **The delayed twin.** A 16 s delay can keep the breathing phase of a very regular breather, which makes that comparison conservative; the shuffled twin is reported beside it.
- **The swapped twin.** "Personal" means "beyond what the same video does to another viewer at the same moment". People may share responses to a video.
- **Rows are not independent.** Rows of one person follow one another every 0.5 s; people are the unit of every statistic.
- **Transfer.** S1 changes the people, the videos, the screen, the conditions and removes the belt at once, and its distracted condition is also the second viewing of the same videos; it cannot say which change matters. Its missing codes and stream decisions come from other experiments.
- **What was known before the allocation.** File names, sizes and CRC values of everyone, and experiment 4's participant table (section 4). The key depends on the sealed `PROTOCOL.json`; a writer could in principle have tried wordings, or re-runs of the timing probe, before the seal. Nobody has computed a key, and the allocation reviewer checks that TAG is the admitted SHA-256, but nothing outside the writer's conduct rules out such trials.
- **Sessions.** Both sessions were probably on one visit; this is not stated. In experiments 2 and 3 session 2 shows the videos of session 1 again, in the same order.
- **Versions.** Version 1.2 changed the compression of experiments 2 and 3 without naming a signal change; only version 1.2 is used.

## 26. Decisions, completed rules and where each point is applied

**Decisions of the lead already made** (5 December 2026): the track follows Design 2 without the scalp step; experiment 4's sub-01 goes to development by declaration (the person is not eligible, so no group changes); the rules carried from the chest and belly track (protocol, code and allocation sealed and public before any test byte; numbered deviations; one scoring run and an independent replay; Technical and Simple editions with separate readers; a separate admission before any data fetch; a fetch lease written into the protocol; metadata reads allowed before admission and logged request by request); the environment (a virtual environment of the track, CPUs 8 to 15, no GPU); the rights (CC BY 4.0, credit in `NOTICE.md`).

**Decisions L1 to L11.** The lead answered each on 5 December 2026 (about 05:10 UTC) in the lead's own dated record. The answers are written in this table, in the same table of the Simple edition and in `PROTOCOL.json` (`lead_answers`). Ten answers are the recommended ones; the answer to L10 is not, so the fourth draft re-issued the protocol with the four reads made and what they show added (sections 4 to 6, 17, 21 and 25). `FREEZE.json` copies the answers from `PROTOCOL.json`; S2 stops before any check if an answer or its date is missing or if an answer differs from the one the code implements (`pipeline/constants.py`, `LEAD_ANSWERS`), and S3 and S4 stop if the copy differs.

| | Decision | Recommended | If answered otherwise | The lead's answer (date) |
|---|---|---|---|---|
| L1 | The statistic is the typical person's log error ratio (HL with the exact signed-rank test and interval), chosen before any data, instead of the design's mean gain with a bootstrap; the design's statistic is reported as a descriptive row. | Yes | Sections 15 to 17 are rewritten before admission. | Yes (5 December 2026): in the chest and belly track a few extreme people pulled the mean around. |
| L2 | Holm over P1 and P2, each with its largest p, instead of the design's Bonferroni over three or the preparation's fixed order (P2 only if P1's reference comparison passes). P2 is always tested; its "no" is made readable by the sensitivity condition. | Yes | Section 15 is rewritten. | Yes (5 December 2026): both questions are answered; Holm holds the chance of any false Supported at the stated level; P2's "no" is read with the belt's own result beside it. |
| L3 | The count rule is two thirds of the assessable people, rounded up, as in the chest and belly track, instead of the design's one-sided binomial-tail rule. They agree at n = 26, 28, 29 and 30; the binomial rule at 0.05 is one person stricter at n = 24, 25 and 27, and the design's rule at 0.05/3 asks for 22 of 30 and 18 of 24. | Yes | Sections 15 and 17 change. | Yes (5 December 2026), so that the two tracks read alike. |
| L4 | Transfer eligibility: at least 3 complete recordings in each session (28 and 26 eligible), instead of at least 4 in all (29 and 28). | Yes | Section 7 changes, and so does the transfer group. | Yes (5 December 2026). |
| L5 | The reserve is kept: 8 and 10 people with the belt, 16 and 14 without; the cost is an interval about 1.27 times wider than with 48 test people. | Yes | Section 7 changes. | Yes (5 December 2026): a later changed method keeps people it has never seen. |
| L6 | The shuffled twin is a descriptive control with a flag, not part of a verdict. | Yes | Sections 11, 15 and 19 change. | Yes (5 December 2026). |
| L7 | Each verdict has its own mask, so that P1 does not lose rows to eye-tracker losses. | Yes | Section 10 changes. | Yes (5 December 2026). |
| L8 | `participants.tsv` is fetched only at D2, with the root metadata of the four archives, and parsed only at S4, for group counts. The judge's earlier fetch of experiment 4's table leads to no exclusion. | Yes | Sections 5, 18 and 21 change. | Yes (5 December 2026): each experiment's table is fetched with its root metadata and read only at S4; the judge's earlier fetch is declared and drops nobody. |
| L9 | The authors' code repository (documentation, not data) is not read before this protocol; the development checks of section 14 take its place. | Yes (not read) | If it is read, its account of the resampling filter is added to section 6, and section 14 is checked against it before admission. | Yes, not read (5 December 2026): the development checks of the raw files stand in for it, with their consequences fixed in advance. |
| L10 | Before admission, four small metadata requests: the `README.md` and the `dataset_description.json` of experiments 2 and 3, each by its exact member span. | No | The four reads are made and logged before admission, and what they show is added to sections 6 and 21. | Yes (5 December 2026), not as recommended: the reads were made and logged at 05:12 UTC (section 4), and this draft carries what they show. |
| L11 | One resume of a halted download stage is allowed by this protocol (section 21), rather than by a deviation. | Yes | A resume becomes a numbered deviation. | Yes (5 December 2026), under fixed conditions: the stage stops, every received file's SHA-256 is checked, and the lead records the decision with its time before the resume (section 21). |

The third draft recommended no for L10: under section 21 a difference in the root members or licence statements of experiments 2 and 3 stops only the transfer part, so the reads protect only S1, and the two description files are read at D2 in any case. The lead answered yes. The reads show the same licence statement as in experiments 4 and 5 and the session design of experiments 2 and 3 (session 2 is a second, distracted viewing); this draft adds them to sections 4, 5, 6, 17, 21 and 25. They change no eligibility, no group and no request of the fetch lease.

**Rules completed by the protocol writer.** The design and the judge left these open; each is fixed above: the canonical record pin (5); eligibility per experiment and the treatment of sub-01 (7); TAG at the C0 commit, the admitted SHA-256, and independence from later wording repairs (4, 7); partners for people missing a recording (7); reading, integrity, missing codes, the causal hold, and the scaling interval's validity (8); t0 = 32.5 s (9); the detector's steps (9); the bins and fill rule of block E, the blink definition and head speed (9); the target's edge rules and the "10 neighbours" as 5 before and 5 after (10); 50 rows per recording in the person rule (10); per-verdict masks (10); arm 0t and the shuffled twins (11); the template within experiment, session and video, and where it exists (11); the ridge penalty's scale and the sequence model's head (12); fold errors as mean RMSE (13); the order of S2 and the checks C-code, C-interp, C-reach, C-detect, C-length and C-mask (14); the causality test's draws and noise (14); the order of the labels and the reasons of Not supported (15); the mapping of the design's labels (15); the equal-prominence rules and fixed sentences (16); S1's Bonferroni and k table (17); the design's statistic's index matrix (18); the flags (19); the request bound and the resume (21). Added in the third draft, after admission round 1: the plausible ranges, the pupil plausibility rule and C-code's run length in samples (8, 14); C-interp relative to the stream's own noise, its decidability and the flat-run rule (14); C-reach on second differences, the transition estimate of the ECG and belt, and g = 0.25 s when nothing is measurable (14); the polarity and beat time on the 0.5 Hz high-passed ECG, and the detector's steps in samples (9); every window in samples (9); the R-peak header rule and the head columns' order (8); the 50-row recordings of the person rule (10); the encodings of every seed (11, 14); the coupled L2 penalty of the design and the standardisation of the networks (12); the reference length of C-length (14); the operating characteristics without a floor (14); the record read again outside `PROTOCOL.json` on the seal day (5); the TAG check by the allocation reviewer (7, 20); the root members per stage, the transfer part stopping alone, and the checks of status and headers before any body byte (21); the blob comparison with the public main branch (21); the replay's scope (15); a revision keeping the C0 TAG and allocation (7, 14); the lead's answers in the protocol and the freeze (14, 26). Added in the fourth draft, after admission round 2: C-interp referenced to the stream's noise floor, with the fill level ε and its decidability (14); the ECG reported only under C-interp (14); C-code judging a candidate code against the person's other values (14); the operating characteristics with two comparisons when the swapped twins are dropped (14); the checks of S3 and S4 against the freeze and the score lock before any error (14, 20); a failed causality test reaching `results.json` and the labelling (20, 22); repairs and revisions in place, each changed file's SHA-256 named in `DEVIATIONS.md`, and the comparison with the seal C0 commit by S2 and the downloader (7, 14, 21); the allocation recomputed by the downloader, and a description that is not valid JSON counting as a licence difference (21); the conditions of the one resume (21); `participants.tsv` read at S4 only if its SHA-256 matches `MEMBERS-D2.json` (5); the C0 file list with `.gitattributes` (20); the causality test in eight processes (14, 23). Added in the fifth draft, after admission round 3: C-interp's stream floor ν_S for the belt, the pupil and the head, with a recording below a fifth of it not decidable, and the level of the ECG and the belt about the median (14); a belt that cannot be checked returning to the lead (14); the allocation recomputed by the downloader with the seal C0 commit's `allocate.py`, and the D2 lease refusing people listed in `MEMBERS-D1.json` (7, 21); the end of every download run recorded, however it stops, for the resume (21).

**Where the judge's points for this design are applied.** (1) Data descriptor read, and the guard gap examined: sections 6 and 14. (2) Scalp step decided: section 1. (3) Adjacent members joined into single range requests: section 21 (about 2,075 requests in all instead of about 3,680). (4) Version re-checked and the version DOI pinned: sections 5 and 21, and a C0 fill-in. (5) The 546-byte over-read declared: section 4, with the participant table found in the same request. The strengths the judge named are kept: the swapped twin inside each verdict, the allocation from the protocol's hash, the reserve, the Bounded no label, and the stop rule on the belt step.

**C0 fill-ins** (made on 5 December 2026 from the code and invented data):

| Fill-in | Value | Section |
|---|---|---|
| Environment | CPython 3.14.8; NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0+cpu; 13 packages; package list SHA-256 `653dd800b31602b282ce11188f2e03e7cab50bb7e5d2d84e1740ae84776fee98` | 23 |
| Timing probe | ridge 1 s, small network 4 s and 3 s, sequence model 49 s per fit; predicted 0.13 h and 0.89 h on eight processes; the sequence model stays in the choice | 23 |
| SHA-256 of `FETCH-PLAN.json` | `5ba4ba41cd195f8dd4b70afbac164030492cccf74ea3852e4dec47fe25d9cb5b` (plan digest `8603afc4e747bac6f442e86ec24e58611efe9027cf6a8942b164780e819dc45b`) | 21 |
| Record read again | 2026-12-05T04:22:53Z: canonical SHA-256 equal to the pin, `is_last` true | 5 |

## 27. Code

The code is in this folder, and each file's SHA-256 is recorded in `FREEZE.json`. `make_fetch_plan.py`, `allocate.py` and `fetch.py` need only Python's standard library; the rest needs the track's environment (section 23). Code that reads downloaded files runs with `python3 -I`.

| File | What it does |
|---|---|
| `make_fetch_plan.py` | Writes `FETCH-PLAN.json` from the four central directories and end records, after checking each against its pin; refuses unless the digest equals the pin. With `--check FETCH-PLAN.json` it rebuilds the plan and compares it with the file byte for byte. |
| `allocate.py` | The allocation of section 7, run once after seal C0 with `--commit`; checks that the commit is on the local copy of the public main branch and holds this folder's `PROTOCOL.json`, `FETCH-PLAN.json` and `allocate.py`; refuses to overwrite its output. `--self-test` runs it on 20 invented tags and checks the groups, the folds and the stage lists. |
| `fetch.py` | The downloader of section 21; standard library only. The gates compare the sealed files with the public main branch and with the seal C0 commit (and `DEVIATIONS.md`) and recompute the allocation from TAG with the seal C0 commit's `allocate.py`; the D2 lease refuses people listed in `MEMBERS-D1.json`; the end of every run is recorded however it stops; one resume only after the lead's `RESUME-DECISION.json`, with every received file checked. `--dry-run` evaluates the gates on the local copy of the public main branch and lists what a real run would request, and requests nothing. |
| `run.py` | Stage S2 (the lead's answers and the comparison with the seal C0 commit first; development checks, folds, family, penalties, final fits, gates, operating characteristics, `FREEZE.json`, or a record that returns to the lead), stage S3 (the folder and the weights against the freeze first; quality report, causality test, forecasts, `SCORE-LOCK.json`) and stage S4 (the folder against the freeze and the files against the score lock first; a causality failure only with its deviation; scoring, `results.json`). |
| `pipeline/` | `constants.py` (every fixed number, the answers to L1 to L11 that the code implements, and the two labellings), `reading.py` (decoding, integrity, missing samples), `blocks.py` (filters, detector, blocks H, B and E, the series), `rows.py` (issue times, targets, shuffled times, partners, masks, the person rule), `dataset.py` (groups, row tables, arm inputs, the template), `models.py` (the three families and their NumPy forward passes), `fitting.py` (folds, family, penalties, final fits, the export check), `checks.py` (C-code, C-interp, C-reach, C-detect, C-length, C-mask), `causality.py` (the causality test, people side by side in up to eight processes), `opchar.py` (operating characteristics), `statistics.py`, `results.py` (verdicts, rows, flags, sentences). |
| `tests/` | Tests on invented data only (below). |
| `timing_probe.py` | Times one fit of each family on invented arrays of the expected size and writes `TIMING-PROBE.json`. |

**Commands,** in this folder:

- tests: `python3 -I -B -m unittest discover -s tests -t .` with the track's environment (104 tests, about a minute on eight CPUs);
- the plan: `python3 -I make_fetch_plan.py --cd2 F2 --cd3 F3 --cd4 F4 --cd5 F5 --check FETCH-PLAN.json`, where each file holds an archive's bytes from its central directory's offset to its end (section 5), prints "FETCH-PLAN.json is reproduced byte for byte";
- the allocation's self-test: `python3 -I allocate.py --self-test`;
- the downloader's dry run: `python3 -I fetch.py --stage D1 --dry-run` (it refuses until seal C1 is public);
- the probe: `taskset -c 8 python -I timing_probe.py --out TIMING-PROBE.json`.

**What the tests cover.**

- Statistics: the exact signed-rank null against brute force for n = 1 to 14, with zeros and ties; the k tables of the 95% and 97.5% intervals; Walsh intervals against p; Hodges-Lehmann; labels, Holm, Clopper-Pearson, the count rule, the thresholds and the binomial tails on hand-built cases; the operating characteristics' batch statistics against single ones, and the simulation with and without the swapped twins; the design's bootstrap indices; scoring of invented per-person errors (Supported, Bounded no, Not assessable entering Holm with p = 1, the sensitivity condition, the filled sentence).
- Signals: the detector on invented ECG with known beats (at least 98% within 20 ms) and with inverted polarity; block H against hand computation; blocks B and E (bins, fill rule, blinks, missing shares) against hand computation; t0, issue times, the shuffled draws, the target rule, partners with wrap-round, the person rule.
- Development checks: C-interp on invented resampled and printed data, on an ECG-shaped stream (also with its level about the median), a pupil with transients, a head-like stream near the level bound and heavily filled streams (section 14), a heavily filled recording against the stream's floor, quiet recordings against it, a belt with a DC offset, the flat-run rule, decidability and the stream decision (the ECG reported only, the belt not checkable returning to the lead); C-reach on invented gaps without a filter and with a polyphase resampler, the rounding of g, and the transition estimate with its constants; C-code (a rare and a frequent code), C-detect, C-length and C-mask.
- Causality: the test passes on invented recordings, and fails for a planted future sample in each of the present, delayed, shuffled and partner's blocks; people tested side by side give the same records as one by one.
- Fitting: row tables and the input width of every arm; the fits left after the S2 decisions; the template; person weights; ridge fold fits and the penalty tie rule; the three families saved as NumPy arrays and reloaded with equal forecasts; the export check; the coupled L2 penalty acting.
- Stages: S2, S3 and S4 run end to end on invented people (with small budgets and floors), from member files to `FREEZE.json`, `QUALITY-REPORT.json`, `SCORE-LOCK.json` and `results.json`; then S4 refuses after a change to `pipeline/statistics.py` or to the quality report, refuses a failed causality test without its deviation, and with it writes the failure into `results.json` and the labelling. S2 refuses missing answers and answers the code does not implement, and a file changed since the seal C0 commit unless `DEVIATIONS.md` names its SHA-256 (in a throwaway repository); `PROTOCOL.json` records the answers the code implements; `participants.tsv` is named only in the function that S4 calls.
- Downloader: a whole stage against an invented archive served without network (stored and deflated members, a joined range, each member's SHA-256); a 200 and a redirect halting before any body byte is read; a repeat after status 503, and a halt after three failures in a row; the request bound; a member failing twice; licence differences and a description that is not valid JSON, in experiment 2 (transfer part only) and experiment 4 (halt); one resume only after the lead's recorded decision (none, too early, or not "resume": refused) and with every received file checked, and the refusal of a second; a run stopped by an error the downloader does not catch (its end recorded) or killed (judged by its last saved state); the new-directory rule; the lease refusing a reserve person, a person of another group, experiment 1 and transfer people in D1, and at D2 a person listed in `MEMBERS-D1.json`; the gates in a throwaway git repository with an invented `PROTOCOL.json` (no allocation, an allocation not yet public, a changed protocol file, a protocol file changed after the seal with and without its deviation and then after the freeze, `fetch.py` changed after the seal, an `allocate.py` changed after the seal with an allocation rewritten by it, an allocation that does not follow from TAG, the D2 freeze checks and the D2 lease).
- Plan and allocation: the plan's digest, totals and root ranges, 19 ranges and 54 members per person with the belt, joined members of the same person only, and the joining rule on invented entries; the allocation's self-test on invented tags.
