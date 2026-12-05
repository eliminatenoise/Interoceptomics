# Heartbeat ahead: deviations from protocol version 1

Technical and Simple edition. [Protocol, Technical edition](PROTOCOL.md) · [Protocol, Simple edition](PROTOCOL-SIMPLE.md) · [Machine-readable protocol](PROTOCOL.json)

Every change after seal C0 is listed here as a numbered deviation, with its reason and its time in UTC (Technical edition, section 22). A deviation is a change to a rule, a number, the code or the order of the stages after the protocol was sealed. The numbers that section 14 sets at stage S2 by its own rules are not deviations. A deviation that changes a file names the file's new SHA-256 (64 lower-case hexadecimal digits): the downloader's gates and stage S2 accept a sealed file that differs from the seal C0 commit only if this list names its SHA-256. A failed causality test at stage S3 is recorded here with the SHA-256 of `CAUSALITY.json`, which stage S4 looks for before it scores.

No deviation has been recorded.
