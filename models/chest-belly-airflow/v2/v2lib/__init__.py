"""Code of protocol version 2 of the chest-belly-airflow study (PROTOCOL-V2.json governs).

constants   version 2's numbers
v1code      version 1's pipeline and S2 runner, imported unchanged after a check of their bytes
statistics  the person-level statistic: Walsh averages, Hodges-Lehmann estimate, exact signed-rank
            test with mid-ranks, exact interval, Holm, labels, Clopper-Pearson, the unstratified
            person bootstrap, the trimmed mean, Spearman's rho (sections 6 to 12)
arms        the frozen arms read from their published NumPy files, the closed-form descriptive
            fits of stage P, and the estimates of every arm (sections 4, 11, 14)
results     per-person errors to verdicts, version 1's statistic under version 1's rule, mandatory rows,
            descriptive rows and flags (sections 6 to 12)

The tests in ../tests_v2 use invented data only.
"""
