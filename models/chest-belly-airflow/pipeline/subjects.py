"""The pinned subject table and the allocation (PROTOCOL.md sections 5, 7 and 9).

The published subject table is a spreadsheet workbook under a .csv name. It is read at run
time and never copied into this folder. Only the subject number, the cell ("Trial
Classification") and the five size values of section 9 are read.
"""

import hashlib
import json
import math
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

SUBJECT_TABLE_SHA256 = "21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8"
ALLOCATION_SHA256 = "046384ee429f04c940eda998fe382d69ace0e60ef044c3c0f0e26caa9467cf65"
HERE = Path(__file__).resolve().parent.parent

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_MAX_MEMBER_BYTES = 5_000_000
# Column headings as the workbook writes them (stripped of spaces at the ends). The two chest
# columns are headed "[mm]" but hold centimetres (section 9).
HEADINGS = {
    "subject": "Subject Number",
    "sex": "Sex (M/F)",
    "height_cm": "Height [cm]",
    "weight_kg": "Weight [kg]",
    "cell": "Trial Classification",
    "chest_depth_cm": "Chest Depth [mm]",
    "chest_width_cm": "Chest Width [mm]",
}
SIZE_FROM_TABLE = ("height_cm", "weight_kg", "sex", "chest_depth_cm", "chest_width_cm")


def load_allocation(path=None):
    path = Path(path) if path else HERE / "ALLOCATION.json"
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != ALLOCATION_SHA256:
        raise SystemExit("ALLOCATION.json differs from its pin; stop.")
    return json.loads(data)


def _number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def read_subject_table(path, subjects=None):
    """Return {subject: {"cell", "sex", "height_cm", ...}} for the requested subjects.

    sex is 0 for a woman ("F") and 1 for a man ("M"); a missing or non-numeric size value is
    None (section 9 replaces it later by the mean over the people of the fit).
    """
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SUBJECT_TABLE_SHA256:
        raise SystemExit("subject-info.csv differs from its pin; stop.")
    with zipfile.ZipFile(path) as archive:
        def member(name):
            if archive.getinfo(name).file_size > _MAX_MEMBER_BYTES:
                raise SystemExit("subject-info.csv: a workbook part is larger than expected; stop.")
            return ElementTree.fromstring(archive.read(name))

        strings = ["".join(t.text or "" for t in item.iter(_NS + "t")) for item in member("xl/sharedStrings.xml").iter(_NS + "si")]
        sheet = member("xl/worksheets/sheet1.xml")
    rows = {}
    for row in sheet.iter(_NS + "row"):
        values = {}
        for c in row.iter(_NS + "c"):
            column = re.match(r"[A-Z]+", c.get("r")).group(0)
            v = c.find(_NS + "v")
            if v is None or v.text is None:
                continue
            values[column] = strings[int(v.text)] if c.get("t") == "s" else v.text
        if values:
            rows[int(row.get("r"))] = values
    header = {text.strip(): column for column, text in rows.get(1, {}).items()}
    missing = [h for h in HEADINGS.values() if h not in header]
    if missing:
        raise SystemExit(f"subject-info.csv: headings not found: {missing}; stop.")
    col = {name: header[heading] for name, heading in HEADINGS.items()}
    wanted = None if subjects is None else set(int(s) for s in subjects)
    out = {}
    for r in sorted(rows):
        if r == 1 or col["subject"] not in rows[r]:
            continue
        number = _number(rows[r][col["subject"]])
        if number is None or number != int(number):
            raise SystemExit(f"subject-info.csv: row {r} has no subject number; stop.")
        n = int(number)
        if wanted is not None and n not in wanted:
            continue
        values = rows[r]
        sex_text = (values.get(col["sex"]) or "").strip().upper()
        out[n] = {
            "cell": (values.get(col["cell"]) or "").strip(),
            "sex": {"F": 0.0, "M": 1.0}.get(sex_text),
            "height_cm": _number(values.get(col["height_cm"])),
            "weight_kg": _number(values.get(col["weight_kg"])),
            "chest_depth_cm": _number(values.get(col["chest_depth_cm"])),
            "chest_width_cm": _number(values.get(col["chest_width_cm"])),
        }
    if wanted is not None and set(out) != wanted:
        raise SystemExit("subject-info.csv: a requested subject is missing; stop.")
    return out
