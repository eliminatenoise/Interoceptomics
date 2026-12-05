#!/usr/bin/env python3
"""Allocate the eligible people of the heartbeat-ahead study (PROTOCOL.md section 7).

Usage (standard library only; isolated mode; run once, after seal C0 is on the public main branch):

    python3 -I allocate.py --commit C0 --out ALLOCATION.json
    python3 -I allocate.py --self-test

TAG is the lower-case hex SHA-256 of PROTOCOL.json in this folder, which must equal the
PROTOCOL.json of commit C0 byte for byte; C0 must be on the local copy of the public main
branch (refs/remotes/origin/main, fetched by the operator before the run). For each eligible
person of FETCH-PLAN.json the key is the SHA-256 of
"interoceptomics/heartbeat-ahead/v1|TAG|BBBD-1.2|experimentN|sub-XX". People are ranked by
ascending key within each experiment and split into groups and folds; the fetch list of each
download stage is written with its planned requests, bytes and request bounds. The script
refuses to overwrite its output. --self-test runs the same code on invented tags only; it never
reads the SHA-256 of PROTOCOL.json.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER_IN_REPOSITORY = "models/heartbeat-ahead"
LOCAL_COPY_OF_PUBLIC_BRANCH = "refs/remotes/origin/main"
PLAN_DIGEST = "8603afc4e747bac6f442e86ec24e58611efe9027cf6a8942b164780e819dc45b"
KEY_TEXT = "interoceptomics/heartbeat-ahead/v1|{tag}|BBBD-1.2|experiment{n}|{sub}"
# experiment: (eligible, test ranks, development ranks, reserve ranks); ranks are 1-based, inclusive
GROUPS = {
    4: (42, (1, 14), (15, 34), (35, 42)),
    5: (48, (1, 16), (17, 38), (39, 48)),
    2: (28, (1, 12), None, (13, 28)),
    3: (26, (1, 12), None, (13, 26)),
}
FOLDS = 5
PIN_REQUESTS = {"D1": 5, "D2": 9}       # record, tails and root ranges (section 21)
EXTRA_ONE_RUN = 20                      # repeats allowed in one run
EXTRA_TWO_RUNS = 40                     # repeats allowed in a run and its one resume


class Refused(Exception):
    pass


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    done = subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True, check=False)
    return done.returncode, done.stdout.strip()


def plan_digest(plan):
    lease = {e: {s: {"members": p["members"], "ranges": p["ranges"]} for s, p in people.items() if p["eligible"]}
             for e, people in plan["people"].items()}
    blob = json.dumps(lease, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    return sha256_bytes(blob)


def allocate(tag, plan):
    """Keys, ranks, groups, folds and stage lists for one TAG (pure; no file is read or written)."""
    if len(tag) != 64 or any(c not in "0123456789abcdef" for c in tag):
        raise Refused("TAG must be 64 lower-case hex digits")
    people, stages = {}, {"D1": {}, "D2": {}}
    for n, (count, test, dev, reserve) in GROUPS.items():
        experiment = f"experiment{n}"
        eligible = sorted(s for s, p in plan["people"][experiment].items() if p["eligible"])
        if len(eligible) != count:
            raise Refused(f"{experiment}: {len(eligible)} eligible people, the protocol says {count}")
        keyed = sorted((sha256_bytes(KEY_TEXT.format(tag=tag, n=n, sub=s).encode("utf-8")), s) for s in eligible)
        rows = []
        for rank, (key, sub) in enumerate(keyed, start=1):
            if test[0] <= rank <= test[1]:
                group = "test" if n in (4, 5) else "transfer_test"
            elif dev and dev[0] <= rank <= dev[1]:
                group = "development"
            elif reserve[0] <= rank <= reserve[1]:
                group = "reserve"
            else:
                raise Refused(f"{experiment}: rank {rank} has no group")
            row = {"subject": sub, "key": key, "rank": rank, "group": group}
            if group == "development":
                row["fold"] = (rank - dev[0]) % FOLDS + 1
            rows.append(row)
        people[experiment] = rows
        for row in rows:
            stage = {"development": "D1", "test": "D2", "transfer_test": "D2"}.get(row["group"])
            if stage:
                stages[stage].setdefault(experiment, []).append(row["subject"])
    stage_records = {}
    for stage, lists in stages.items():
        ranges = sum(len(plan["people"][e][s]["ranges"]) for e, subs in lists.items() for s in subs)
        data_bytes = sum(plan["people"][e][s]["bytes"] for e, subs in lists.items() for s in subs)
        pins = PIN_REQUESTS[stage]
        planned = ranges + pins
        stage_records[stage] = {
            "people": {e: sorted(subs) for e, subs in sorted(lists.items())},
            "member_ranges": ranges, "member_bytes": data_bytes, "pin_requests": pins,
            "planned_requests": planned,
            "bound_one_run": planned + EXTRA_ONE_RUN,
            "bound_with_one_resume": planned + pins + EXTRA_TWO_RUNS,
        }
        if stage == "D2":
            for part, experiments in (("test", ("experiment4", "experiment5")),
                                      ("transfer_test", ("experiment2", "experiment3"))):
                stage_records[stage][f"{part}_member_ranges"] = sum(
                    len(plan["people"][e][s]["ranges"]) for e in experiments for s in lists.get(e, []))
    return {"people": people, "stages": stage_records}


def check_allocation(result):
    """Invariants that hold for every TAG; raises AssertionError."""
    counts = {"development": 0, "test": 0, "transfer_test": 0, "reserve": 0}
    for experiment, rows in result["people"].items():
        n = int(experiment[len("experiment"):])
        assert [r["rank"] for r in rows] == list(range(1, GROUPS[n][0] + 1))
        assert [r["key"] for r in rows] == sorted(r["key"] for r in rows)
        for r in rows:
            counts[r["group"]] += 1
        dev = [r for r in rows if r["group"] == "development"]
        if dev:
            per_fold = [sum(1 for r in dev if r["fold"] == f) for f in range(1, FOLDS + 1)]
            assert max(per_fold) - min(per_fold) <= 1, per_fold
    assert counts == {"development": 42, "test": 30, "transfer_test": 24, "reserve": 48}, counts
    d1, d2 = result["stages"]["D1"]["people"], result["stages"]["D2"]["people"]
    assert set(d1) == {"experiment4", "experiment5"}
    assert set(d2) == {"experiment2", "experiment3", "experiment4", "experiment5"}
    for e, subs in d1.items():
        assert not set(subs) & set(d2.get(e, []))
    for e, rows in result["people"].items():
        reserve = {r["subject"] for r in rows if r["group"] == "reserve"}
        assert not reserve & set(d1.get(e, [])) and not reserve & set(d2.get(e, []))
    assert result["stages"]["D1"]["member_ranges"] == 798
    assert result["stages"]["D2"]["test_member_ranges"] == 570
    assert "experiment1" not in d1 and "experiment1" not in d2


def self_test(plan):
    """The allocation on invented tags: invariants, determinism and that the key text is used."""
    tags = [sha256_bytes(f"invented tag {i}".encode()) for i in range(20)]
    transfer = []
    for tag in tags:
        a = allocate(tag, plan)
        check_allocation(a)
        assert allocate(tag, plan) == a
        transfer.append(a["stages"]["D2"]["member_ranges"] - a["stages"]["D2"]["test_member_ranges"])
        first = a["people"]["experiment4"][0]
        assert first["key"] == sha256_bytes(
            f"interoceptomics/heartbeat-ahead/v1|{tag}|BBBD-1.2|experiment4|{first['subject']}".encode())
    assert len({json.dumps(allocate(t, plan)["people"]["experiment5"]) for t in tags[:5]}) == 5
    for bad in ("", "ABC", "g" * 64):
        try:
            allocate(bad, plan)
        except Refused:
            continue
        raise AssertionError("an invalid TAG was accepted")
    return {"tags": len(tags), "transfer_ranges_min": min(transfer), "transfer_ranges_max": max(transfer)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--commit")
    ap.add_argument("--out", default=str(HERE / "ALLOCATION.json"))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    plan_bytes = (HERE / "FETCH-PLAN.json").read_bytes()
    plan = json.loads(plan_bytes)
    try:
        if plan_digest(plan) != PLAN_DIGEST or plan.get("digest") != PLAN_DIGEST:
            raise Refused("FETCH-PLAN.json does not have the pinned digest")
        if a.self_test:
            print("self-test passed:", json.dumps(self_test(plan), sort_keys=True))
            return 0
        if not a.commit:
            raise Refused("--commit (the seal C0 commit) is required")
        out = Path(a.out)
        if out.exists():
            raise Refused(f"{out} exists; the allocation is written once")
        protocol_bytes = (HERE / "PROTOCOL.json").read_bytes()
        code, commit = git("rev-parse", "--verify", "--quiet", f"{a.commit}^{{commit}}")
        if code != 0:
            raise Refused(f"commit {a.commit} is not in the local repository")
        code, _ = git("merge-base", "--is-ancestor", commit, LOCAL_COPY_OF_PUBLIC_BRANCH)
        if code != 0:
            raise Refused("the seal C0 commit is not on the local copy of the public main branch")
        for name, data in (("PROTOCOL.json", protocol_bytes), ("FETCH-PLAN.json", plan_bytes),
                           ("allocate.py", (HERE / "allocate.py").read_bytes())):
            code, blob = git("rev-parse", "--verify", "--quiet", f"{commit}:{FOLDER_IN_REPOSITORY}/{name}")
            if code != 0:
                raise Refused(f"{name} is not in the seal C0 commit")
            local = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
            if blob != local:
                raise Refused(f"{name} in this folder differs from the seal C0 commit")
        tag = sha256_bytes(protocol_bytes)
        result = allocate(tag, plan)
        check_allocation(result)
        document = {
            "schema": "interoceptomics-allocation/1", "study": "heartbeat-ahead", "protocol_version": 1,
            "TAG": tag, "seal_C0_commit": commit,
            "fetch_plan_sha256": sha256_bytes(plan_bytes), "fetch_plan_digest": PLAN_DIGEST,
            "key_rule": "lower-case hex SHA-256 of the UTF-8 text " + KEY_TEXT.replace("{tag}", "TAG").replace(
                "{n}", "N").replace("{sub}", "sub-XX") + "; ranked by ascending key within each experiment",
            "groups": {f"experiment{n}": {"eligible": g[0], "test": g[1], "development": g[2], "reserve": g[3]}
                       for n, g in GROUPS.items()},
            "folds": "fold = ((rank among development people of the experiment) - 1) mod 5 + 1",
            "people": result["people"], "stages": result["stages"],
        }
        with open(out, "x", encoding="ascii") as handle:
            handle.write(json.dumps(document, indent=1, sort_keys=True) + "\n")
        print(f"written {out}: TAG {tag}")
        return 0
    except Refused as reason:
        print(f"refused: {reason}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
