"""Version 1's code, imported unchanged.

Every version 1 file that version 2 imports is checked against its SHA-256 at Interoceptomics
commit 16a6586 before it is imported. A changed byte stops the import.
"""

import hashlib
import sys
from pathlib import Path

V1_FOLDER = Path(__file__).resolve().parent.parent.parent      # models/chest-belly-airflow
V1_COMMIT = "16a6586"
V1_CODE_SHA256 = {
    "pipeline/__init__.py": "7ea197ced6d38ce26facc2cadf882cbb6814aff25f921f8b9e74b05d570a653d",
    "pipeline/constants.py": "d48708a0e6408e0bd76b9b660d7ad7c58f5174ac6d9fb5331af4983a465af4e7",
    "pipeline/features.py": "5405be83889860497a41a9d88dbb6aaa81b3a52863f0bf67f4baec92e6861e40",
    "pipeline/fitting.py": "77ec78107e15b893066d2593fcb10ef909fdf63394ab2c50c240b3243b7f33c4",
    "pipeline/gates.py": "9d3f5647a512891707eda7880c62965cf515cbfe6e618d068cb64aa7d9f5c3d8",
    "pipeline/quality.py": "96883a1dde4d454892d82ec5d2f5746370ba3dff8f5d986c5e2a8e3da604c783",
    "pipeline/reading.py": "145360f23b3bb1b2bb74b7decc1e5e1604fdb788d002f63e6dac03087ae0aaf2",
    "pipeline/s1.py": "303314441ec184f3febc7f6cab5a6f5b89b021d1a7f0bd228c9d956f347b7fe8",
    "pipeline/scoring.py": "26ec4c61ef0485b9bffd815778fb5db30fc63638288694d1e200527bdcb8b5ef",
    "pipeline/selection.py": "c489066cecc9fa76e57309048bf3a6fcc96481eebf5e3bee3041d03006518c86",
    "pipeline/subjects.py": "ab732b12b1e0340b6bed282852d0482026e0eaf751b8753ab35cd8b887ee7c7f",
    "pipeline/timing.py": "4e8077cbdc8fb0896db6cdaecdbf9545e347bec51d1becb5bef172339920996a",
    "run_s2.py": "91c8bb5a29bb73b76db5c7fa79d3df6d3c72ee8695c37e97d7f558ac2deba6ec",
    "ALLOCATION.json": "046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65",
}


def changed_files():
    bad = []
    for relative, digest in V1_CODE_SHA256.items():
        path = V1_FOLDER / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            bad.append(relative)
    return bad


def load():
    """Check version 1's files, then make its folder importable. Returns the folder.

    The folder goes at the end of the search path, so that version 1's downloader (../fetch.py)
    never takes the place of this folder's fetch.py; check_origins() then confirms that every
    module imported below is the checked file of version 1's folder."""
    bad = changed_files()
    if bad:
        raise SystemExit(f"Version 1 files differ from commit {V1_COMMIT}: {bad}; stop.")
    if str(V1_FOLDER) not in sys.path:
        sys.path.append(str(V1_FOLDER))
    return V1_FOLDER


def check_origins(modules):
    """Every module must come from its checked file in version 1's folder."""
    for module in modules:
        path = Path(module.__file__).resolve()
        relative = path.relative_to(V1_FOLDER).as_posix() if path.is_relative_to(V1_FOLDER) else None
        if relative not in V1_CODE_SHA256:
            raise SystemExit(f"{module.__name__} was imported from {path}, not from version 1's checked files; stop.")


load()

import run_s2  # noqa: E402,F401  (version 1's S2 runner: weight loading helpers)
from pipeline import constants as k1  # noqa: E402,F401
from pipeline import features as fe  # noqa: E402,F401
from pipeline import fitting as ft  # noqa: E402,F401
from pipeline import gates as gates1  # noqa: E402,F401
from pipeline import quality as q1  # noqa: E402,F401
from pipeline import reading as rd  # noqa: E402,F401
from pipeline import s1 as s1rules  # noqa: E402,F401
from pipeline import scoring as sc1  # noqa: E402,F401
from pipeline import selection as sel  # noqa: E402,F401
from pipeline import subjects as sj  # noqa: E402,F401

check_origins((run_s2, k1, fe, ft, gates1, q1, rd, s1rules, sc1, sel, sj))
