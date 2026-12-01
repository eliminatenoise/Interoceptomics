# Chest and belly tape measures and device airflow: deviations

Technical edition. [Simple edition](DEVIATIONS-SIMPLE.md) · [Protocol](PROTOCOL.md) · [Machine-readable protocol](PROTOCOL.json)

Section 18 of the protocol requires every change after seal C1 to be listed here as a numbered deviation with its reason and time. Seal C1 is commit 2691f44 on the public main branch. Times are in UTC.

`PROTOCOL.md`, `PROTOCOL-SIMPLE.md` and `PROTOCOL.json` are unchanged since C1. Neither deviation below changes a rule, a number or the code. Deviation 1 records a run condition that was not met; deviation 2 records how two counts in section 12 were read.

## State of the study

Stage S2 ran on 1 December 2026 from 16:48 to 17:27, on the fitting people only, with the code of seal C1 and the S2 runner `run_s2.py` (commit 7d5bd64). It stopped at the gates of section 14:

- **Sensitivity gate: failed.** R1, estimated by the folds, had lower error than R0 in 38 of the 48 fitting people; 40 are needed. U1 did so in 41. The 7 people with fewer than 15,000 common rows count as not beating R0.
- **Detectable effect for V1: above the limit.** With s = 0.519, the sample standard deviation of d over the 41 people with at least 15,000 common rows (d from the fold estimates of M* and R1), the detectable effect is 0.545 x s = 0.283, above the limit of 0.20.
- The causality test passed, and no fit passed its time limit.

Sections 14 and 19 therefore apply: the track has returned to the lead, no `FREEZE.json` exists, seal C2 has not been made, and the test people's files have not been fetched. A separate reviewer recomputed the gates with code of their own and found the same results. Any change to the pipeline or to a rule needs the lead's decision, is listed here as a numbered deviation, and is reviewed separately before a freeze is attempted.

## Deviations

### 1. CPUs 8 to 15 were not kept free during the stages `final` and `gates`

- **Time.** 1 December 2026, about 16:56 to 17:27.
- **Rule.** Section 17, item 12, S1 completion (2 December 2026): "Stage S2 runs with CPUs 8 to 15 kept free of other work."
- **What happened.** `run_s2.py` runs S2 in three stages: `folds` (16:48:40 to 16:55:40), `final` (16:57:00 to 17:07:43) and `gates` (17:08:29 to 17:27:13). The runner measured the load of CPUs 8 to 15 three times for 10 s before each stage and once for 10 s after it, while no stage was running: the share of time each CPU was busy, read from `/proc/stat`, averaged over the eight CPUs. It did not wait for the load to fall before starting a stage.

  | Stage | Before (three samples) | After |
  |---|---|---|
  | `folds` | 0.3%, 0.3%, 7.8% | 0.1% |
  | `final` | 9.8%, 11.2%, 7.9% | 19.8% |
  | `gates` | 15.4%, 15.7%, 19.9% | 9.4% |

  Other work therefore used these CPUs from before the stage `final` until after the stage `gates`. No sample was taken during a stage, so whether other work ran during the stage `folds` is not known.
- **Reason.** Other work on the shared machine, not part of stage S2, ran on CPUs 8 to 15 while S2 ran, and the runner logged the load without waiting for it to fall.
- **Effect.** None was found. The only rule whose outcome depends on how busy the machine is, is the slow-fit rule of section 19, which concerns wall-clock time. The 18 network fits of the stage `final` (6 final fits and 12 twin fits) took 12.8 to 26.7 s, and all 36 network fits of S2 took 10.9 to 27.8 s, against limits of 120 s (A2) and 240 s (A3). No fit was stopped and no number of updates changed. The stage `gates` made no fit. The separate reviewer's NumPy forward passes from the written weights give the same fold and in-sample errors as the run, within 1.1e-16 L/s. Whether the load changed the last bits of any network weight was not checked; a check would need fits beyond the budget of 36.
- **Later runs.** CPUs 8 to 15 are kept free of other work, as section 17 requires.

### 2. Section 12 counts 40 people in a fold fit and 48 in a final fit; the fits used 33 to 35 and 41

- **Time.** Applied throughout stage S2, 1 December 2026, 16:48 to 17:27.
- **Rule.** Section 12, scaling of inputs: the means and standard deviations "are person-weighted and come from the people of the fit: 40 in a fold fit, 48 in a final fit". `PROTOCOL.json` (`fitting.scaling`) and the Simple edition give the same counts, and the Simple edition says that five folds are 40 people. Section 10 says that a person needs at least 15,000 common rows to be fitted or scored, and section 17, item 7 found 41 such people among the 48; persons 31, 33, 37, 43, 44, 47 and 53 have fewer and are not fitted.
- **What was done.** Every fit, its scaling statistics, its person weights and its batch draws used the people of the fit who have at least 15,000 common rows. The fold fits that held out folds 1 to 6 used 34, 35, 35, 33, 34 and 34 people, and each final fit used 41.
- **Reason.** Section 10 decides who is fitted. The counts 40 and 48 in section 12 hold only when every fitting person has at least 15,000 common rows; the words "the people of the fit" are followed. The method is that of sections 10 and 12 as sealed. The separate reviewer's scalers, computed from the same people, equal the written ones exactly.
