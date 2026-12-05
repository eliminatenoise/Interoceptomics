"""The downloader on throwaway files: gates in a throwaway git repository (dry runs, with an invented
PROTOCOL.json so that no real key is ever computed), the lease's refusals, and a real run against an
invented archive served by a fake transport (no network): 206 answers, a 200, a redirect, repeats on
503, the request bound, a member that fails its checks, a licence difference, a description that is not
valid JSON, and one resume after the lead's recorded decision with every received file checked (also
after a run stopped by an uncaught error, or killed); the gates' rules for files changed since the seal
(named in DEVIATIONS.md) and for the allocation (recomputed from TAG with the seal C0 commit's
allocate.py); and the D2 lease refusing people listed in MEMBERS-D1.json."""

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import fetch  # noqa: E402


# ---------------------------------------------------------------------- an invented archive


def invented_archive(experiment, people, licence="CC BY 4.0", description=None):
    """A zip with root members and, per person, one complete recording's members (stored in experiment 4,
    deflated in experiment 2) and an EOG sidecar between them (to be joined over in experiment 2)."""
    buf = io.BytesIO()
    method = zipfile.ZIP_STORED if experiment == 4 else zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(buf, "w", compression=method) as z:
        z.writestr(".bidsignore", "derivatives\nphenotype\n")
        z.writestr("dataset_description.json",
                   description if description is not None else json.dumps({"Name": "invented", "License": licence}))
        z.writestr("participants.json", "{}")
        z.writestr("participants.tsv", "participant_id\tSex\tAge\n" + "".join(f"{p}\tF\t20\n" for p in people))
        z.writestr("README.md", "invented")
        for p in people:
            stem = f"{p}/ses-01/beh/{p}_ses-01_task-stim01_recording-ecg_physio"
            z.writestr(stem + ".json", json.dumps({"SamplingFrequency": 128, "Columns": ["rawECG"]}))
            z.writestr(stem + ".tsv.gz", os.urandom(3000))
            z.writestr(f"{p}/ses-01/beh/{p}_ses-01_task-stim01_recording-eog_physio.json", "{}")
            z.writestr(f"{p}/ses-01/eyetrack/{p}_ses-01_task-stim01_pupil_eyetrack.tsv.gz", os.urandom(2000))
    data = buf.getvalue()
    infos = sorted(zipfile.ZipFile(io.BytesIO(data)).infolist(), key=lambda i: i.header_offset)
    cd_offset = data.index(b"PK\x01\x02")
    rows = []
    for i, info in enumerate(infos):
        last = (infos[i + 1].header_offset if i + 1 < len(infos) else cd_offset) - 1
        rows.append([info.filename, info.header_offset, last, info.compress_size, info.file_size,
                     f"{info.CRC:08x}", info.compress_type])
    return data, rows


def plan_and_allocation(archives):
    plan = {"archives": {}, "people": {}}
    allocation = {"people": {}, "stages": {"D1": {"people": {}}, "D2": {"people": {}}}}
    for e, (data, rows, groups) in archives.items():
        root = [r for r in rows if "/" not in r[0]]
        d1 = [r for r in root if r[0] in (".bidsignore", "dataset_description.json")]
        plan["archives"][e] = {"size": len(data), "tail": {"range": [len(data) - 98, len(data) - 1],
                                                            "sha256": hashlib.sha256(data[-98:]).hexdigest()},
                               "root_D1": {"range": [d1[0][1], d1[-1][2]], "members": d1},
                               "root_D2": {"range": [root[0][1], root[-1][2]], "members": root}}
        plan["people"][e] = {}
        allocation["people"][e] = []
        for rank, (sub, group) in enumerate(groups.items(), start=1):
            members = [r for r in rows if r[0].startswith(sub + "/") and "eog" not in r[0]]
            if e == "experiment2":
                ranges = [[members[0][1], members[-1][2]]]               # joined over the EOG sidecar
            else:
                ranges, cur = [], None
                for m in members:
                    if cur and cur[1] + 1 == m[1]:
                        cur[1] = m[2]
                    else:
                        cur = [m[1], m[2]]
                        ranges.append(cur)
            plan["people"][e][sub] = {"eligible": True, "members": members, "ranges": ranges}
            allocation["people"][e].append({"subject": sub, "rank": rank, "group": group})
            stage = {"development": "D1", "test": "D2", "transfer_test": "D2"}.get(group)
            if stage:
                allocation["stages"][stage]["people"].setdefault(e, []).append(sub)
    for stage in ("D1", "D2"):
        pins, ranges = fetch.lease(stage, plan, allocation)
        allocation["stages"][stage]["planned_requests"] = len(pins) + len(ranges)
    return plan, allocation


