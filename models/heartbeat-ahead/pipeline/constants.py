"""Every fixed number of protocol version 1 (PROTOCOL.md sections 7 to 19). Nothing here is set
from data; the numbers set at stage S2 by the rules of section 14 are written to FREEZE.json."""

import math

STUDY = "heartbeat-ahead"
PROTOCOL_VERSION = 1
FS = 128                                  # samples per second of every released signal
SCALING_SAMPLES = 2048                    # the first 16 s of each recording
ISSUE_STEP = 0.5                          # s between issue times
G_DEFAULT = 0.25                          # guard gap before C-reach (s)
G_STEP = 0.05                             # g is rounded up to a multiple of this
G_LIMIT = 1.0                             # above this, return to the lead
HISTORY = 32.0                            # t0 is the smallest multiple of 0.5 s at least HISTORY + g
DELAY = 16.0                              # the delayed twin reads 16 s earlier
MAIN_HORIZON = 2.0
HORIZONS = (1.0, 2.0, 4.0, 8.0)
SHUFFLE_STEP = 0.25                       # V is a multiple of 0.25 s

# Video durations (s) from section 7 of the pinned llms-full.txt (SHA-256 914475c8...),
# keyed by (experiment, stim number).
DURATION = {
    (2, 1): 184.773, (2, 2): 142.930, (2, 3): 388.758, (2, 4): 369.031, (2, 5): 150.164,
    (3, 1): 261.031, (3, 2): 362.836, (3, 3): 342.609, (3, 4): 385.500, (3, 5): 262.430, (3, 6): 268.453,
    (4, 1): 184.797, (4, 2): 388.758, (4, 3): 362.906, (4, 4): 142.945, (4, 5): 261.102, (4, 6): 268.531,
    (5, 1): 184.797, (5, 2): 388.758, (5, 3): 362.906,
}
DURATION_TOLERANCE = 1.0                  # |n/128 - D| <= 1 s
LENGTH_CUT_SAMPLES = 2                    # signal files of a recording may differ by this; cut to shortest
EYE_EXCESS_PER_MILLION = 100              # revision 1: the eye-tracker files may be longer than the amplifier files
                                          # by 2 samples plus 100 ppm of the recording's n, rounded up
AMPLIFIER_STREAMS = ("ecg", "belt")       # recorded by the amplifier (one clock)
EYE_STREAMS = ("pupil", "head")           # recorded by the eye tracker, joined to the amplifier's clock
MISSING_TOKENS = ("n/a", "NaN", "nan", "")
HEAD_CODES = (-32768.0, 32768.0, 100000000.0)
PUPIL_MIN = 1.0                           # revision 1: a pupil value below 1 camera-sensor pixel is missing
COLUMNS = {"ecg": 1, "belt": 1, "pupil": 1, "head": 3}

# Detector (section 9, block H)
ECG_BAND = (5.0, 20.0)
ECG_POLARITY_HIGHPASS = 0.5               # polarity and beat times on the ECG high-passed at 0.5 Hz
ENERGY_SAMPLES = 19                       # 0.15 s
CONFIRM_SAMPLES = 19                      # the energy stays below the maximum for 0.15 s
REFRACTORY_SAMPLES = 32                   # 0.25 s
THRESHOLD_SHARE = 0.3
THRESHOLD_BEATS = 8
START_PERCENTILE = 98.0
POLARITY_PERCENTILES = (99.5, 0.5)
PEAK_BEFORE_SAMPLES = 19                  # beat time searched 0.15 s before ...
PEAK_AFTER_SAMPLES = 2                    # ... to 0.02 s after the energy maximum (2.56 -> 2 samples)
ECG_GAP_INVALID = 0.1                     # an interval spanning more than 0.1 s of missing ECG is invalid
H_INTERVALS = 8

