"""Numbers fixed by protocol version 2 (PROTOCOL-V2.json governs).

Version 1's numbers (reading, quality rules, S1 numbers, arms) stay in version 1's
pipeline/constants.py, which version 2 imports unchanged (v1code.py checks its bytes).
"""

import math

PROTOCOL_VERSION = 2
STUDY = "chest-belly-airflow"
FREEZE_SCHEMA = "interoceptomics-freeze/2"
V1_FREEZE_SCHEMA = "interoceptomics-freeze/1"
ALLOCATION_SHA256 = "046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65"
PROTOCOL_FILES = ("PROTOCOL-V2.md", "PROTOCOL-V2-SIMPLE.md", "PROTOCOL-V2.json")
LEAD_DECISIONS = ("L1", "L2", "L3", "L4")      # section 19; PROTOCOL-V2.json lead_decisions also holds notes

# Version 1's run records, pinned (OUTCOME.md section 7; FOLD-TABLES, FOLDS, FINAL, GATES).
V1_RUN_SHA256 = {
    "FOLD-TABLES.json": "7aaae9d65db15e3f100b64b442fc8ae6fe54e2f8dacce6732a7d9e09201a2dd2",
    "run/FOLDS.json": "e2ab0237de12ec88c9d35f4d558687f09dccc0c66adb0c6a2b177f3f1d8cec5b",
    "run/FINAL.json": "97f1f9cf3213af8bbcff13ae42b3e2ad0be843e2ee9f41adb8bc0d66fbc305c4",
    "run/GATES.json": "b6f95e04d4caff3d9c6f37dbbf26fcb5701582ee958d6f9e14f483a45108b8f5",
}
# The designers' values of the five fitting people with 3,000 to 14,999 common rows (P7).
EXTRA_SCORES_SHA256 = "fd0440a9e1b5394a24aee71c9b2f02da12d7b493c5e106e50beaafd6a53d0500"
EXTRA_PEOPLE = (31, 33, 37, 47, 53)

# Frozen arms (section 4). R1's gains must equal these exactly (P1).
R1_GAINS = (0.7318526045166256, 0.25301913976066076)
MSTAR = "A3"
MSTAR_SEEDS = (20261128, 20261129, 20261130)
FROZEN_NETWORK_ARMS = ("A2", "A3", "C-stale", "C-nosize", "chest-only", "belly-only")
FROZEN_ARMS = ("R1", "R1d", "A1") + FROZEN_NETWORK_ARMS
NETWORK_FITS = 0

# People (section 5).
MIN_COMMON_ROWS_SCORING = 3_000          # a test person is assessable with at least this many
MIN_COMMON_ROWS_FITTING = 15_000         # unchanged: who was fitted under version 1
J3_MIN_COMMON_ROWS = 15_000              # descriptive row J3
VERDICT_FLOOR = 26                       # assessable test people needed for a verdict
TEST_PEOPLE = 32

# Statistic (section 6) and thresholds.
T1 = math.log(1 / 0.9)                   # 0.10536...
T2 = math.log(1 / 0.7)                   # 0.35667...
THRESHOLDS = {"V1": T1, "V2": T2}
FAMILY_LEVEL = 0.05
INTERVAL_TAIL = 0.025
K_TABLE = {24: 82, 25: 90, 26: 99, 27: 108, 28: 117, 29: 127, 30: 138, 31: 148, 32: 160}

# Mandatory and descriptive rows and flags (sections 10, 11, 12).
BOOTSTRAP_SEED = 20261128
BOOTSTRAP_RESAMPLES = 10_000
TRIM_SHARE = 0.2
SWING_SPLIT_L_PER_S = 0.30
PIPELINE_DOUBT_SHARE = 0.8
CLOPPER_PEARSON_LEVEL = 0.95

# Stage P tolerances (section 14).
REPRODUCTION_TOLERANCE_L_PER_S = 1e-9
EXPORT_TOLERANCE_L_PER_S = 1e-5
REPLAY_TOLERANCE_L_PER_S = 1e-9

# Machine (section 18): as version 1. Stage P records these versions and the freeze requires them.
CPU_SET = tuple(range(8, 16))
THREADS = 8
ENVIRONMENT_PINS = {"python": "3.14.8", "numpy": "2.5.5", "torch": "2.15.0+cpu"}

LABELS = ("Supported", "Harmed", "Practically no change", "Inconclusive", "Not assessable")