class FakeResponse:
    def __init__(self, status, headers, body):
        self.status, self._headers, self._body, self.reads = status, headers, body, 0

    def getheaders(self):
        return list(self._headers.items())

    def read(self, n=None):
        self.reads += 1
        return self._body if n is None else self._body[:n]


class FakeTransport:
    def __init__(self, archives, record, script=None):
        self.archives, self.record, self.script = archives, record, script or {}
        self.calls, self.responses = [], []

    def get(self, path, byte_range=None):
        self.calls.append((path, tuple(byte_range) if byte_range else None))
        i = len(self.calls)
        action = self.script.get(i)
        if path == fetch.RECORD_PATH:
            r = FakeResponse(200, {}, json.dumps(self.record).encode())
        else:
            e = "experiment" + path.split("experiment")[1].split(".zip")[0]
            data = self.archives[e][0]
            a, b = byte_range
            body = data[a:b + 1]
            if action == "corrupt":
                body = body[:-5] + b"XXXXX"
            r = FakeResponse(206, {"Content-Range": f"bytes {a}-{b}/{len(data)}", "Content-Length": str(len(body))}, body)
        if action in (200, 302, 503):
            r = FakeResponse(action, {"Retry-After": "1"} if action == 503 else {}, b"not to be read")
        if action == "drop":
            raise fetch.Retry("connection: dropped")
        if action == "crash":
            raise RuntimeError("an invented error that the downloader does not catch")
        self.responses.append(r)
        return r

    def close(self):
        pass


def members_d1(plan, people):
    """A MEMBERS-D1.json document listing every member of `people` [(experiment, subject)]."""
    members = {f"{e}/{m[0]}": hashlib.sha256(m[0].encode()).hexdigest()
               for e, sub in people for m in plan["people"][e][sub]["members"]}
    return {"schema": "interoceptomics-members/1", "study": "heartbeat-ahead", "protocol_version": 1, "stage": "D1",
            "members": members, "dropped_recordings": [], "requests_data_host": 0, "transfer_part": "fetched"}


def invented_record():
    return {"id": 1, "doi": "x", "conceptdoi": "y", "files": [],
            "metadata": {"version": "1.2", "publication_date": "2026-11-06", "license": {"id": "cc-by-4.0"},
                         "access_right": "open", "relations": {"version": [{"is_last": True}]}}}