# Blocks
BELT_BAND = (0.05, 1.0)
B_BINS, B_BIN_SAMPLES = 32, 32            # 32 bins of 0.25 s over 8 s
LONG_SAMPLES = 2048                       # 16 s
E_BINS, E_BIN_SAMPLES = 16, 64            # 16 bins of 0.5 s over 8 s
SHORT_SAMPLES = 256                       # 2 s
E_SAMPLES = 1024                          # 8 s
BLINK_MIN, BLINK_MAX = 11, 64             # runs of 0.08 to 0.5 s (samples, inclusive)
SEQ_STEPS, SEQ_BIN = 64, 32               # 64 bins of 0.25 s over 16 s
BLOCK_SIZES = {"H": 12, "B": 34, "E": 69, "E_pupil": 19, "E_head": 50}

# Quality rules (section 10)
HP_MIN, HP_MAX = 300.0, 2000.0
TARGET_NEIGHBOURS = 5                     # before and after
TARGET_NEIGHBOURS_MIN = 4
TARGET_TOLERANCE = 0.30
LAST_BEAT_MAX_AGE = 2.5
BELT_SD_RANGE = (0.05, 20.0)
BELT_MISSING_MAX = 0.10
E_VALID_SHARE = 0.5
PERSON_ROWS = 600
PERSON_RECORDINGS = 3
RECORDING_ROWS = 50
VERDICT_FLOOR = 24
TRANSFER_FLOOR = 20
TEMPLATE_MIN_PEOPLE = 5

# Fitting (section 12)
RIDGE_PENALTIES = (0.1, 1.0, 10.0, 100.0, 1000.0)
MLP_HIDDEN = 64
MLP_L2 = (0.0001, 0.01)                   # Adam with coupled L2 on the weights (not the biases)
MLP_RATE, MLP_BATCH, MLP_UPDATES = 0.001, 512, 4000
SEQ_HIDDEN, SEQ_HEAD = 32, 32
SEQ_RATE, SEQ_BATCH, SEQ_UPDATES = 0.002, 256, 3000
NET_SEEDS = (20261201, 20261202, 20261203)
SEQUENCE_KEPT = True                      # C0 fill-in from the timing probe (section 23)
FAMILY_MARGIN = 0.99
EXPORT_TOLERANCE_MS = 1e-4
EXPORT_EVERY = 25
FOLDS = 5

# Statistics (section 15)
T_REF = math.log(1 / 0.98)
T_TWIN = math.log(1 / 0.99)
FAMILY_LEVEL = 0.05
INTERVAL_TAIL = 0.025
TRANSFER_TAIL = 0.0125
TRANSFER_LEVEL = 0.025
CLOPPER_PEARSON_LEVEL = 0.95
BOOTSTRAP_SEED = 20261205
BOOTSTRAP_RESAMPLES = 10000
TRIM_SHARE = 0.2

# Seeds of draws
CAUSALITY_SEED = 20261206
CAUSALITY_ROWS = 200
CAUSALITY_INPUT_TOLERANCE = 1e-9
CAUSALITY_FORECAST_TOLERANCE_MS = 1e-6
SHUFFLE_SEED = 20261207
OPCHAR_SEED = 20261205
OPCHAR_REPLICATES = 20000
OPCHAR_TEST_PEOPLE = 30

# Development checks (section 14)
CODE_RUN_SECONDS = 0.1
CODE_PEOPLE_SHARE = 0.5
CODE_PERCENTILES = (0.1, 99.9)
RANGE_PERCENTILES = (2.0, 98.0)           # plausible range: [A - W, B + W], W = B - A
RANGE_STREAMS = ("pupil", "head_x", "head_y", "head_z")   # the streams with a plausible range (not the ECG or belt)
INTERP_WINDOW = 17                        # samples (0.133 s) of the noise-relative smoothness test
INTERP_FRACTION = 0.1                     # a window is too smooth below 0.1 x max(nu, nu_S)
INTERP_REFERENCE_PERCENTILE = 25.0        # nu: this percentile of s over the clean windows (the noise floor)
INTERP_RUN = 33                           # samples (0.258 s): the shortest stretch that counts
INTERP_RIPPLE_SHARE = 1.5e-5              # eps >= this x L (the level): above the ripple of a common resampler
                                          # on a straight line (1.06e-5 of the level for a 32/125 polyphase filter)
