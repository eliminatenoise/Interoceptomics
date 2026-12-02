# Chest and belly tape measures and device airflow: deviations from protocol version 2

Technical and Simple edition. [Protocol version 2](PROTOCOL-V2.md) · [Simple edition](PROTOCOL-V2-SIMPLE.md) · [Machine-readable protocol](PROTOCOL-V2.json)

Every change after seal C0v2 is listed here as a numbered deviation, with its reason and its time in UTC (Technical edition, section 15).

One deviation has been recorded. It changes no rule, no number and no code, and it cannot change a result.

## Deviations

### 1. The test people's files were fetched in two runs, not one

- **Time.** 2 December 2026. First run 15:38:23 to 15:46:45; second run 15:48:56 to 15:51:00.
- **Rule.** Section 15 gives stage D2 as a dry run and then one fetch by `fetch.py --stage D2`. Sections 15 and 16 give its numbers of requests to the data host: 68 if every address answers directly, at most 135 if each file address redirects once, and at most 203 if each file is also asked for once more after status 429 or 5xx.
- **What happened.** In the first run the storage address dropped the connection while the 54th of the 64 files was asked for (the unit file of subject 67). No status came back and no byte of that file was kept. The downloader asks again only after status 429 or 5xx, so it halted at once, as it is written to do. By then 53 files had been received, and each had been checked against the SHA-256 that `ALLOCATION.json` gives for it. The operator stopped, computed the SHA-256 of each of the 53 received files once more and compared it with the pinned list (all 53 were equal), and returned the stage to the lead. No recording was parsed, displayed or looked at.

  The lead decided to run the same sealed downloader once more, with the same destination and the same request log. The downloader keeps every file that an earlier run received and checked, and asks only for the missing ones; before that it reads the licence, the list, the subject table and the dataset page again and compares them with their pins. The halted request had left one empty directory (no partial file, nothing set aside). The lead looked at it and removed it by hand, because the downloader refuses a directory that holds no checked file. That was the only step done by hand. The second run received the 11 missing files and ended with "Stage D2 complete: 64 recording files received and checked."

  | | First run | Second run | Both |
  |---|---|---|---|
  | Requests to the data host | 114 | 28 | 142 |
  | of these, to the files address | 58 | 15 | 73 |
  | of these, to the storage address after a redirect | 56 | 13 | 69 |
  | Requests without a response | 1 | 0 | 1 |
  | Requests asked again after status 429 or 5xx | 0 | 0 | 0 |
  | Recording files received and checked | 53 | 11 | 64 |

  Each run also asked the public repository once for the tip of its main branch, as section 16 says, and both times the answer was the commit of seal C0v2.
- **What differs from the protocol.** The fetch took two runs. One run without the dropped connection would have made 134 requests to the data host. Each of the two runs stayed within the bound of 135, but together they made 142: the second run read the four pins again (6 requests) and asked both addresses again for the file that had failed (2 requests). The total stays below 203. No file was requested that the allocation does not list for a test person, and no file was received twice.
- **Why it cannot change a result.** The list of files comes from `ALLOCATION.json` alone, which is sealed. All 64 files are present, they are the count and unit files of exactly the 32 test people, they total 530,384,910 bytes as section 15 says, and each equals its SHA-256 in `ALLOCATION.json` (computed again after the second run). The pins read before each run are equal. Between the runs no recording was read except to compute its SHA-256, and the code, the frozen models and the rules are byte for byte those of seal C0v2.
- **Record.** The private request log holds every request of both runs, written before and after each one. The lead's decision was entered, with its time, in the private commands log before the second run began (15:48:49, four seconds before the command of the second run).
- **Wording.** On 2 December 2026 at 17:20, before seal C3v2 was made public, three sentences of this entry were made exact after the separate check of stage S3: the first text said that nobody had opened a recording and that no file was opened between the runs, and it did not say where the lead's decision was written down. No number changed.