class FetchRunTests(unittest.TestCase):
    def setUp(self):
        self.stage_groups = mock.patch.dict(fetch.STAGE_GROUPS, {"D1": {"experiment4": "development"},
                                                                 "D2": {"experiment4": "test", "experiment2": "transfer_test"}})
        self.stage_groups.start()
        self.tmp = Path(tempfile.mkdtemp())
        a4 = invented_archive(4, ["sub-01", "sub-02", "sub-03", "sub-04"])
        a2 = invented_archive(2, ["sub-01", "sub-02"])
        self.archives = {"experiment4": a4, "experiment2": a2}
        groups = {"experiment4": {"sub-01": "development", "sub-02": "test", "sub-03": "reserve", "sub-04": "development"},
                  "experiment2": {"sub-01": "transfer_test", "sub-02": "reserve"}}
        self.plan, self.allocation = plan_and_allocation({e: (d, r, groups[e]) for e, (d, r) in self.archives.items()})
        self.folder = self.tmp / "folder"
        self.folder.mkdir()
        (self.folder / "FETCH-PLAN.json").write_text(json.dumps(self.plan))
        (self.folder / "ALLOCATION.json").write_text(json.dumps(self.allocation))
        self.write_members_d1([("experiment4", "sub-01"), ("experiment4", "sub-04")])
        record = invented_record()
        self.record = record
        self.pin = mock.patch.object(fetch, "RECORD_CANONICAL_SHA256",
                                     hashlib.sha256(fetch.canonical_record(record).encode()).hexdigest())
        self.pin.start()

    def tearDown(self):
        self.pin.stop()
        self.stage_groups.stop()
        shutil.rmtree(self.tmp)

    def write_members_d1(self, people):
        (self.folder / "MEMBERS-D1.json").write_text(json.dumps(members_d1(self.plan, people)))

    def run_stage(self, stage, script=None, dest="d", resume=False, transport=None):
        transport = transport or FakeTransport(self.archives, self.record, script)
        run = fetch.Run(stage, self.tmp / dest, self.tmp / "log.jsonl", transport=transport, here=self.folder,
                        sleep=lambda s: None, free_bytes=lambda p: 10 ** 12)
        return run, transport, run.execute(resume=resume)

    def test_complete_stage_and_members(self):
        run, transport, summary = self.run_stage("D1")
        self.assertEqual(summary["requests_data_host"], self.allocation["stages"]["D1"]["planned_requests"])
        members = json.loads((self.tmp / "d" / "MEMBERS-D1.json").read_text())["members"]
        data, rows = self.archives["experiment4"]
        z = zipfile.ZipFile(io.BytesIO(data))
        for key, digest in members.items():
            name = key.split("/", 1)[1]
            self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(), digest)
        self.assertFalse(any("sub-02" in k or "sub-03" in k for k in members))   # test and reserve people
        log = [json.loads(l) for l in (self.tmp / "log.jsonl").read_text().splitlines()]
        self.assertEqual(sum(1 for l in log if l["phase"] == "before"), summary["requests_data_host"])

    def test_deflated_and_joined_ranges(self):
        run, transport, summary = self.run_stage("D2")
        members = json.loads((self.tmp / "d" / "MEMBERS-D2.json").read_text())["members"]
        self.assertTrue(any(k.startswith("experiment2/sub-01/") for k in members))
        self.assertFalse(any("eog" in k for k in members))                   # joined over, never decoded
        self.assertFalse(any(k.startswith("experiment2/sub-02/") for k in members))

    def test_200_and_redirect_halt_without_reading(self):
        for status in (200, 302):
            with self.subTest(status=status):
                with self.assertRaises(fetch.Halt):
                    self.run_stage("D1", script={4: status}, dest=f"h{status}")
                self.assertEqual(self.last_transport_reads(status), 0)

    def last_transport_reads(self, status):
        transport = FakeTransport(self.archives, self.record, {4: status})
        run = fetch.Run("D1", self.tmp / f"x{status}", self.tmp / "log2.jsonl", transport=transport,
                        here=self.folder, sleep=lambda s: None, free_bytes=lambda p: 10 ** 12)
        with self.assertRaises(fetch.Halt):
            run.execute()
        return transport.responses[-1].reads

    def test_repeat_on_503_then_three_in_a_row_halt(self):
        run, transport, summary = self.run_stage("D1", script={5: 503})
        self.assertEqual(summary["requests_data_host"], self.allocation["stages"]["D1"]["planned_requests"] + 1)
        with self.assertRaises(fetch.Halt) as caught:
            self.run_stage("D1", script={5: 503, 6: 503, 7: 503}, dest="e")
        self.assertIn("in a row", str(caught.exception))

    def test_request_bound(self):
        run = fetch.Run("D1", self.tmp / "b", self.tmp / "log.jsonl", transport=FakeTransport(self.archives, self.record),
                        here=self.folder, sleep=lambda s: None, free_bytes=lambda p: 10 ** 12)
        run.state = {"requests_data_host": 7, "runs": [{"requests_data_host": 7}]}
        with self.assertRaises(fetch.Halt):
            run.request("x", fetch.RECORD_PATH, None, bound=7)

    def test_member_failing_twice_is_dropped(self):
        planned = self.allocation["stages"]["D1"]["planned_requests"]
        run, transport, summary = self.run_stage("D1", script={planned: "corrupt", planned + 1: "corrupt"})
        self.assertEqual(summary["dropped_recordings"], 1)

    def test_licence_difference(self):
        bad = invented_archive(2, ["sub-01", "sub-02"], licence="CC BY-SA 4.0")
        archives = dict(self.archives, experiment2=(bad[0], bad[1]))
        groups = {"experiment4": {"sub-01": "development", "sub-02": "test", "sub-03": "reserve", "sub-04": "development"},
                  "experiment2": {"sub-01": "transfer_test", "sub-02": "reserve"}}
        plan, allocation = plan_and_allocation({e: (d, r, groups[e]) for e, (d, r) in archives.items()})
        (self.folder / "FETCH-PLAN.json").write_text(json.dumps(plan))
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation))
        self.archives = archives
        run, transport, summary = self.run_stage("D2")
        self.assertTrue(summary["transfer_part"].startswith("not fetched"))
        members = json.loads((self.tmp / "d" / "MEMBERS-D2.json").read_text())["members"]
        self.assertTrue(any(k.startswith("experiment4/sub-02/") for k in members))
        self.assertFalse(any(k.startswith("experiment2/sub-") for k in members))
        bad4 = invented_archive(4, ["sub-01", "sub-02", "sub-03", "sub-04"], licence="none")
        archives = dict(self.archives, experiment4=(bad4[0], bad4[1]))
        plan, allocation = plan_and_allocation({e: (d, r, groups[e]) for e, (d, r) in archives.items()})
        (self.folder / "FETCH-PLAN.json").write_text(json.dumps(plan))
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation))
        self.archives = archives
        with self.assertRaises(fetch.Halt):
            self.run_stage("D1", dest="f")

    def decide_resume(self, dest="d", when=None, **change):
        decision = {"decision": "resume", "by": "the lead", "reason": "a redirect halted the stage",
                    "utc": when or fetch.datetime.now(fetch.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        decision.update(change)
        (self.tmp / dest / fetch.RESUME_DECISION).write_text(json.dumps(decision))

    def test_one_resume(self):
        with self.assertRaises(fetch.Halt):
            self.run_stage("D1", script={6: 302})
        first = json.loads((self.tmp / "d" / "FETCH-STATE.json").read_text())
        with self.assertRaises(fetch.Refused):                    # no decision of the lead recorded
            self.run_stage("D1", resume=True)
        self.decide_resume(when="2001-01-01T00:00:00Z")           # older than the halt
        with self.assertRaises(fetch.Refused):
            self.run_stage("D1", resume=True)
        self.decide_resume(decision="go on")
        with self.assertRaises(fetch.Refused):
            self.run_stage("D1", resume=True)
        self.decide_resume()
        run, transport, summary = self.run_stage("D1", resume=True)
        pins = 1 + 1 + 1
        self.assertEqual(len(transport.calls), pins + len(self.plan["people"]["experiment4"]["sub-01"]["ranges"]) +
                         len(self.plan["people"]["experiment4"]["sub-04"]["ranges"]) - len(first["done_ranges"]))
        state = json.loads((self.tmp / "d" / "FETCH-STATE.json").read_text())
        self.assertEqual(state["runs"][1]["lead_decision"]["decision"], "resume")
        self.assertEqual(state["runs"][1]["received_files_checked"], len(first["received"]))
        with self.assertRaises(fetch.Refused):
            self.run_stage("D1", resume=True)

    def test_end_recorded_when_a_run_stops_on_an_uncaught_error(self):
        """Admission round 3, p4: a run stopped by an error the downloader does not catch records its end, and
        the lead's decision must be later than that end, not merely later than the run's start."""
        with self.assertRaises(RuntimeError):
            self.run_stage("D1", script={6: "crash"})
        path = self.tmp / "d" / "FETCH-STATE.json"
        state = json.loads(path.read_text())
        first = state["runs"][0]
        self.assertIn("ended", first)
        self.assertIn("RuntimeError", first["stopped"])
        first["started"] = "2001-01-01T00:00:00.000000Z"            # a start long before the decision below
        path.write_text(json.dumps(state))
        self.decide_resume(when="2001-06-01T00:00:00Z")           # after the start, before the recorded end
        with self.assertRaises(fetch.Refused) as caught:
            self.run_stage("D1", resume=True)
        self.assertIn("older than the halt", str(caught.exception))
        self.decide_resume()
        run, transport, summary = self.run_stage("D1", resume=True)
        self.assertEqual(len(json.loads((self.tmp / "d" / "MEMBERS-D1.json").read_text())["members"]),
                         sum(len(self.plan["people"]["experiment4"][s]["members"]) for s in ("sub-01", "sub-04")) + 2)

    def test_killed_run_is_judged_by_its_last_saved_state(self):
        """Admission round 3, p4: if the process was killed before it could record an end, the decision must
        be later than the last time the run saved its state."""
        with self.assertRaises(fetch.Halt):
            self.run_stage("D1", script={6: 302})
        path = self.tmp / "d" / "FETCH-STATE.json"
        state = json.loads(path.read_text())
        del state["runs"][0]["ended"]                              # as if killed outright
        state["runs"][0]["started"] = "2001-01-01T00:00:00.000000Z"
        self.assertIn("saved", state)
        path.write_text(json.dumps(state))
        self.decide_resume(when="2001-06-01T00:00:00Z")
        with self.assertRaises(fetch.Refused):
            self.run_stage("D1", resume=True)

    def test_d2_refuses_people_received_in_d1(self):
        """Admission round 3, p3: the D2 lease refuses any person with a member in MEMBERS-D1.json, before any
        request; the same subject label in another experiment is another person; a file that is not the
        members file of D1 is refused."""
        self.write_members_d1([("experiment4", "sub-01"), ("experiment4", "sub-02")])   # sub-02 is a test person
        transport = FakeTransport(self.archives, self.record)
        with self.assertRaises(fetch.Refused) as caught:
            self.run_stage("D2", transport=transport)
        self.assertIn("experiment4 sub-02 has members in MEMBERS-D1.json", str(caught.exception))
        self.assertEqual(transport.calls, [])
        (self.folder / "MEMBERS-D1.json").write_text("{}")
        with self.assertRaises(fetch.Refused):
            self.run_stage("D2", dest="e")
        self.write_members_d1([("experiment4", "sub-01"), ("experiment4", "sub-04")])   # experiment2 sub-01 differs
        run, transport, summary = self.run_stage("D2", dest="f")
        members = json.loads((self.tmp / "f" / "MEMBERS-D2.json").read_text())["members"]
        self.assertTrue(any(k.startswith("experiment2/sub-01/") for k in members))

    def test_resume_checks_every_received_file(self):
        with self.assertRaises(fetch.Halt):
            self.run_stage("D1", script={6: 302})
        state = json.loads((self.tmp / "d" / "FETCH-STATE.json").read_text())
        key = sorted(state["received"])[0]
        (self.tmp / "d" / key).write_bytes(b"changed after the halt")
        self.decide_resume()
        with self.assertRaises(fetch.Refused) as caught:
            self.run_stage("D1", resume=True)
        self.assertIn("SHA-256", str(caught.exception))

    def test_description_not_valid_json(self):
        groups = {"experiment4": {"sub-01": "development", "sub-02": "test", "sub-03": "reserve", "sub-04": "development"},
                  "experiment2": {"sub-01": "transfer_test", "sub-02": "reserve"}}
        bad = invented_archive(2, ["sub-01", "sub-02"], description="{not json")
        archives = dict(self.archives, experiment2=(bad[0], bad[1]))
        plan, allocation = plan_and_allocation({e: (d, r, groups[e]) for e, (d, r) in archives.items()})
        (self.folder / "FETCH-PLAN.json").write_text(json.dumps(plan))
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation))
        self.archives = archives
        run, transport, summary = self.run_stage("D2")
        self.assertTrue(summary["transfer_part"].startswith("not fetched"))
        bad4 = invented_archive(4, ["sub-01", "sub-02", "sub-03", "sub-04"], description=b"\xff\xfe")
        archives = dict(self.archives, experiment4=(bad4[0], bad4[1]))
        plan, allocation = plan_and_allocation({e: (d, r, groups[e]) for e, (d, r) in archives.items()})
        (self.folder / "FETCH-PLAN.json").write_text(json.dumps(plan))
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation))
        self.archives = archives
        with self.assertRaises(fetch.Halt):
            self.run_stage("D1", dest="g")

    def test_new_directory_required(self):
        (self.tmp / "exists").mkdir()
        with self.assertRaises(fetch.Refused):
            self.run_stage("D1", dest="exists")


