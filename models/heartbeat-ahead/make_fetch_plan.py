#!/usr/bin/env python3
"""Write FETCH-PLAN.json from the four pinned central directories (PROTOCOL.md sections 5, 7, 21).

Usage (standard library only; isolated mode):

    python3 -I make_fetch_plan.py --cd2 FILE --cd3 FILE --cd4 FILE --cd5 FILE --out FETCH-PLAN.json
    python3 -I make_fetch_plan.py --cd2 FILE ... --check FETCH-PLAN.json

Each FILE holds the central directory of experimentN.zip followed by the 98 bytes of end
records, as read by byte range from the archive's last bytes. Nothing else is read: no member
of any archive. The script checks each central directory and tail against its pin, parses every
entry, decides who is eligible, lists each eligible person's members in offset order, joins them
into byte ranges, computes the plan's digest and refuses to write unless the digest equals the
pin. --check recomputes the plan and compares it with an existing file byte for byte.
"""

import argparse
import collections
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

RECORD_URL = "https://zenodo.org/api/records/24024314"
ARCHIVE_URL = "https://zenodo.org/api/records/24024314/files/experiment{n}.zip/content"
ARCHIVES = {
    # n: (size, md5 from the record, central directory offset, bytes, entries, SHA-256 of the
    #     central directory, SHA-256 of the last 98 bytes)
    2: (4544057121, "bdecf4cac89bf9440cf766cf5adec75f", 4542871061, 1185962, 9546,
        "bc8e89d61a1bb2d010754bfca566632d5e5449448e98920a60004b7f0ea6ab77",
        "e5b8d0c329f9614fae7ea6b128630d25dd87b6ddb60721e46c2a41cce172660b"),
    3: (6296694769, "2c2d306b9b98d73c4181e1e27b9f000f", 6295383647, 1311024, 10392,
        "e41b70a08435fb599cc11b7b9eece51e441f90717efdc24abbc122bb176d85d7",
        "d54e1797482ae2b54c57e8e283ab53c80d2fa7dd0d3e91113041f45bb759e2d6"),
    4: (5466045891, "545395d1b5fbe9bd02b4b45ac0afe9eb", 5464916245, 1129548, 8788,
        "35003998fb399f8a61e3b5c6478ae6729f8bdd0df030bda057b68cf0e7eac9f6",
        "b98006547ad94a54c310c2335e6fe503fad12abdd57e0bbb235eae25067e6026"),
    5: (7044792280, "4702cbf271f875318be51e2f4e6df067", 7043506186, 1285996, 9907,
        "89a33002a9cd80130890daca43e9891862d2053d35dc1e282a236ab375e576a1",
        "ea3a044324b2766460e1164c49fadc6539060e639bfdc58bfc4ad8f8ae3823c8"),
}
PLAN_DIGEST = "8603afc4e747bac6f442e86ec24e58611efe9027cf6a8942b164780e819dc45b"
RECORDING = re.compile(
    r"^(?:derivatives/)?sub-(\d+)/ses-(\d+)/(beh|eyetrack)/sub-\1_ses-\2_task-stim(\d+)_(.*)$")
WITH_BELT = ("recording-ecg_physio.json", "recording-ecg_physio.tsv.gz",
             "recording-respiration_physio.json", "recording-respiration_physio.tsv.gz",
             "head_eyetrack.json", "head_eyetrack.tsv.gz", "pupil_eyetrack.json",
             "pupil_eyetrack.tsv.gz", "desc-rpeak_timestamps.tsv.gz")
WITHOUT_BELT = tuple(s for s in WITH_BELT if "respiration" not in s)
TARGET_SUFFIX = "desc-rpeak_timestamps.tsv.gz"
# Root members fetched with the pins of each stage (section 21). D1 takes only .bidsignore and
# dataset_description.json of experiments 4 and 5; D2 takes the root members of all four.
ROOT_D1 = (".bidsignore", "dataset_description.json")
ROOT_D2 = {4: (".bidsignore", "dataset_description.json", "participants.json", "participants.tsv", "README.md"),
           5: (".bidsignore", "dataset_description.json", "participants.json", "participants.tsv", "README.md"),
           2: ("dataset_description.json", "participants.json", "participants.tsv"),
           3: ("dataset_description.json", "participants.json", "participants.tsv")}


class PlanError(Exception):
    pass


