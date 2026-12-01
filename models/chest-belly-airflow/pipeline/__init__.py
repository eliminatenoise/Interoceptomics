"""Pipeline of the chest-belly-airflow study, as PROTOCOL.md and PROTOCOL.json define it.

reading      reading a recording, conversions, the check of counts against the unit file (section 8, 10)
quality      splits, rails, 'device not breathed through', tape faults, common rows, flags (section 10)
features     tape steps, level and size blocks, the target, the rows of the later target windows, the person record (section 9)
fitting      scaling, R1, R1d, U1, A1, A2, A3, the slow-fit stop, export, C-swap (sections 11, 12)
selection    folds and the choice of settings and of M* (section 13)
gates        causality test, sensitivity gate, expected half-width, detectable effect (section 14)
scoring      errors, effects, bootstrap, sign-flip test, Holm, labels (sections 15, 16)
s1           the rules of the twelve S1 items (section 17)
timing       S1 item 12, the time of one fit of each arm
subjects     the pinned subject table and ALLOCATION.json
constants    the protocol's numbers and the numbers set at S1

The tests in ../tests use invented data only.
"""