class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((HERE / "FETCH-PLAN.json").read_bytes())
        people = {}
        for e in ("experiment2", "experiment3", "experiment4", "experiment5"):
            eligible = sorted(s for s, p in self.plan["people"][e].items() if p["eligible"])
            rows = []
            for i, s in enumerate(eligible):          # an invented grouping, not the allocation
                group = ("development" if i % 3 == 0 else "test" if i % 3 == 1 else "reserve") \
                    if e in ("experiment4", "experiment5") else ("transfer_test" if i % 2 else "reserve")
                rows.append({"subject": s, "group": group, "rank": i + 1})
            people[e] = rows
        stages = {"D1": {"people": {}}, "D2": {"people": {}}}
        for e, rows in people.items():
            for r in rows:
                st = {"development": "D1", "test": "D2", "transfer_test": "D2"}.get(r["group"])
                if st:
                    stages[st]["people"].setdefault(e, []).append(r["subject"])
        self.allocation = {"people": people, "stages": stages}

    def test_lease_counts(self):
        pins, ranges = fetch.lease("D1", self.plan, self.allocation)
        self.assertEqual(len(pins), 5)
        self.assertEqual(pins[3]["range"], [0, 919])
        pins, ranges = fetch.lease("D2", self.plan, self.allocation)
        self.assertEqual(len(pins), 9)

    def refused(self, stage, change):
        alloc = json.loads(json.dumps(self.allocation))
        change(alloc)
        with self.assertRaises(fetch.Refused):
            fetch.lease(stage, self.plan, alloc)

    def test_refuses_reserve_person(self):
        reserve = next(r["subject"] for r in self.allocation["people"]["experiment4"] if r["group"] == "reserve")
        self.refused("D1", lambda a: a["stages"]["D1"]["people"]["experiment4"].append(reserve))

    def test_refuses_person_of_another_group(self):
        test = next(r["subject"] for r in self.allocation["people"]["experiment5"] if r["group"] == "test")
        self.refused("D1", lambda a: a["stages"]["D1"]["people"]["experiment5"].append(test))

    def test_refuses_experiment_1_and_transfer_in_d1(self):
        self.refused("D1", lambda a: a["stages"]["D1"]["people"].update(experiment1=["sub-01"]))
        self.refused("D1", lambda a: a["stages"]["D1"]["people"].update(experiment2=["sub-01"]))

    def test_split_members_checks_crc(self):
        data, rows = invented_archive(2, ["sub-01"])
        member = [r for r in rows if r[0].endswith("pupil_eyetrack.tsv.gz")]
        body = data[member[0][1]:member[0][2] + 1]
        self.assertIsNone(fetch.split_members(body, member[0][1], member)[member[0][0]][1])
        broken = body[:-3] + b"abc"
        self.assertIsNotNone(fetch.split_members(broken, member[0][1], member)[member[0][0]][1])


