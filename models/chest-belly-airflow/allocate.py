#!/usr/bin/env python3
"""Allocate the 80 people of the chest-belly-airflow study to test and fitting.

The rule uses two published files of the dataset and nothing else: the
checksum manifest (SHA256SUMS.txt) and the subject table (subject-info.csv).
It reads no recording. Both inputs are checked against the SHA-256 values
written below before anything is computed.

Usage (standard library only; run with isolated mode):

    python3 -I allocate.py --self-test
    python3 -I allocate.py --subject-table PATH [--output ALLOCATION.json]
    python3 -I allocate.py --check [--subject-table PATH]

--self-test          runs the rule on invented hashes and groups; reads no file.
--subject-table PATH a local copy of subject-info.csv (the dataset's subject
                     table; it is not kept in this folder because it holds
                     self-reported health details). fetch.py --stage pins
                     obtains it.
--check              recomputes and compares with the committed
                     ALLOCATION.json. With the subject table the comparison
                     is byte for byte. Without it, the keys, file hashes and
                     counts are rechecked and the group rule is not.

The rule (protocol section 3):

    SALT   = "interoceptomics|chest-belly-airflow|v1|10.13026/d767-e709|"
             "6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319"
    key(n) = lowercase hex SHA-256 of the UTF-8 text  SALT + "|" + n + "|" + h(n)
    h(n)   = the SHA-256 the manifest lists for PQ_rawData/Subject{n}_raw.csv
    cell   = the "Trial Classification" text of person n in the subject table

Person 1 is a fitting person by declaration. In each of the eight cells the
other people are ordered by ascending key: the first four are test people,
the rest are fitting people with fold numbers 1 to 6 in that order (person 1
is fold 1 of its cell).
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent

STUDY = "chest-belly-airflow"
DATASET = {
    "title": "Respiratory dataset from PEEP study with expiratory occlusion",
    "version": "1.0.0",
    "doi": "10.13026/d767-e709",
    "licence": "CC BY 4.0",
    "files_url": "https://physionet.org/files/respiratory-dataset/1.0.0/",
}
MANIFEST_NAME = "SHA256SUMS.txt"
MANIFEST_SHA256 = "6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319"
MANIFEST_BYTES = 31949
MANIFEST_ENTRIES = 329
TABLE_NAME = "subject-info.csv"
TABLE_SHA256 = "21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8"
TABLE_BYTES = 80700

SALT = (
    "interoceptomics|chest-belly-airflow|v1|10.13026/d767-e709|"
    "6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319"
)
PEOPLE = 80
CELLS = 8
PER_CELL = 10
TEST_PER_CELL = 4
FOLDS = 6
DECLARED_FITTING = 1
COUNTS_FILE = "PQ_rawData/Subject{n}_raw.csv"
UNITS_FILE = "PQ_rawData/Subject{n}.csv"
RULE_TEXT = (
    "Person 1 is a fitting person by declaration. In each of the eight cells "
    "the other people are ordered by ascending key; the first four are test "
    "people and the rest are fitting people with fold numbers 1 to 6 in that "
    "order, person 1 being fold 1 of its cell."
)
KEY_TEXT = (
    'key(n) = lowercase hex SHA-256 of the UTF-8 text SALT + "|" + n + "|" + h(n); '
    "n is the subject number in decimal without leading zeros; h(n) is the "
    "SHA-256 the manifest lists for PQ_rawData/Subject{n}_raw.csv; the cell is "
    'the "Trial Classification" text of person n in the subject table with '
    "leading and trailing spaces removed."
)
PEOPLE_DIGEST_RULE = (
    "SHA-256 of json.dumps(people, sort_keys=True, separators=(',', ':')) "
    "encoded as ASCII"
)

HEX64 = re.compile(r"[0-9a-f]{64}")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
MAX_MEMBER_BYTES = 5_000_000


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def key(n, raw_sha256):
    return sha256_hex((SALT + "|" + str(n) + "|" + raw_sha256).encode("utf-8"))


def read_manifest(path):
    """Return ({file name: sha256}, byte count) after checking the pin."""
    data = Path(path).read_bytes()
    if sha256_hex(data) != MANIFEST_SHA256:
        raise SystemExit(f"{MANIFEST_NAME}: SHA-256 differs from the pin; stop.")
    entries = {}
    for line in data.decode("ascii").splitlines():
        sha, sep, name = line.partition(" ")
        if not sep or not HEX64.fullmatch(sha) or not name or name != name.strip():
            raise SystemExit(f"{MANIFEST_NAME}: malformed line; stop.")
        if name in entries:
            raise SystemExit(f"{MANIFEST_NAME}: a file name is listed twice; stop.")
        entries[name] = sha
    return entries, len(data)


def read_subject_table(path):
    """Return ({subject number: cell text}, byte count) after checking the pin.

    The published file is a spreadsheet workbook under a .csv name. Only the
    subject number and the "Trial Classification" column are read.
    """
    data = Path(path).read_bytes()
    if sha256_hex(data) != TABLE_SHA256:
        raise SystemExit(f"{TABLE_NAME}: SHA-256 differs from the pin; stop.")

    def member(archive, name):
        if archive.getinfo(name).file_size > MAX_MEMBER_BYTES:
            raise SystemExit(f"{TABLE_NAME}: a workbook part is larger than expected; stop.")
        return ElementTree.fromstring(archive.read(name))

    with zipfile.ZipFile(path) as archive:
        strings = [
            "".join(t.text or "" for t in item.iter(NS + "t"))
            for item in member(archive, "xl/sharedStrings.xml").iter(NS + "si")
        ]
        sheet = member(archive, "xl/worksheets/sheet1.xml")

    def cell_value(cell):
        value = cell.find(NS + "v")  # for a formula cell this is its stored result
        if value is None or value.text is None:
            return None
        if cell.get("t") == "s":
            return strings[int(value.text)]
        return value.text

    rows = {}
    for row in sheet.iter(NS + "row"):
        values = {}
        for cell in row.iter(NS + "c"):
            column = re.match(r"[A-Z]+", cell.get("r")).group(0)
            value = cell_value(cell)
            if value is not None:
                values[column] = value
        if values:
            rows[int(row.get("r"))] = values

    header = {text.strip(): column for column, text in rows.get(1, {}).items()}
    if "Subject Number" not in header or "Trial Classification" not in header:
        raise SystemExit(f"{TABLE_NAME}: expected column headings not found; stop.")
    number_column = header["Subject Number"]
    cell_column = header["Trial Classification"]

    cells = {}
    for r in sorted(rows):
        if r == 1 or number_column not in rows[r]:
            continue
        number = float(rows[r][number_column])
        if number != int(number) or int(number) != r - 1 or cell_column not in rows[r]:
            raise SystemExit(f"{TABLE_NAME}: row {r} is not as expected; stop.")
        cells[int(number)] = rows[r][cell_column].strip()
    return cells, len(data)


def allocate(raw_hashes, cells):
    """Apply the rule. raw_hashes: {n: h(n)}; cells: {n: cell text}.

    Returns {n: (role, fold or None, key)} and the cell names in first-seen
    order by subject number.
    """
    if set(raw_hashes) != set(cells):
        raise SystemExit("Allocation check failed: people differ between the inputs.")
    members = {}
    for n in sorted(cells):
        members.setdefault(cells[n], []).append(n)
    keys = {n: key(n, raw_hashes[n]) for n in raw_hashes}
    result = {}
    for name, people in members.items():
        ordered = sorted((n for n in people if n != DECLARED_FITTING), key=lambda n: keys[n])
        test, rest = ordered[:TEST_PER_CELL], ordered[TEST_PER_CELL:]
        fitting = ([DECLARED_FITTING] if DECLARED_FITTING in people else []) + rest
        for n in test:
            result[n] = ("test", None, keys[n])
        for fold, n in enumerate(fitting, start=1):
            result[n] = ("fitting", fold, keys[n])
    return result, list(members)


def build(manifest_entries, manifest_bytes, cells, table_bytes):
    """Return the allocation document for the real inputs."""
    numbers = list(range(1, PEOPLE + 1))
    counts_files = {n: COUNTS_FILE.format(n=n) for n in numbers}
    units_files = {n: UNITS_FILE.format(n=n) for n in numbers}
    files_present = all(
        counts_files[n] in manifest_entries and units_files[n] in manifest_entries
        for n in numbers
    )
    if not files_present or sorted(cells) != numbers:
        raise SystemExit("Allocation check failed: the inputs do not list people 1 to 80.")
    raw_hashes = {n: manifest_entries[counts_files[n]] for n in numbers}
    result, cell_names = allocate(raw_hashes, cells)

    people = [
        {
            "subject": n,
            "role": result[n][0],
            "fold": result[n][1],
            "key": result[n][2],
            "files": {
                "counts": {"name": counts_files[n], "sha256": manifest_entries[counts_files[n]]},
                "units": {"name": units_files[n], "sha256": manifest_entries[units_files[n]]},
            },
        }
        for n in numbers
    ]
    test = [n for n in numbers if result[n][0] == "test"]
    fitting = [n for n in numbers if result[n][0] == "fitting"]
    folds = {
        str(f): [n for n in fitting if result[n][1] == f] for f in range(1, FOLDS + 1)
    }
    per_cell = [
        {
            "cell": name,
            "people": sum(1 for n in numbers if cells[n] == name),
            "test": sum(1 for n in test if cells[n] == name),
            "fitting": sum(1 for n in fitting if cells[n] == name),
        }
        for name in cell_names
    ]
    used_hashes = [f["sha256"] for p in people for f in p["files"].values()]
    checks = {
        "manifest_sha256_equals_pin": True,
        "subject_table_sha256_equals_pin": True,
        "manifest_has_329_entries": len(manifest_entries) == MANIFEST_ENTRIES,
        "manifest_has_no_repeated_hash": len(set(manifest_entries.values())) == len(manifest_entries),
        "subject_table_lists_people_1_to_80": sorted(cells) == numbers,
        "eight_cells_of_ten": len(per_cell) == CELLS and all(c["people"] == PER_CELL for c in per_cell),
        "all_160_files_listed_with_distinct_hashes": len(set(used_hashes)) == 2 * PEOPLE,
        "eighty_distinct_keys": len({p["key"] for p in people}) == PEOPLE,
        "person_1_is_fitting_fold_1": result[DECLARED_FITTING][:2] == ("fitting", 1),
        "thirty_two_test_and_forty_eight_fitting": len(test) == 32 and len(fitting) == 48,
        "four_test_and_six_fitting_in_each_cell": all(
            c["test"] == TEST_PER_CELL and c["fitting"] == PER_CELL - TEST_PER_CELL for c in per_cell
        ),
        "each_fold_has_eight_people_one_from_each_cell": all(
            len(folds[f]) == CELLS and len({cells[n] for n in folds[f]}) == CELLS for f in folds
        ),
        "test_and_fitting_are_disjoint_and_cover_everyone": sorted(test + fitting) == numbers,
    }
    failed = sorted(name for name, passed in checks.items() if not passed)
    if failed:
        raise SystemExit("Allocation check failed: " + ", ".join(failed))

    people_digest = sha256_hex(
        json.dumps(people, sort_keys=True, separators=(",", ":")).encode("ascii")
    )
    return {
        "schema": "interoceptomics-allocation/1",
        "study": STUDY,
        "dataset": DATASET,
        "inputs": {
            "manifest": {
                "name": MANIFEST_NAME,
                "url": DATASET["files_url"] + MANIFEST_NAME,
                "sha256": MANIFEST_SHA256,
                "bytes": manifest_bytes,
                "entries": len(manifest_entries),
            },
            "subject_table": {
                "name": TABLE_NAME,
                "url": DATASET["files_url"] + TABLE_NAME,
                "sha256": TABLE_SHA256,
                "bytes": table_bytes,
                "people": len(cells),
                "column_used": "Trial Classification",
            },
        },
        "rule": {
            "salt": SALT,
            "key": KEY_TEXT,
            "text": RULE_TEXT,
            "declared_fitting": [DECLARED_FITTING],
            "test_per_cell": TEST_PER_CELL,
            "folds": FOLDS,
        },
        "cells": per_cell,
        "counts": {"people": PEOPLE, "test": len(test), "fitting": len(fitting)},
        "test": test,
        "fitting": fitting,
        "folds": folds,
        "people": people,
        "people_sha256": people_digest,
        "people_sha256_rule": PEOPLE_DIGEST_RULE,
        "checks": checks,
    }


def render(document):
    return json.dumps(document, indent=2) + "\n"


def self_test():
    """Run the rule on invented hashes and groups and check its properties."""
    assert SALT.endswith("|" + MANIFEST_SHA256) and SALT.count("|") == 4
    assert key(7, "ab" * 32) == sha256_hex((SALT + "|7|" + "ab" * 32).encode("utf-8"))
    names = [f"invented group {i}" for i in range(CELLS)]
    for variant in range(3):
        cells = {n: names[(n * 3 + variant) % CELLS] for n in range(1, PEOPLE + 1)}
        sizes = {name: sum(1 for c in cells.values() if c == name) for name in names}
        assert all(size == PER_CELL for size in sizes.values()), sizes
        raw = {n: sha256_hex(f"invented {variant} {n}".encode()) for n in cells}
        result, order = allocate(raw, cells)
        assert sorted(order) == sorted(names) and sorted(result) == sorted(cells)
        assert result[DECLARED_FITTING][:2] == ("fitting", 1)
        for name in names:
            people = [n for n in cells if cells[n] == name]
            test = [n for n in people if result[n][0] == "test"]
            fitting = sorted((n for n in people if result[n][0] == "fitting"), key=lambda n: result[n][1])
            assert len(test) == TEST_PER_CELL and [result[n][1] for n in fitting] == list(range(1, FOLDS + 1))
            others = [n for n in fitting if n != DECLARED_FITTING]
            assert max(result[n][2] for n in test) < min(result[n][2] for n in others)
            assert [result[n][2] for n in others] == sorted(result[n][2] for n in others)
            assert DECLARED_FITTING not in test
        changed = dict(raw)
        changed[2] = sha256_hex(b"another invented hash")
        again, _ = allocate(changed, cells)
        assert again[2][2] != result[2][2]
        assert all(again[n][2] == result[n][2] for n in cells if n != 2)
    print("self-test passed (invented inputs; no file read)")


def check_without_table(manifest_entries, committed):
    """Recheck what the manifest alone allows; the group rule is not rechecked."""
    people = committed["people"]
    problems = []
    if [p["subject"] for p in people] != list(range(1, PEOPLE + 1)):
        problems.append("people are not 1 to 80 in order")
    for p in people:
        n = p["subject"]
        counts, units = COUNTS_FILE.format(n=n), UNITS_FILE.format(n=n)
        if p["files"]["counts"] != {"name": counts, "sha256": manifest_entries.get(counts)}:
            problems.append(f"counts file of person {n}")
        if p["files"]["units"] != {"name": units, "sha256": manifest_entries.get(units)}:
            problems.append(f"units file of person {n}")
        if p["key"] != key(n, manifest_entries.get(counts, "")):
            problems.append(f"key of person {n}")
    test = [p["subject"] for p in people if p["role"] == "test"]
    fitting = [p["subject"] for p in people if p["role"] == "fitting"]
    if test != committed["test"] or fitting != committed["fitting"]:
        problems.append("test and fitting lists")
    if len(test) != 32 or len(fitting) != 48 or people[0]["role"] != "fitting" or people[0]["fold"] != 1:
        problems.append("counts or person 1")
    for f in range(1, FOLDS + 1):
        if committed["folds"][str(f)] != [p["subject"] for p in people if p["fold"] == f]:
            problems.append(f"fold {f}")
        if len(committed["folds"][str(f)]) != CELLS:
            problems.append(f"size of fold {f}")
    digest = sha256_hex(json.dumps(people, sort_keys=True, separators=(",", ":")).encode("ascii"))
    if digest != committed["people_sha256"]:
        problems.append("people digest")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--manifest", type=Path, default=HERE / "pins" / MANIFEST_NAME)
    parser.add_argument("--subject-table", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "ALLOCATION.json")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return
    manifest_entries, manifest_bytes = read_manifest(args.manifest)

    if args.check:
        committed_text = args.output.read_text(encoding="ascii")
        if args.subject_table is None:
            problems = check_without_table(manifest_entries, json.loads(committed_text))
            if problems:
                raise SystemExit("Check failed: " + "; ".join(problems))
            print(
                "check passed for keys, file hashes, counts and digest; the group rule "
                "was not rechecked (give --subject-table for the full comparison)"
            )
            return
        cells, table_bytes = read_subject_table(args.subject_table)
        text = render(build(manifest_entries, manifest_bytes, cells, table_bytes))
        if text != committed_text:
            raise SystemExit("Check failed: the recomputed allocation differs from " + args.output.name)
        print("check passed: recomputed allocation equals " + args.output.name + " byte for byte")
        print("sha256 " + sha256_hex(text.encode("ascii")))
        return

    if args.subject_table is None:
        raise SystemExit("Give --subject-table PATH (see the usage text).")
    if args.output.exists():
        raise SystemExit(f"{args.output.name} exists; it is written once. Use --check to compare.")
    cells, table_bytes = read_subject_table(args.subject_table)
    text = render(build(manifest_entries, manifest_bytes, cells, table_bytes))
    args.output.write_text(text, encoding="ascii")
    print(args.output.name)
    print("sha256 " + sha256_hex(text.encode("ascii")))


if __name__ == "__main__":
    sys.exit(main())
