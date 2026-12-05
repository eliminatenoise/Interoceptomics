# Heartbeat ahead: deviations from protocol version 1

Technical and Simple edition. [Protocol, Technical edition](PROTOCOL.md) · [Protocol, Simple edition](PROTOCOL-SIMPLE.md) · [Machine-readable protocol](PROTOCOL.json)

Every change after seal C0 is listed here as a numbered deviation, with its reason and its time in UTC (Technical edition, section 22). A deviation is a change to a rule, a number, the code or the order of the stages after the protocol was sealed. The numbers that section 14 sets at stage S2 by its own rules are not deviations. A deviation that changes a file names the file's new SHA-256 (64 lower-case hexadecimal digits): the downloader's gates and stage S2 accept a sealed file that differs from the seal C0 commit only if this list names its SHA-256. A failed causality test at stage S3 is recorded here with the SHA-256 of `CAUSALITY.json`, which stage S4 looks for before it scores.

## Deviations

### 1. Revision 1 of protocol version 1, after stage S2 returned to the lead

- **Time.** 5 December 2026. Stage S2 ran from 08:30:56 to 08:31:40 UTC and returned to the lead. The lead decided revision 1 at about 08:50 UTC, and the files listed below were changed between 08:54 and 09:20 UTC.
- **Rule.** Sections 7 ("Repairs after the seal"), 14 and 22 of the Technical edition: a rule of section 14 that has to change makes a revision of protocol version 1, admitted again by a separate reviewer before the freeze while the test and transfer-test people stay unfetched; it keeps the TAG and the allocation of seal C0, and this list names the new SHA-256 of every changed file. Section 8, item 3 (the integrity rule) is not a rule of section 14; the lead recorded that the same route applies to its change.
- **What S2 found.** S2 read the files of the 42 development people only and stopped before any fit, by section 14's rule "Both pupil and head: return to the lead". No model was fitted and no forecast error was seen. Its checks found three properties of the raw files:
  1. **Integrity (section 8, item 3).** In 168 of the 252 development recordings the eye-tracker files (pupil and head) are 3 or 4 samples longer than the ECG and belt files. The excess is the same for every person and grows with the video's length, about 86 ppm: 2, 2, 3, 3, 4 and 4 samples for videos of 143 to 389 s. The ECG and belt files have exactly 128 × D samples. The rule allowed a difference of 1 or 2 samples, so these recordings were dropped, every person kept 2 recordings, and nobody could meet the person rule, which needs 3.
  2. **Pupil, C-code.** The median blink rate came out as 0 per minute, so the raw pupil file counted as filled. The cause is the plausible-range rule: blinks are runs of zeros with filter ringing at their edges; the ringing pulled the range's lower end to −381; and tiny positive values below 1 then counted as valid and cut each blink into runs of 1 to 3 missing samples. With values below 1 counted as missing, the median blink rate is 6.5 per minute (the S2 reviewer's count).
  3. **Head, C-interp.** The noise test could not decide in 40, 23 and 35 of the 42 people (head x, y and z), so the head could not be checked. The level term of the fill level ε, 1.5 × 10^(−5) times the median absolute value, is large for coordinates with big offsets (about 5,000 px, 2,630 px and 650 mm). This is the problem that admission round 3 (finding p2) settled for the ECG and the belt.