def parse_central_directory(blob, n):
    """Entries of experimentN.zip from its central directory and end records (zip64)."""
    size, _md5, cd_offset, cd_bytes, cd_entries, cd_sha, tail_sha = ARCHIVES[n]
    if len(blob) != cd_bytes + 98:
        raise PlanError(f"experiment {n}: expected {cd_bytes + 98} bytes, got {len(blob)}")
    cd, tail = blob[:-98], blob[-98:]
    if hashlib.sha256(cd).hexdigest() != cd_sha:
        raise PlanError(f"experiment {n}: central directory differs from its pin")
    if hashlib.sha256(tail).hexdigest() != tail_sha:
        raise PlanError(f"experiment {n}: end records differ from their pin")
    if tail[:4] != b"PK\x06\x06" or tail[56:60] != b"PK\x06\x07" or tail[76:80] != b"PK\x05\x06":
        raise PlanError(f"experiment {n}: end records are not zip64 end, locator and end")
    entries_total, size_cd, offset_cd = struct.unpack("<QQQ", tail[32:56])
    if (entries_total, size_cd, offset_cd) != (cd_entries, cd_bytes, cd_offset):
        raise PlanError(f"experiment {n}: zip64 end record does not match the pin")
    entries, p = [], 0
    while p < len(cd):
        if cd[p:p + 4] != b"PK\x01\x02":
            raise PlanError(f"experiment {n}: bad central directory signature at {p}")
        (_vm, _vn, flag, method, _mt, _md, crc, csize, usize, nlen, xlen, clen, _disk, _ia, _ea,
         offset) = struct.unpack("<HHHHHHIIIHHHHHII", cd[p + 4:p + 46])
        name = cd[p + 46:p + 46 + nlen].decode("utf-8")
        extra = cd[p + 46 + nlen:p + 46 + nlen + xlen]
        q = 0
        while q + 4 <= len(extra):
            hid, hlen = struct.unpack("<HH", extra[q:q + 4])
            data = extra[q + 4:q + 4 + hlen]
            if hid == 1:
                k = 0
                if usize == 0xFFFFFFFF:
                    usize = struct.unpack("<Q", data[k:k + 8])[0]
                    k += 8
                if csize == 0xFFFFFFFF:
                    csize = struct.unpack("<Q", data[k:k + 8])[0]
                    k += 8
                if offset == 0xFFFFFFFF:
                    offset = struct.unpack("<Q", data[k:k + 8])[0]
                    k += 8
            q += 4 + hlen
        if flag != 0:
            raise PlanError(f"experiment {n}: general flag {flag} on {name}")
        entries.append({"name": name, "method": method, "crc32": f"{crc:08x}", "csize": csize,
                        "size": usize, "offset": offset})
        p += 46 + nlen + xlen + clen
    if len(entries) != cd_entries:
        raise PlanError(f"experiment {n}: {len(entries)} entries, pin says {cd_entries}")
    entries.sort(key=lambda e: e["offset"])
    for i, e in enumerate(entries):
        e["last"] = (entries[i + 1]["offset"] if i + 1 < len(entries) else cd_offset) - 1
    return entries


def member_row(e):
    return [e["name"], e["offset"], e["last"], e["csize"], e["size"], e["crc32"], e["method"]]


def plan_experiment(n, entries):
    """Complete recordings, eligibility, members and joined ranges of one experiment."""
    need = WITH_BELT if n in (4, 5) else WITHOUT_BELT
    recordings = collections.defaultdict(dict)
    people = set()
    for e in entries:
        m = RECORDING.match(e["name"])
        if m:
            sub, ses, _kind, stim, suffix = m.groups()
            people.add(sub)
            derived = e["name"].startswith("derivatives/")
            if suffix in need and derived == (suffix == TARGET_SUFFIX):
                recordings[(sub, ses, stim)][suffix] = e
            continue
        m = re.match(r"^sub-(\d+)/", e["name"])
        if m:
            people.add(m.group(1))
    index = {e["offset"]: i for i, e in enumerate(entries)}
    out = {}
    for sub in sorted(people):
        complete = sorted(k[1:] for k, v in recordings.items() if k[0] == sub and all(s in v for s in need))
        per_session = collections.Counter(ses for ses, _ in complete)
        if n in (4, 5):
            eligible = len(complete) == 6
        else:
            eligible = per_session.get("01", 0) >= 3 and per_session.get("02", 0) >= 3
        person = {"eligible": eligible, "complete_recordings": [[s, t] for s, t in complete]}
        if eligible:
            members = sorted((recordings[(sub, s, t)][x] for s, t in complete for x in need),
                             key=lambda e: e["offset"])
            ranges, joined = [], []
            for e in members:
                if ranges and ranges[-1][1] + 1 == e["offset"]:
                    ranges[-1][1], ranges[-1][2] = e["last"], e["offset"]
                    continue
                if ranges and n in (2, 3):
                    between = entries[index[ranges[-1][2]] + 1:index[e["offset"]]]
                    if between and between[0]["offset"] == ranges[-1][1] + 1 and all(
                            b["name"].endswith(".json") or b["name"].endswith("/") for b in between):
                        joined += [b["name"] for b in between]
                        ranges[-1][1], ranges[-1][2] = e["last"], e["offset"]
                        continue
                ranges.append([e["offset"], e["last"], e["offset"]])
            person["members"] = [member_row(e) for e in members]
            person["ranges"] = [[a, b] for a, b, _ in ranges]
            person["bytes"] = sum(b - a + 1 for a, b, _ in ranges)
            person["joined_members_never_decoded"] = joined
            for name in joined:
                if not re.match(rf"^(derivatives/)?sub-{sub}/", name):
                    raise PlanError(f"experiment {n}: joined member {name} is not sub-{sub}'s")
        out[f"sub-{sub}"] = person
    return out