def git(where, *args):
    env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t",
               GIT_AUTHOR_EMAIL="t@invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@invalid")
    done = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True, env=env, check=False)
    if done.returncode:
        raise RuntimeError(done.stderr)
    return done.stdout.strip()


class GateTests(unittest.TestCase):
    """Dry runs in a throwaway repository; PROTOCOL.json there is invented, so TAG is invented."""

    def setUp(self):
        self.top = Path(tempfile.mkdtemp())
        git(self.top, "init", "-q")
        self.folder = self.top / "models" / "heartbeat-ahead"
        self.folder.mkdir(parents=True)
        for name in ("FETCH-PLAN.json", "allocate.py", "fetch.py"):
            shutil.copyfile(HERE / name, self.folder / name)
        (self.folder / "PROTOCOL.md").write_text("invented protocol for a gate test\n")
        (self.folder / "PROTOCOL-SIMPLE.md").write_text("invented simple edition\n")
        (self.folder / "PROTOCOL.json").write_text(json.dumps({"invented": os.urandom(8).hex()}))
        (self.folder / "DEVIATIONS.md").write_text("No deviation has been recorded.\n")
        self.publish()

    def tearDown(self):
        shutil.rmtree(self.top)

    def publish(self):
        git(self.top, "add", "-A")
        git(self.top, "commit", "-q", "--allow-empty", "-m", "c")
        git(self.top, "update-ref", "refs/remotes/origin/main", "HEAD")
        return git(self.top, "rev-parse", "HEAD")

    def dry(self, stage):
        done = subprocess.run([sys.executable, "-I", "-B", str(self.folder / "fetch.py"), "--stage", stage, "--dry-run"],
                              capture_output=True, text=True, check=False,
                              env=dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1"))
        return done.returncode, done.stdout + done.stderr

    def write_members_d1(self, group):
        """MEMBERS-D1.json listing the experiment 4 people of `group` in ALLOCATION.json (the first of them
        only, for the test group)."""
        allocation = json.loads((self.folder / "ALLOCATION.json").read_text())
        plan = json.loads((self.folder / "FETCH-PLAN.json").read_text())
        people = [("experiment4", r["subject"]) for r in allocation["people"]["experiment4"] if r["group"] == group]
        (self.folder / "MEMBERS-D1.json").write_text(json.dumps(members_d1(plan, people[:1] if group == "test" else people)))

    def allocate(self):
        c0 = git(self.top, "rev-parse", "HEAD")
        done = subprocess.run([sys.executable, "-I", "-B", str(self.folder / "allocate.py"), "--commit", c0],
                              capture_output=True, text=True, check=False,
                              env=dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1"))
        self.assertEqual(done.returncode, 0, done.stderr)
        return c0

    def test_d1_gates(self):
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("ALLOCATION.json is missing", out)
        c0 = self.allocate()
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)                         # ALLOCATION.json not yet public
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(out)["member_ranges"], 798)
        (self.folder / "PROTOCOL.md").write_text("changed after the seal\n")
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("PROTOCOL.md is not on the public main branch", out)

    def test_d2_gates(self):
        self.allocate()
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, fetch.REFUSED)
        sha = lambda n: hashlib.sha256((self.folder / n).read_bytes()).hexdigest()
        freeze = {"schema": "interoceptomics-freeze/1", "study": "heartbeat-ahead", "protocol_version": 1,
                  "allocation_sha256": sha("ALLOCATION.json"),
                  "protocol_sha256": {n: sha(n) for n in fetch.PROTOCOL_FILES}}
        (self.folder / "FREEZE.json").write_text(json.dumps(freeze))
        self.write_members_d1("development")
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, 0, out)
        self.write_members_d1("test")                              # a test person listed as received at D1
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("has members in MEMBERS-D1.json", out)
        self.write_members_d1("development")
        freeze["protocol_version"] = 2
        (self.folder / "FREEZE.json").write_text(json.dumps(freeze))
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, fetch.REFUSED)

    def test_protocol_changed_after_the_seal(self):
        """A wording repair keeps TAG: it passes the gates only if DEVIATIONS.md names its SHA-256, and at D2
        only if FREEZE.json names the repaired files."""
        self.allocate()
        self.publish()
        (self.folder / "PROTOCOL.json").write_text(json.dumps({"invented": "another wording"}))
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("PROTOCOL.json differs from the seal C0 commit", out)
        digest = hashlib.sha256((self.folder / "PROTOCOL.json").read_bytes()).hexdigest()
        (self.folder / "DEVIATIONS.md").write_text(f"1. Wording repair of PROTOCOL.json; new SHA-256 {digest}.\n")
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, 0, out)
        sha = lambda n: hashlib.sha256((self.folder / n).read_bytes()).hexdigest()
        freeze = {"schema": "interoceptomics-freeze/1", "study": "heartbeat-ahead", "protocol_version": 1,
                  "allocation_sha256": sha("ALLOCATION.json"), "protocol_sha256": {n: sha(n) for n in fetch.PROTOCOL_FILES}}
        (self.folder / "FREEZE.json").write_text(json.dumps(freeze))
        self.write_members_d1("development")
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, 0, out)
        (self.folder / "PROTOCOL.md").write_text("changed after the freeze\n")
        self.publish()
        code, out = self.dry("D2")
        self.assertEqual(code, fetch.REFUSED)

    def test_downloader_changed_after_the_seal(self):
        self.allocate()
        self.publish()
        text = (self.folder / "fetch.py").read_text() + "\n# changed after the seal\n"
        (self.folder / "fetch.py").write_text(text)
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("fetch.py differs from the seal C0 commit", out)

    def test_allocation_comes_from_the_sealed_allocate_py(self):
        """Admission round 3, p3: an allocate.py changed after the seal (experiment 4's test and development
        ranks swapped), named in DEVIATIONS.md, with ALLOCATION.json rewritten from the same TAG by it, is
        refused: the gate recomputes the allocation with the allocate.py of the seal C0 commit. A change to
        allocate.py that keeps the allocation passes with its deviation."""
        self.allocate()
        self.publish()
        source = (self.folder / "allocate.py").read_text()
        changed = source.replace("4: (42, (1, 14), (15, 34), (35, 42)),", "4: (42, (21, 34), (1, 20), (35, 42)),")
        self.assertNotEqual(changed, source)
        (self.folder / "allocate.py").write_text(changed)
        digest = hashlib.sha256(changed.encode()).hexdigest()
        (self.folder / "DEVIATIONS.md").write_text(f"1. allocate.py changed after the seal; new SHA-256 {digest}.\n")
        namespace = {"__file__": str(self.folder / "allocate.py"), "__name__": "changed_allocate"}
        exec(compile(changed, "changed allocate.py", "exec"), namespace)
        allocation = json.loads((self.folder / "ALLOCATION.json").read_text())
        plan = json.loads((self.folder / "FETCH-PLAN.json").read_text())
        result = namespace["allocate"](allocation["TAG"], plan)
        allocation["people"], allocation["stages"] = result["people"], result["stages"]
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation, indent=1, sort_keys=True) + "\n")
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("recomputed with the allocate.py of the seal C0 commit", out)
        shutil.rmtree(self.top)
        self.setUp()
        self.allocate()
        self.publish()
        kept = (self.folder / "allocate.py").read_text() + "\n# a comment added after the seal\n"
        (self.folder / "allocate.py").write_text(kept)
        digest = hashlib.sha256(kept.encode()).hexdigest()
        (self.folder / "DEVIATIONS.md").write_text(f"1. allocate.py: a comment; new SHA-256 {digest}.\n")
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, 0, out)

    def test_allocation_must_follow_from_tag(self):
        self.allocate()
        allocation = json.loads((self.folder / "ALLOCATION.json").read_text())
        rows = allocation["people"]["experiment4"]
        rows[0]["group"], rows[-1]["group"] = rows[-1]["group"], rows[0]["group"]
        (self.folder / "ALLOCATION.json").write_text(json.dumps(allocation, indent=1, sort_keys=True) + "\n")
        self.publish()
        code, out = self.dry("D1")
        self.assertEqual(code, fetch.REFUSED)
        self.assertIn("does not follow from TAG", out)


if __name__ == "__main__":
    unittest.main()