- **What changed.**
  - **R1, section 8, item 3.** An eye-tracker file may be longer than an amplifier file by at most 2 samples plus 100 ppm of the recording's samples, rounded up (2 + ⌈n/10,000⌉; at most 7 samples for the 389 s video). The samples past the amplifier's length are cut, the files being aligned at their first sample. A misalignment of up to about 31 ms at a video's end is stated as a limit (section 25). Every other length difference keeps the rule as it was. Code: `pipeline/reading.py` (`kept_length`) and `pipeline/constants.py`.
  - **R2, sections 8 and 14 (C-code).** Pupil values below 1 (camera-sensor pixels) count as missing, because a pupil smaller than one pixel is not a measurement. The blink rate and the filled rule then apply as written. C-code's plausible range and its judgement of further codes use the pupil's values of at least 1, as they used the values above 0 before. Code: `pipeline/reading.py` (`pupil_missing`), `pipeline/checks.py` and `pipeline/constants.py`.
  - **R3, section 14 (C-interp).** The level term of ε for the head coordinates is taken about the median (the median of |x − median x|), as for the ECG and the belt. Section 25 states what this cannot see: the head was resampled from 500 Hz, and a fill whose resampler ripple exceeds a tenth of the reference ν* passes. Code: `pipeline/constants.py`.
  - **R4, sections 22, 23 and 27.** `run.py` records each fit's own time in the S2 record, beside its family's time per fit in `TIMING-PROBE.json`, so that section 22's rule "a fit at S2 takes more than twice its probe time" can be judged from the record. Code: `pipeline/fitting.py` and `run.py`.
  - **R5, wording only.** Section 8, item 2 says that a line ends with LF or CRLF and that the R-peak header is `timestamp` once the carriage return (and any spaces around it) are removed. Section 14 defines "decimals printed" for a number printed in e-notation: the decimals of its mantissa. The C-code record no longer lists ranges for the ECG and the belt, which the protocol does not define. Code: `pipeline/checks.py`; the reading code was already as worded.
  - **Protocol files.** All three protocol files (both editions and `PROTOCOL.json`) carry R1 to R5, a short account of this revision, the rows of section 4 for stages D1 and S2 and for this revision, and the limits that follow.
  - **Tests.** New tests on invented data in `tests/test_checks.py`, `tests/test_cinterp.py` and `tests/test_stages.py`: each fails on the sealed code and passes on the revised code, except the test of R5's wording, whose code did not change. The suite has 111 tests and passes.
- **What it rests on.** Only properties of the development people's raw files that the checks exist to find. No model was fitted and no forecast error was computed, at S2 or for this revision. No file of a test, transfer-test or reserve person has been fetched. TAG and `ALLOCATION.json` are unchanged, so every group, fold and download list stays as sealed.
- **Next.** A separate reviewer admits the revision again. It is then pushed to the public main branch as a deviation commit, and stage S2 runs again with the revised files.
- **New SHA-256 of every changed file.**

  | File | SHA-256 |
  |---|---|
  | `PROTOCOL.md` | `c12720088c87ee01d2113e6e890061dd0301dddd1a85d54453574f2d23b8f2b2` |
  | `PROTOCOL-SIMPLE.md` | `a850336aa380a95fd9791253002ad4c3af46db1cbb061e69018de561ca41e78c` |
  | `PROTOCOL.json` | `41787d32acac558ec0eda4ab186b5b884dcc5ad19a19a093afbeb8218ad639a9` |
  | `run.py` | `80b1d6a2ca56318a1f2ad353aed0761cc2dde394a828424d74e221aa148940a9` |
  | `pipeline/checks.py` | `ed6c85cd14b9ed5b7945b8e2e591a7e9435cbf1f7befa3d9237dfd334eda095d` |
  | `pipeline/constants.py` | `c05da8441645ffcc9d8f1f4e0daed37d7cb98983c3d832001ba27c05b9331a3b` |
  | `pipeline/fitting.py` | `c80e232f3559b0fb1719968f758fd1e3fe7d1a84bcb3d531f7693923ed924d0c` |
  | `pipeline/reading.py` | `bcc0229ebae4df623e0f4725bff5e0b31c2de7106af4772bbcef4522a062360d` |
  | `tests/test_checks.py` | `3c3cae8f50597b7495e98704494a82aad083780a650b1b10eb85d75d983bbcbf` |
  | `tests/test_cinterp.py` | `ed885f396c1d49939330217a29cf492d9e4152dce4468440168365e307ffcd90` |
  | `tests/test_stages.py` | `8cf2786aea70b967c12e6a46bc9f7bb97e0b6b79d2ba3be5eff598569b26d32f` |

  No other file of this folder changed. `ALLOCATION.json`, `FETCH-PLAN.json`, `allocate.py` and `fetch.py` are as sealed. This list cannot name its own SHA-256; it is checked on the public main branch blob for blob, as section 21 says.
