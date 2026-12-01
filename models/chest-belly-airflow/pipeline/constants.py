"""Numbers fixed by the protocol (PROTOCOL.json governs), and the numbers set at stage S1.

Rows are numbered from 1 in the protocol. Arrays in this package are indexed from 0, so
row r is element r - 1.
"""

import math

# Reading a recording (PROTOCOL.json reading_a_recording)
COUNT_COLUMNS = 6                    # time stamp and five counts are read by position
PRESSURE_MID_COUNT = 8192
CMH2O_PER_COUNT = 0.010727990391484985
OFFSET_INSPIRATORY_CMH2O = 0.150     # the authors subtract -0.150 cmH2O
OFFSET_EXPIRATORY_CMH2O = 0.064      # the authors subtract -0.064 cmH2O
IDLE_COUNT_INSPIRATORY = 8178.02
IDLE_COUNT_EXPIRATORY = 8186.03
K_FLOW = 1.0761052198330656          # L/s per square root of cmH2O
ONE_COUNT_FLOW = 0.1115              # L/s, one count of pressure near zero flow
TAPE_COUNTS_PER_TURN = 4096
TAPE_WOUND_MM = 108.0
TAPE_RADIUS_MM = 22.0
TAPE_RADIUS_LOSS_PER_TURN_MM = 0.15

# Task (PROTOCOL.json task)
FIRST_ISSUE_ROW = 9000
STEP_ROWS = 4
E_CAP = 100_000
TARGET_ROWS = 20
RUNNING_MEAN_ROWS = 6000
LEVEL_ROWS = 3000
SIZE_ROWS = 500
STALE_ROWS = 400
A1_STEPS = 50
A2_STEPS = (25, 50)
A3_STEPS = 125
LATER_WINDOWS_ROWS = (20, 50, 100)     # the horizon ladder; its rows: features.later_window_person
RATE_TOLERANCE = 0.02

# Quality rules (PROTOCOL.json quality_rules)
UNIT_TOLERANCE_CMH2O = 0.0001
UNIT_TOLERANCE_MM = 0.001
UNIT_SHARE = 0.999
RAIL_LOW_COUNT = 1638
RAIL_HIGH_COUNT = 14746
DNBT_WINDOW_ROWS = 1501
TAPE_JUMP_MM = 1.0
FAULT_ZONE_ROWS_AFTER = 100
MIN_TARGET_VALID_IN_RUNNING_MEAN = 3000
LOOKBACK_ROWS = 3400
MIN_COMMON_ROWS = 15_000
VERDICT_NEEDS_TEST_PEOPLE = 26
SOURCE_MISMATCH_STOP = 5

# Arms (PROTOCOL.json arms)
R1_CHANGE_ROWS = 20
R1D_DELAYS = tuple(range(26))
A1_PENALTIES = (0.1, 1.0, 10.0, 100.0, 1000.0)
U1_FIRST_ROW = 24
U1_LAST_ROW = 6000
U1_MIN_ROWS = 500

# Fitting (PROTOCOL.json fitting)
LEARNING_RATE = 0.001
WEIGHT_DECAY = 0.0001
A2_BATCH, A2_UPDATES = 1024, 20_000
A3_BATCH, A3_UPDATES = 256, 10_000
SEEDS = (20261128, 20261129, 20261130)
FOLD_SEED = 20261128
THREADS = 8
CPU_SET = tuple(range(8, 16))
EXPORT_TOLERANCE = 0.00001

# Model choice (PROTOCOL.json model_selection)
MSTAR_TOLERANCE = 1.01
CANDIDATE_ORDER = ("A1", "A2", "A3")

# Slow-fit rule (PROTOCOL.json stop_rules, fit_time_estimates_seconds)
FIT_ESTIMATE_SECONDS = {"A2": 60.0, "A3": 120.0}
FIT_STOP_ABOVE_SECONDS = {"A2": 120.0, "A3": 240.0}
UPDATES_AFTER_THE_CUT = {"A2": 10_000, "A3": 5_000}