INTERP_PRINT_STEPS = 2.0                  # eps >= 2 print steps (a straight line rounded to the print leaves ~0.7 step)
INTERP_DECIDABLE = 10.0                   # decidable if nu >= 10 eps (so nu >= 20 print steps and >= 1.5e-4 x level)
INTERP_CENTRED = ("ecg", "belt", "head_x", "head_y", "head_z")   # level L taken about the median: the ECG and the
                                          # belt (integer decimation, no ripple on a line) and, by revision 1, the
                                          # head coordinates (large fixed offsets that carry no signal)
INTERP_STREAM_FLOOR = ("belt", "pupil", "head_x", "head_y", "head_z")   # tested against max(nu, nu_S), nu_S the
                                          # stream's floor (median nu over development recordings); not the ECG
INTERP_STREAM_FLOOR_SHARE = 0.2           # with nu_S: decidable only if nu >= 0.2 nu_S
INTERP_COVER = 0.01                       # more than 1% of a stream's samples ...
INTERP_PEOPLE_SHARE = 0.2                 # ... in more than a fifth of development people
PUPIL_BLINK_RATE_MIN = 1.0                # per minute (median over development people)
PUPIL_MISSING_MIN = 0.0025                # share (median over development people)
REACH_RUN = 13                            # runs of at least 0.1 s of missing or zero samples
REACH_CLEAN = 128                         # after at least 1.0 s of valid samples
REACH_BASE = (128, 64)                    # baseline from 1.0 s to 0.5 s before the run
REACH_LOOK = 64                           # edge searched over the 64 samples before (and after) the run
REACH_K = 4.0
REACH_PERSON_PERCENTILE = 90.0
REACH_MIN_RUNS = 10
REACH_MARGIN = 0.10
TRANSITION_SEGMENT = 1024                 # Welch segments of the anti-alias transition estimate (ECG and belt)
TRANSITION_REFERENCE_HZ = (30.0, 50.0)    # the spectrum's reference level: its median over this band (dB)
TRANSITION_FROM_HZ = 50.0                 # the edges are searched above this frequency ...
TRANSITION_MAINS_HZ = (58.0, 62.0)        # ... leaving out the mains band
TRANSITION_LEVELS_DB = (3.0, 20.0)        # f3 and f20: the lowest frequencies 3 dB and 20 dB below the reference
TRANSITION_MIN_WIDTH_HZ = 0.125           # f20 - f3 is taken as at least one Welch bin (128 / 1024 Hz)
TRANSITION_REACH_FACTOR = 3.0             # implied reach = 3 / max(f20 - f3, 0.125 Hz) seconds
DETECT_MATCH = 0.1
DETECT_FROM = 16.0
DETECT_BAD_SHARE = 0.02
DETECT_PEOPLE_SHARE = 0.2
LENGTH_TOLERANCE_SAMPLES = 128
LENGTH_PEOPLE_SHARE = 0.2
MASK_SHARE_MIN = 0.8
MASK_TAIL_WARN = 0.10

# The lead's answers to L1 to L11 that this code implements (PROTOCOL.md section 26). Stage S2 stops if
# PROTOCOL.json records another answer, or no answer or date, for any of them.
LEAD_ANSWERS = {"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes", "L5": "yes", "L6": "yes", "L7": "yes",
                "L8": "yes", "L9": "yes", "L10": "yes", "L11": "yes"}

# Labelling of the results (section 20); the second applies only if the causality test failed at S3 and
# DEVIATIONS.md names the SHA-256 of CAUSALITY.json (section 22).
LABELLING = "held-out test under protocol version 1"
LABELLING_IF_CAUSALITY_FAILED = ("held-out test under protocol version 1, with a failed causality test at stage S3 "
                                 "(a numbered deviation)")