def root_range(entries, names):
    """One byte range covering exactly the named root members, which must be adjacent."""
    chosen = [e for e in entries if e["name"] in names]
    if sorted(e["name"] for e in chosen) != sorted(names):
        raise PlanError(f"root members missing: {sorted(set(names) - {e['name'] for e in chosen})}")
    chosen.sort(key=lambda e: e["offset"])
    for a, b in zip(chosen, chosen[1:]):
        if a["last"] + 1 != b["offset"]:
            raise PlanError(f"root members {a['name']} and {b['name']} are not adjacent")
    return {"range": [chosen[0]["offset"], chosen[-1]["last"]], "members": [member_row(e) for e in chosen]}


def digest_of(people_by_experiment):
    lease = {f"experiment{n}": {s: {"members": p["members"], "ranges": p["ranges"]}
                                for s, p in people.items() if p["eligible"]}
             for n, people in people_by_experiment.items()}
    blob = json.dumps(lease, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    return hashlib.sha256(blob).hexdigest()


def build(paths):
    people, archives = {}, {}
    for n in (2, 3, 4, 5):
        blob = Path(paths[n]).read_bytes()
        entries = parse_central_directory(blob, n)
        people[n] = plan_experiment(n, entries)
        size, md5, cd_offset, cd_bytes, cd_entries, cd_sha, tail_sha = ARCHIVES[n]
        archives[f"experiment{n}"] = {
            "url": ARCHIVE_URL.format(n=n), "size": size, "md5_record": md5,
            "central_directory": {"offset": cd_offset, "bytes": cd_bytes, "entries": cd_entries,
                                  "sha256": cd_sha},
            "tail": {"range": [size - 98, size - 1], "sha256": tail_sha},
            "root_D1": root_range(entries, ROOT_D1) if n in (4, 5) else None,
            "root_D2": root_range(entries, ROOT_D2[n]),
            "deflated_members": sum(1 for e in entries if e["method"] == 8),
            "stored_members": sum(1 for e in entries if e["method"] == 0),
        }
    digest = digest_of(people)
    if digest != PLAN_DIGEST:
        raise PlanError(f"plan digest {digest} differs from the pin {PLAN_DIGEST}")
    totals = {}
    for n in (2, 3, 4, 5):
        el = {s: p for s, p in people[n].items() if p["eligible"]}
        totals[f"experiment{n}"] = {"listed": len(people[n]), "eligible": len(el),
                                    "ranges": sum(len(p["ranges"]) for p in el.values()),
                                    "bytes": sum(p["bytes"] for p in el.values())}
    return {
        "schema": "interoceptomics-fetch-plan/1",
        "study": "heartbeat-ahead",
        "protocol_version": 1,
        "dataset": {"name": "The Brain, Body, and Behavior Dataset (BBBD)", "version": "1.2",
                    "doi": "10.5281/zenodo.24024314", "record_url": RECORD_URL,
                    "licence": "CC BY 4.0"},
        "made_from": "the four pinned central directories and end records only (no member of any archive)",
        "eligibility": {
            "complete_recording": "the central directory lists, for that person, session and video, every member of "
                                  "members_per_recording (the R-peak table under derivatives/, the rest not)",
            "members_per_recording": {"experiments 4 and 5": list(WITH_BELT), "experiments 2 and 3": list(WITHOUT_BELT)},
            "experiments 4 and 5": "all six recordings complete",
            "experiments 2 and 3": "at least 3 complete recordings in each session",
        },
        "joining": "spans of one person are joined where one ends exactly where the next begins; in experiments 2 "
                   "and 3 two ranges are also joined when every member between them is a JSON sidecar or an empty "
                   "directory entry, which is fetched and never decoded",
        "digest_rule": "SHA-256 of json.dumps({experimentN: {sub-XX: {\"members\": [[name, offset, last_byte, "
                       "compressed_size, size, crc32, method], ...] in offset order, \"ranges\": [[first, last], ...]}}} "
                       "over all eligible people, sort_keys=True, separators=(',', ':'), ensure_ascii=True); crc32 as "
                       "eight lower-case hex digits",
        "digest": digest,
        "archives": archives,
        "totals": totals,
        "people": {f"experiment{n}": people[n] for n in (2, 3, 4, 5)},
    }


def encode(plan):
    return (json.dumps(plan, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for n in (2, 3, 4, 5):
        ap.add_argument(f"--cd{n}", required=True)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--out")
    group.add_argument("--check")
    a = ap.parse_args(argv)
    paths = {n: getattr(a, f"cd{n}") for n in (2, 3, 4, 5)}
    try:
        data = encode(build(paths))
    except PlanError as error:
        print(f"refused: {error}", file=sys.stderr)
        return 3
    if a.check:
        same = Path(a.check).read_bytes() == data
        print("FETCH-PLAN.json is reproduced byte for byte" if same else "FETCH-PLAN.json differs")
        return 0 if same else 1
    out = Path(a.out)
    if out.exists():
        print(f"refused: {out} exists", file=sys.stderr)
        return 3
    out.write_bytes(data)
    print(f"written {out}: digest {PLAN_DIGEST}, SHA-256 {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