# Gates (PROTOCOL.json gates_before_the_freeze)
CAUSALITY_ROWS = 200
CAUSALITY_SEED = 20261128
CAUSALITY_TOLERANCE_INPUTS = 1e-9
CAUSALITY_TOLERANCE_OUTPUTS = 1e-6
CAUSALITY_NOISE_DRAWS_PER_ROW = 6     # S1 completion (2 December 2026): six numbers per later row,
CAUSALITY_NOISE_END = 16384           # whole numbers 0 to 16,383; the first of the six is not used
SENSITIVITY_NEEDED = 40
HALF_WIDTH_Z = 1.96
TEST_PEOPLE = 32
DETECTABLE_FACTOR = 0.545
DETECTABLE_LIMIT = 0.20
SPREAD_DDOF = 1                       # S1 completion (2 December 2026): s is the sample standard deviation

# Scoring (PROTOCOL.json scoring, labels)
BOOTSTRAP_SEED = 20261128
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SHAPE = (10_000, 8, 4)
SIGN_FLIP_SEED = 20261129
SIGN_FLIPS = 100_000
FAMILY_LEVEL = 0.05
THRESHOLDS = {"V1": 0.10, "V2": 0.30}
NO_MASK_PRESSURE_BELOW_CMH2O = 2.0
STEP_ROUNDING_CMH2O = 0.5
STEP_MEDIAN_ROWS = 500

# Rules of the S1 items (PROTOCOL.json s1_numbers)
NOISE_ROWS = 6000
NOISE_BAND_MULTIPLE = 8
NOISE_BAND_FLOOR_COUNTS = 2
E_ROUND_TO = 1000
E_GUARD_BELOW = 80_000
RATE_BLOCK_ROWS = 6000
RATE_GUARD_PEOPLE = 4
SPLIT_GUARD_SHARE = 0.02
DNBT_GUARD_SHARE = 0.05
TAPE_RANGE_GUARD_SHARE = 0.02
COMMON_GUARD_PEOPLE = 40
TARGET_NOISE_MIN_ROWS = 1500
TARGET_NOISE_GUARD_L_PER_S = 0.05
TARGET_NOISE_MIN_PEOPLE = 24
ZERO_SHARE_LIMIT = 0.25
SHUTTER_LOOKBACK_ROWS = 10
SHUTTER_FLOW_BEFORE_L_PER_S = -0.3
SHUTTER_FLOW_NEAR_ZERO_L_PER_S = 0.1115
SHUTTER_BIN_CMH2O = 0.25
SHUTTER_HISTOGRAM_TOP_CMH2O = 10.0
SHUTTER_RUN_STARTS_ABOVE_CMH2O = 0.5
SHUTTER_RUN_AT_LEAST_CMH2O = 1.0
SHUTTER_DEFAULT_R_CMH2O = 1.0
SHUTTER_FLAG_ROWS_AFTER = 100
SHUTTER_DROP_SHARE = 0.10
MOVEMENT_CHANGE_ROWS = 100
MOVEMENT_PERCENTILE = 99
MOVEMENT_FLAG_ROWS = 500
MEASURED_WINDOWS_ROWS = (4, 20, 100, 200, 400, 500, 3000, 6000)

# The numbers set at stage S1 on the 48 fitting people (PROTOCOL.json s1_numbers values),
# frozen at seal C1.
S1 = {
    "G_seconds": 0.1,                                   # item 2, confirmed
    "tape_steps_divided_by_row_period": False,          # item 1: every rate within 2% of the median
    "band_counts": {"gauge": 60, "inspiratory": 12, "expiratory": 15},   # item 3
    "E": 100_000,                                       # item 4
    "smallest_tape_range_mm": 1.0,                      # item 6, confirmed
    "shutter_R_cmH2O": 6.625,                           # item 10
    "shutter_flag_dropped": False,                      # item 10
    "movement_mm_per_100_rows": {"chest": 4.795334815736339, "belly": 4.734819582622464},   # item 11
    "updates": {"A2": A2_UPDATES, "A3": A3_UPDATES},    # item 12: the slow-fit rule did not cut them
}


def s1_value(name):
    """Return an S1 number; refuse to run with one that S1 has not set."""
    value = S1[name]
    if value is None or (isinstance(value, dict) and any(v is None for v in value.values())):
        raise RuntimeError(f"S1 number {name!r} has not been set")
    return value


assert abs(math.sqrt(CMH2O_PER_COUNT) * K_FLOW - ONE_COUNT_FLOW) < 5e-4
