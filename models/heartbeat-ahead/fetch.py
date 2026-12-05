#!/usr/bin/env python3
"""Download the members of one stage of the heartbeat-ahead study (PROTOCOL.md section 21).

Usage (standard library only; isolated mode; run from this folder of a clone of the public
repository, after fetching its main branch):

    python3 -I fetch.py --stage D1 --dry-run
    python3 -I fetch.py --stage D1 --dest NEW_DIR --log FILE
    python3 -I fetch.py --stage D1 --dest SAME_DIR --log SAME_FILE --resume   (once, after the lead's
                                                                            RESUME-DECISION.json)

Stages:
    D1  the development people of experiments 4 and 5 (from ALLOCATION.json)
    D2  the test people of experiments 4 and 5 and the transfer-test people of experiments 2 and 3

The list of byte ranges comes from ALLOCATION.json and FETCH-PLAN.json alone. A member of a
reserve person, of a person outside the stage's groups, or of experiment 1 cannot be requested.

Gates (evaluated before any request to the data host):
    D1  PROTOCOL.md, PROTOCOL-SIMPLE.md, PROTOCOL.json, DEVIATIONS.md, FETCH-PLAN.json,
        ALLOCATION.json, allocate.py and fetch.py are on the public main branch byte for byte as in
        this folder; ALLOCATION.json names the seal C0 commit, which is on that branch, and the
        PROTOCOL.json in that commit has the SHA-256 that ALLOCATION.json uses as TAG; each of the
        three protocol files, allocate.py and fetch.py is byte for byte as in the seal C0 commit, or
        DEVIATIONS.md names its SHA-256 (a numbered deviation); FETCH-PLAN.json has the pinned
        digest and the SHA-256 that ALLOCATION.json names; every key, rank, group, fold and stage
        list of ALLOCATION.json follows from TAG and FETCH-PLAN.json, recomputed with the allocate.py
        of the seal C0 commit (read with git show), so that no later change to allocate.py can
        change the allocation.
    D2  in addition FREEZE.json and MEMBERS-D1.json are on the public main branch byte for byte,
        and FREEZE.json names this study, protocol version 1, this allocation and the three
        protocol files as in this folder; the lease refuses any person with a member listed in
        MEMBERS-D1.json (a development person received at D1).
A real run asks the public repository once for the tip of its main branch (git ls-remote,
logged) and refuses unless it equals the local copy refs/remotes/origin/main, which the
operator fetched (and logged) before the run; every file is then compared, blob by blob, with
the tree of that commit. A dry run asks nothing and evaluates the gates against the local copy.

A real run then reads the pins (the record, the last 98 bytes of each archive the stage uses,
the root-metadata ranges) and stops on any difference before any member is requested. Each
range must answer 206 with the requested Content-Range; the status and headers are checked
before any body byte is read, and a 200 or a redirect closes the connection at once and halts.
Each member is checked (local header, name, method, sizes, CRC-32) and written into the stage's
new directory. One request at a time, at least 3 s apart; repeats on 429, 5xx, a dropped
connection or a short body at most 3 times per range and 20 times per run; three failures in a
row halt. Whatever stops a run (a halt, an uncaught error or an interrupt), its end time is recorded.
A halted stage may be resumed once (--resume): the lead first writes RESUME-DECISION.json into the
stage's directory (decision, by, utc, reason), with a time after the halted run's recorded end (or,
if the process was killed before it could record one, after the last time its state was saved); the
downloader then checks the SHA-256 of every file already received, reads the pins again and asks
only for ranges not yet received and checked. The gates guard against mistakes; they do not stop
a person who edits this script, and the reviews are the check on that.
"""

import argparse
import hashlib
import http.client
import json
import os
import shutil
import ssl
import struct
import subprocess
import sys
import time
import types
import zlib
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER_IN_REPOSITORY = "models/heartbeat-ahead"
PUBLIC_REPOSITORY = "https://github.com/eliminatenoise/Interoceptomics.git"
PUBLIC_BRANCH = "refs/heads/main"
LOCAL_COPY_OF_PUBLIC_BRANCH = "refs/remotes/origin/main"
DATA_HOST = "zenodo.org"
RECORD_PATH = "/api/records/24024314"
ARCHIVE_PATH = "/api/records/24024314/files/experiment{n}.zip/content"
RECORD_CANONICAL_SHA256 = "7f1956e3bc11d21c08ca6705e14f62f8b24418e18cc0519e42b4ebadb3e4d891"
LICENCE_ID = "cc-by-4.0"
LICENCE_TEXT = "CC BY 4.0"
PLAN_DIGEST = "8603afc4e747bac6f442e86ec24e58611efe9027cf6a8942b164780e819dc45b"
STUDY = "heartbeat-ahead"
PROTOCOL_VERSION = 1
FREEZE_SCHEMA = "interoceptomics-freeze/1"
PROTOCOL_FILES = ("PROTOCOL.md", "PROTOCOL-SIMPLE.md", "PROTOCOL.json")
SEALED = {"D1": PROTOCOL_FILES + ("DEVIATIONS.md", "FETCH-PLAN.json", "ALLOCATION.json", "allocate.py", "fetch.py"),
          "D2": PROTOCOL_FILES + ("DEVIATIONS.md", "FETCH-PLAN.json", "ALLOCATION.json", "allocate.py", "fetch.py",
                                  "FREEZE.json", "MEMBERS-D1.json")}
AS_SEALED_AT_C0 = PROTOCOL_FILES + ("allocate.py", "fetch.py")     # unchanged since C0, or named in DEVIATIONS.md
RESUME_DECISION = "RESUME-DECISION.json"
STAGE_GROUPS = {"D1": {"experiment4": "development", "experiment5": "development"},
                "D2": {"experiment4": "test", "experiment5": "test",
                       "experiment2": "transfer_test", "experiment3": "transfer_test"}}
USER_AGENT = ("interoceptomics-heartbeat-ahead/1 (research download by byte range; one request at a time, "
              "at least 3 s apart; https://github.com/eliminatenoise/Interoceptomics)")
PACE_SECONDS = 3.0
DEFAULT_WAIT_SECONDS = 60.0
REPEATS_PER_RANGE = 3
REPEATS_PER_RUN = 20
FAILURES_IN_A_ROW = 3
MIN_FREE_BYTES = 5_000_000_000
TIMEOUT_SECONDS = 120
REFUSED, HALTED = 3, 4


class Refused(Exception):
    """A gate or a check before any request to the data host failed."""


class Halt(Exception):
    """Stop the run; nothing is retried or cleaned up automatically."""


class Retry(Exception):
    """A failure after which the range may be asked again (429, 5xx, dropped, short body)."""

    def __init__(self, reason, wait=None):
        super().__init__(reason)
        self.wait = wait


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def deviations_name(here, digest):
    """True if DEVIATIONS.md in this folder names the lower-case hex SHA-256 `digest` (a numbered deviation)."""
    path = Path(here) / "DEVIATIONS.md"
    return path.is_file() and digest in path.read_text(encoding="utf-8", errors="replace")


def changed_since_seal(here, git, seal, names):
    """{name: SHA-256 in this folder} of each file that is not byte for byte as in the seal C0 commit."""
    out = {}
    for name in names:
        path = Path(here) / name
        data = path.read_bytes() if path.is_file() else b""
        if not path.is_file() or git.blob(seal, name) != git_blob_id(data):
            out[name] = sha256(data) if path.is_file() else None
    return out


def recomputed_allocation(source, tag, plan, here=HERE):
    """people and stages from TAG and the plan, with the allocate.py whose bytes are `source` (the seal C0
    commit's, read with git show; standard library only)."""
    module = types.ModuleType("allocate_of_the_seal_C0_commit")
    module.__file__ = str(Path(here) / "allocate.py")
    exec(compile(source, "allocate.py of the seal C0 commit", "exec"), module.__dict__)
    result = module.allocate(tag, plan)
    return result["people"], result["stages"]


def subject_of(name):
    """The person (sub-XX) of a member name, or None for root members."""
    for part in name.split("/"):
        if part.startswith("sub-"):
            return part
    return None


def people_received_in_d1(members_d1):
    """{(experiment, subject)} of every person with a member in MEMBERS-D1.json; Refused unless the file is
    the members file of stage D1 of this study."""
    if not isinstance(members_d1, dict) or members_d1.get("study") != STUDY or members_d1.get("stage") != "D1" \
            or not isinstance(members_d1.get("members"), dict):
        raise Refused("MEMBERS-D1.json is not the members file of stage D1 of this study")
    out = set()
    for key in members_d1["members"]:
        experiment, _, name = key.partition("/")
        sub = subject_of(name)
        if sub:
            out.add((experiment, sub))
    return out


def plan_digest(plan):
    lease = {e: {s: {"members": p["members"], "ranges": p["ranges"]} for s, p in people.items() if p["eligible"]}
             for e, people in plan["people"].items()}
    return sha256(json.dumps(lease, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii"))


def canonical_record(record):
    md = record["metadata"]
    lic = md.get("license")
    lic = lic.get("id") if isinstance(lic, dict) else lic
    doc = {"id": record["id"], "doi": record["doi"], "conceptdoi": record["conceptdoi"], "version": md["version"],
           "publication_date": md["publication_date"], "license": lic, "access_right": md["access_right"],
           "files": sorted(({"key": f["key"], "size": f["size"], "checksum": f["checksum"]} for f in record["files"]),
                           key=lambda f: f["key"])}
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


# ---------------------------------------------------------------------- git (the gates)


class Git:
    """The repository around this folder. Tests replace it with a throwaway repository."""

    def __init__(self, where=HERE):
        self.where = where

    def run(self, *args):
        done = subprocess.run(["git", "-C", str(self.where), *args], capture_output=True, text=True, check=False)
        return done.returncode, done.stdout.strip()

    def ls_remote_tip(self):
        code, out = self.run("ls-remote", PUBLIC_REPOSITORY, PUBLIC_BRANCH)
        if code != 0 or not out:
            raise Refused("the public repository did not answer git ls-remote")
        return out.split()[0]

    def rev(self, ref):
        code, out = self.run("rev-parse", "--verify", "--quiet", ref)
        return out if code == 0 else None

    def is_ancestor(self, older, newer):
        return self.run("merge-base", "--is-ancestor", older, newer)[0] == 0

    def blob(self, commit, name):
        return self.rev(f"{commit}:{FOLDER_IN_REPOSITORY}/{name}")

    def show(self, commit, name):
        done = subprocess.run(["git", "-C", str(self.where), "show", f"{commit}:{FOLDER_IN_REPOSITORY}/{name}"],
                              capture_output=True, check=False)
        return done.stdout if done.returncode == 0 else None


def gate_problems(stage, here, git, tip):
    """Reasons to refuse stage at public tip `tip` (empty if none). Reads only local files and git."""
    reasons = []
    for name in SEALED[stage]:
        path = here / name
        if not path.is_file():
            reasons.append(f"{name} is missing in this folder")
            continue
        if git.blob(tip, name) != git_blob_id(path.read_bytes()):
            reasons.append(f"{name} is not on the public main branch byte for byte as in this folder")
    if reasons:
        return reasons
    plan_bytes = (here / "FETCH-PLAN.json").read_bytes()
    plan = json.loads(plan_bytes)
    allocation = json.loads((here / "ALLOCATION.json").read_bytes())
    if plan_digest(plan) != PLAN_DIGEST or plan.get("digest") != PLAN_DIGEST:
        reasons.append("FETCH-PLAN.json does not have the pinned digest")
    if allocation.get("fetch_plan_sha256") != sha256(plan_bytes):
        reasons.append("ALLOCATION.json does not name this FETCH-PLAN.json")
    seal = allocation.get("seal_C0_commit") or ""
    if not git.rev(f"{seal}^{{commit}}") or not git.is_ancestor(seal, tip):
        reasons.append("the seal C0 commit named in ALLOCATION.json is not on the public main branch")
    else:
        sealed_protocol = git.show(seal, "PROTOCOL.json")
        if sealed_protocol is None or sha256(sealed_protocol) != allocation.get("TAG"):
            reasons.append("the PROTOCOL.json of the seal C0 commit does not have the SHA-256 used as TAG")
        for name, digest in changed_since_seal(here, git, seal, AS_SEALED_AT_C0).items():
            if digest is None or not deviations_name(here, digest):
                reasons.append(f"{name} differs from the seal C0 commit and DEVIATIONS.md does not name its SHA-256")
        sealed_allocate = git.show(seal, "allocate.py")
        if sealed_allocate is None:
            reasons.append("allocate.py is not in the seal C0 commit")
        else:
            try:
                people, stages = recomputed_allocation(sealed_allocate, allocation.get("TAG") or "", plan, here)
                if people != allocation.get("people") or stages != allocation.get("stages"):
                    reasons.append("ALLOCATION.json does not follow from TAG and FETCH-PLAN.json "
                                   "(recomputed with the allocate.py of the seal C0 commit)")
            except Exception as error:             # allocate.Refused or a damaged allocation
                reasons.append(f"ALLOCATION.json cannot be recomputed from TAG: {error}")
    if stage == "D2":
        try:
            freeze = json.loads((here / "FREEZE.json").read_bytes())
        except ValueError:
            freeze = None
        if not isinstance(freeze, dict) or freeze.get("schema") != FREEZE_SCHEMA or freeze.get("study") != STUDY \
                or freeze.get("protocol_version") != PROTOCOL_VERSION:
            reasons.append("FREEZE.json does not name this study and protocol version 1")
        elif freeze.get("allocation_sha256") != sha256((here / "ALLOCATION.json").read_bytes()):
            reasons.append("FREEZE.json does not name this allocation")
        elif any(freeze.get("protocol_sha256", {}).get(n) != sha256((here / n).read_bytes()) for n in PROTOCOL_FILES):
            reasons.append("FREEZE.json does not name the three protocol files as in this folder")
    return reasons


# ---------------------------------------------------------------------- the lease


def lease(stage, plan, allocation, received_in_d1=frozenset()):
    """Pins and member ranges of a stage, from FETCH-PLAN.json and ALLOCATION.json alone; at D2, a person in
    `received_in_d1` (people_received_in_d1 of MEMBERS-D1.json) is refused."""
    groups = STAGE_GROUPS[stage]
    listed = allocation["stages"][stage]["people"]
    if set(listed) - set(groups):
        raise Refused(f"ALLOCATION.json lists experiments outside stage {stage}")
    group_of = {(e, row["subject"]): row["group"] for e, rows in allocation["people"].items() for row in rows}
    pins = [{"kind": "record"}]
    for e in sorted(groups):
        archive = plan["archives"][e]
        pins.append({"kind": "tail", "experiment": e, "range": archive["tail"]["range"],
                     "sha256": archive["tail"]["sha256"]})
    for e in sorted(groups):
        root = plan["archives"][e]["root_D1" if stage == "D1" else "root_D2"]
        pins.append({"kind": "root", "experiment": e, "range": root["range"], "members": root["members"]})
    ranges = []
    for e in sorted(groups, key=lambda x: (x in ("experiment2", "experiment3"), x)):
        for sub in listed.get(e, []):
            if group_of.get((e, sub)) != groups[e]:
                raise Refused(f"{e} {sub} is not in the group {groups[e]} of stage {stage}")
            if stage == "D2" and (e, sub) in received_in_d1:
                raise Refused(f"{e} {sub} has members in MEMBERS-D1.json (received at D1)")
            person = plan["people"][e][sub]
            if not person["eligible"]:
                raise Refused(f"{e} {sub} is not eligible")
            for first, last in person["ranges"]:
                members = [m for m in person["members"] if first <= m[1] and m[2] <= last]
                ranges.append({"experiment": e, "subject": sub, "range": [first, last], "members": members,
                               "part": "transfer" if groups[e] == "transfer_test" else "main"})
    return pins, ranges


def stage_lease(stage, here, plan, allocation):
    """The lease of a stage; at D2 with the people of this folder's MEMBERS-D1.json refused."""
    received = frozenset()
    if stage == "D2":
        try:
            members_d1 = json.loads((Path(here) / "MEMBERS-D1.json").read_bytes())
        except (OSError, ValueError):
            members_d1 = None
        received = frozenset(people_received_in_d1(members_d1))
    return lease(stage, plan, allocation, received)


def recording_of(name):
    """(subject, session, stim) of a member name, or None for root members."""
    base = name.rsplit("/", 1)[-1]
    if not base.startswith("sub-"):
        return None
    parts = base.split("_")
    return parts[0], parts[1], parts[2]


def split_members(body, first, members):
    """Check and extract each planned member of a range body. Returns {name: (content, reason)}."""
    out = {}
    for name, offset, last, csize, size, crc, method in members:
        rel = offset - first
        try:
            head = body[rel:rel + 30]
            if len(head) != 30 or head[:4] != b"PK\x03\x04":
                raise ValueError("no local header signature")
            (_v, flag, lmethod, _t, _d, lcrc, lcsize, lusize, nlen, xlen) = struct.unpack("<HHHHHIIIHH", head[4:30])
            lname = body[rel + 30:rel + 30 + nlen].decode("utf-8")
            extra = body[rel + 30 + nlen:rel + 30 + nlen + xlen]
            q = 0
            while q + 4 <= len(extra):
                hid, hlen = struct.unpack("<HH", extra[q:q + 4])
                data = extra[q + 4:q + 4 + hlen]
                if hid == 1:
                    k = 0
                    if lusize == 0xFFFFFFFF:
                        lusize = struct.unpack("<Q", data[k:k + 8])[0]
                        k += 8
                    if lcsize == 0xFFFFFFFF:
                        lcsize = struct.unpack("<Q", data[k:k + 8])[0]
                q += 4 + hlen
            if lname != name or lmethod != method or flag != 0 or lcsize != csize or f"{lcrc:08x}" != crc:
                raise ValueError("local header differs from the plan")
            start = rel + 30 + nlen + xlen
            if offset + (start - rel) + csize - 1 > last:
                raise ValueError("member data runs past its span")
            data = body[start:start + csize]
            if len(data) != csize:
                raise ValueError("member data is short")
            if method == 0:
                content = data
            elif method == 8:
                inflater = zlib.decompressobj(-15)
                content = inflater.decompress(data, size + 1) + inflater.flush()
            else:
                raise ValueError(f"method {method}")
            if len(content) != size or f"{zlib.crc32(content) & 0xFFFFFFFF:08x}" != crc:
                raise ValueError("size or CRC-32 differs")
            out[name] = (content, None)
        except (ValueError, zlib.error, UnicodeDecodeError, struct.error) as error:
            out[name] = (None, str(error))
    return out


# ---------------------------------------------------------------------- transport


class Transport:
    """One HTTPS connection to the data host, opened when needed. Redirects are never followed."""

    def __init__(self):
        self.connection = None

    def get(self, path, byte_range=None):
        if self.connection is None:
            self.connection = http.client.HTTPSConnection(DATA_HOST, timeout=TIMEOUT_SECONDS,
                                                          context=ssl.create_default_context())
        headers = {"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Encoding": "identity"}
        if byte_range:
            headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
        try:
            self.connection.request("GET", path, headers=headers)
            return self.connection.getresponse()
        except (OSError, http.client.HTTPException) as error:
            self.close()
            raise Retry(f"connection: {error.__class__.__name__}") from error

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None


# ---------------------------------------------------------------------- the run


class Run:
    def __init__(self, stage, dest, log, transport=None, git=None, here=HERE, sleep=time.sleep,
                 clock=time.monotonic, free_bytes=None):
        self.stage, self.dest, self.log_path, self.here = stage, Path(dest), Path(log), Path(here)
        self.transport = transport or Transport()
        self.git = git or Git(here)
        self.sleep, self.clock = sleep, clock
        self.free_bytes = free_bytes or (lambda p: shutil.disk_usage(p).free)
        self.last_request = None
        self.state = None
        self.repeats_run = 0
        self.failures_in_a_row = 0

    # -- records
    def log(self, record):
        record = dict(record, stage=self.stage, utc=utc())
        with open(self.log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def save_state(self):
        self.state["saved"] = utc()
        tmp = self.dest / "FETCH-STATE.json.tmp"
        tmp.write_text(json.dumps(self.state, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, self.dest / "FETCH-STATE.json")

    # -- one request
    def request(self, label, path, byte_range, bound):
        if self.state["requests_data_host"] >= bound:
            raise Halt(f"the request bound {bound} would be passed")
        if self.last_request is not None:
            wait = self.last_request + PACE_SECONDS - self.clock()
            if wait > 0:
                self.sleep(wait)
        self.state["requests_data_host"] += 1
        self.state["runs"][-1]["requests_data_host"] += 1
        self.save_state()
        rng = f"{byte_range[0]}-{byte_range[1]}" if byte_range else ""
        self.log({"phase": "before", "name": label, "url": f"https://{DATA_HOST}{path}", "range": rng})
        self.last_request = self.clock()
        try:
            response = self.transport.get(path, byte_range)
        except Retry as failure:
            self.log({"phase": "after", "name": label, "url": f"https://{DATA_HOST}{path}", "range": rng, "status": None,
                      "bytes": 0, "sha256": "", "note": str(failure)})
            raise
        status = response.status
        headers = {k.lower(): v for k, v in response.getheaders()}
        after = {"phase": "after", "name": label, "url": f"https://{DATA_HOST}{path}", "range": rng, "status": status}
        if status in (301, 302, 303, 307, 308) or (byte_range and status == 200):
            self.transport.close()
            self.log(dict(after, bytes=0, sha256="", note="closed before any body byte"))
            raise Halt(f"{label}: status {status} (a redirect or a whole-file answer)")
        if status == 429 or 500 <= status <= 599:
            self.transport.close()
            self.log(dict(after, bytes=0, sha256="", note="closed before any body byte"))
            wait = headers.get("retry-after", "")
            raise Retry(f"status {status}", float(wait) if wait.isdigit() else None)
        if byte_range:
            size = self.archive_size
            expected = f"bytes {byte_range[0]}-{byte_range[1]}/{size}"
            length = byte_range[1] - byte_range[0] + 1
            if status != 206 or headers.get("content-range") != expected or \
                    headers.get("content-length", str(length)) != str(length):
                self.transport.close()
                self.log(dict(after, bytes=0, sha256="", note="closed before any body byte"))
                raise Halt(f"{label}: status {status}, Content-Range {headers.get('content-range')!r}")
        elif status != 200:
            self.transport.close()
            self.log(dict(after, bytes=0, sha256="", note="closed before any body byte"))
            raise Halt(f"{label}: status {status}")
        try:
            body = response.read(length + 1) if byte_range else response.read()
        except (OSError, http.client.HTTPException) as error:
            self.transport.close()
            self.log(dict(after, bytes=0, sha256="", note=f"dropped: {error.__class__.__name__}"))
            raise Retry("dropped connection") from error
        self.log(dict(after, bytes=len(body), sha256=sha256(body)))
        if byte_range and len(body) != length:
            self.transport.close()
            raise Retry(f"body of {len(body)} bytes, expected {length}")
        return body

    def ask(self, label, path, byte_range, bound, check=None):
        """A request with the repeat rules; check(body) may raise Retry to ask once more."""
        repeats = 0
        while True:
            try:
                body = self.request(label, path, byte_range, bound)
                if check:
                    check(body)
                self.failures_in_a_row = 0
                return body
            except Retry as failure:
                self.failures_in_a_row += 1
                self.state["runs"][-1]["failures"].append({"name": label, "reason": str(failure), "utc": utc()})
                self.save_state()
                if self.failures_in_a_row >= FAILURES_IN_A_ROW:
                    raise Halt(f"{FAILURES_IN_A_ROW} failures in a row (last: {label}: {failure})")
                if repeats >= REPEATS_PER_RANGE or self.repeats_run >= REPEATS_PER_RUN:
                    raise Halt(f"repeats exhausted at {label}: {failure}")
                repeats += 1
                self.repeats_run += 1
                wait = (failure.wait if failure.wait is not None else DEFAULT_WAIT_SECONDS) * 2 ** (repeats - 1)
                self.sleep(wait)

    # -- pins
    def read_pins(self, pins, plan, bound):
        problems, transfer_ok = [], True
        for pin in pins:
            if pin["kind"] == "record":
                self.archive_size = None
                body = self.ask("record", RECORD_PATH, None, bound)
                record = json.loads(body)
                if sha256(canonical_record(record).encode("ascii")) != RECORD_CANONICAL_SHA256:
                    problems.append("the record's canonical SHA-256 differs from the pin")
                lic = record["metadata"].get("license")
                if (lic.get("id") if isinstance(lic, dict) else lic) != LICENCE_ID:
                    problems.append("the record's licence is not cc-by-4.0")
                is_last = record.get("metadata", {}).get("relations", {}).get("version", [{}])[0].get("is_last")
                self.state["runs"][-1]["record_is_last"] = is_last
                continue
            e = pin["experiment"]
            n = int(e[len("experiment"):])
            self.archive_size = plan["archives"][e]["size"]
            path = ARCHIVE_PATH.format(n=n)
            body = self.ask(f"{pin['kind']} {e}", path, pin["range"], bound)
            if pin["kind"] == "tail":
                if sha256(body) != pin["sha256"]:
                    problems.append(f"the last 98 bytes of {e} differ from the pin")
                continue
            parts = split_members(body, pin["range"][0], pin["members"])
            bad = [name for name, (content, reason) in parts.items() if reason]
            licence_ok = False
            if not bad:
                try:
                    description = json.loads(parts["dataset_description.json"][0].decode("utf-8"))
                except (KeyError, ValueError, UnicodeDecodeError):
                    description = None
                licence_ok = isinstance(description, dict) and description.get("License") == LICENCE_TEXT
                for name, (content, _) in parts.items():
                    self.write_member(e, name, content)
            if bad or not licence_ok:
                reason = (f"{e}: root members {bad}" if bad else
                          f"{e}: dataset_description.json is not valid JSON with the licence {LICENCE_TEXT}")
                if e in ("experiment2", "experiment3"):
                    transfer_ok = False
                    self.state["transfer_part"] = f"not fetched: {reason}"
                else:
                    problems.append(reason)
        if problems:
            raise Halt("pins differ: " + "; ".join(problems))
        return transfer_ok

    # -- members
    def write_member(self, experiment, name, content):
        key = f"{experiment}/{name}"
        digest = sha256(content)
        known = self.state["received"].get(key)
        path = self.dest / experiment / name
        if known:
            if known["sha256"] != digest or sha256(path.read_bytes()) != digest:
                raise Halt(f"{key} differs from the copy received earlier")
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "xb") as handle:
            handle.write(content)
        self.state["received"][key] = {"sha256": digest, "bytes": len(content)}

    def fetch_range(self, item, plan, bound):
        e, (first, last) = item["experiment"], item["range"]
        self.archive_size = plan["archives"][e]["size"]
        path = ARCHIVE_PATH.format(n=int(e[len("experiment"):]))
        label = f"{e} {item['subject']} {first}-{last}"
        result = {}

        def check(body):
            parts = split_members(body, first, item["members"])
            result["parts"] = parts
            if any(reason for _, reason in parts.values()) and not result.get("asked_again"):
                result["asked_again"] = True
                raise Retry("a member failed its checks")

        self.ask(label, path, item["range"], bound, check)
        for name, (content, reason) in result["parts"].items():
            if reason:
                rec = recording_of(name)
                self.state["dropped_recordings"].append(
                    {"experiment": e, "recording": "_".join(rec) if rec else name, "member": name, "reason": reason})
            else:
                self.write_member(e, name, content)
        self.state["done_ranges"].append(f"{e}:{first}-{last}")
        self.save_state()

    # -- the resume (L11)
    def resume_decision(self):
        """The lead's RESUME-DECISION.json in --dest: decision "resume", by, a UTC time after the halted run
        ended (its recorded end; if the process was killed before it could record one, the last time its
        state was saved) and not in the future, and a reason. Refused otherwise."""
        path = self.dest / RESUME_DECISION
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise Refused(f"no readable {RESUME_DECISION} in --dest: the lead records the decision before a resume")
        first = self.state["runs"][0]
        when = d.get("utc") if isinstance(d, dict) else None
        try:
            stamp = datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except (TypeError, ValueError):
            raise Refused(f"{RESUME_DECISION} has no UTC time of the form YYYY-MM-DDTHH:MM:SSZ")
        if d.get("decision") != "resume" or not d.get("by") or not d.get("reason"):
            raise Refused(f"{RESUME_DECISION} must give decision 'resume', by and reason")
        ended = first.get("ended") or self.state.get("saved") or first.get("started")
        if ended and stamp < datetime.strptime(ended[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc):
            raise Refused(f"{RESUME_DECISION} is older than the halt")
        if stamp > datetime.now(timezone.utc):
            raise Refused(f"{RESUME_DECISION} is stamped in the future")
        return {k: d[k] for k in ("decision", "by", "utc", "reason")}

    def check_received(self):
        """Before a resume: every file already received is present with its recorded SHA-256."""
        bad = [key for key, v in self.state["received"].items()
               if not (self.dest / key).is_file() or sha256((self.dest / key).read_bytes()) != v["sha256"]]
        if bad:
            raise Refused(f"{len(bad)} received files differ from their recorded SHA-256 (first: {bad[0]}); "
                          "return to the lead")

    # -- the stage
    def execute(self, resume=False):
        allocation = json.loads((self.here / "ALLOCATION.json").read_bytes())
        plan = json.loads((self.here / "FETCH-PLAN.json").read_bytes())
        pins, ranges = stage_lease(self.stage, self.here, plan, allocation)
        planned = allocation["stages"][self.stage]["planned_requests"]
        if planned != len(pins) + len(ranges):
            raise Refused("ALLOCATION.json's planned requests differ from the lease")
        if resume:
            if not (self.dest / "FETCH-STATE.json").is_file():
                raise Refused("nothing to resume: no FETCH-STATE.json in --dest")
            self.state = json.loads((self.dest / "FETCH-STATE.json").read_text())
            if self.state.get("stage") != self.stage or self.state.get("complete"):
                raise Refused("the state in --dest is not a halted run of this stage")
            if len(self.state["runs"]) != 1:
                raise Refused("a stage may be resumed once only; return to the lead")
            decision = self.resume_decision()
            self.check_received()
            bound = planned + len(pins) + 40
        else:
            if self.dest.exists():
                raise Refused("--dest must be a new directory")
            self.dest.mkdir(parents=True)
            self.state = {"stage": self.stage, "runs": [], "requests_data_host": 0, "received": {},
                          "done_ranges": [], "dropped_recordings": [], "transfer_part": "fetched",
                          "complete": False, "planned_requests": planned}
            bound = planned + 20
        if self.free_bytes(self.dest) < MIN_FREE_BYTES:
            raise Refused("less than 5 GB of disk is free")
        self.state["runs"].append({"started": utc(), "resume": resume, "requests_data_host": 0,
                                   "failures": [], "bound": bound})
        if resume:
            self.state["runs"][-1]["lead_decision"] = decision
            self.state["runs"][-1]["received_files_checked"] = len(self.state["received"])
        self.save_state()
        try:
            transfer_ok = self.read_pins(pins, plan, bound)
            for i, item in enumerate(ranges):
                if item["part"] == "transfer" and not transfer_ok:
                    continue
                if f"{item['experiment']}:{item['range'][0]}-{item['range'][1]}" in self.state["done_ranges"]:
                    continue
                if i % 50 == 0 and self.free_bytes(self.dest) < MIN_FREE_BYTES:
                    raise Halt("less than 5 GB of disk is free")
                self.fetch_range(item, plan, bound)
        except Halt as reason:
            self.state["runs"][-1]["halted"] = str(reason)
            raise
        except BaseException as error:                 # an uncaught error or an interrupt also ends the run
            self.state["runs"][-1]["stopped"] = f"{error.__class__.__name__}: {error}"
            raise
        finally:
            self.state["runs"][-1]["ended"] = utc()    # recorded however the run stops (the resume check)
            self.save_state()
            self.transport.close()
        dropped = len({(d["experiment"], d["recording"]) for d in self.state["dropped_recordings"]})
        self.state["complete"] = True
        self.save_state()
        members = {"schema": "interoceptomics-members/1", "study": STUDY, "protocol_version": PROTOCOL_VERSION,
                   "stage": self.stage, "transfer_part": self.state["transfer_part"],
                   "members": {k: v["sha256"] for k, v in sorted(self.state["received"].items())},
                   "dropped_recordings": self.state["dropped_recordings"],
                   "requests_data_host": self.state["requests_data_host"]}
        (self.dest / f"MEMBERS-{self.stage}.json").write_text(json.dumps(members, indent=1, sort_keys=True) + "\n")
        return {"members": len(members["members"]), "dropped_recordings": dropped,
                "requests_data_host": self.state["requests_data_host"], "transfer_part": self.state["transfer_part"]}


def evaluate_gates(stage, here, git, real):
    """Tip of the public main branch after the gates, or Refused."""
    local_tip = git.rev(LOCAL_COPY_OF_PUBLIC_BRANCH)
    if not local_tip:
        raise Refused("no local copy of the public main branch (fetch it first)")
    problems = gate_problems(stage, here, git, local_tip)
    if problems:
        raise Refused("; ".join(problems))
    if real and git.ls_remote_tip() != local_tip:
        raise Refused("the public main branch differs from the fetched local copy; fetch it again")
    return local_tip


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stage", choices=("D1", "D2"), required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--dest")
    ap.add_argument("--log")
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args(argv)
    git = Git(HERE)
    try:
        if a.dry_run:
            tip = evaluate_gates(a.stage, HERE, git, real=False)
            plan = json.loads((HERE / "FETCH-PLAN.json").read_bytes())
            allocation = json.loads((HERE / "ALLOCATION.json").read_bytes())
            pins, ranges = stage_lease(a.stage, HERE, plan, allocation)
            print(json.dumps({"stage": a.stage, "public_tip_local_copy": tip, "pin_requests": len(pins),
                              "member_ranges": len(ranges),
                              "member_bytes": sum(r["range"][1] - r["range"][0] + 1 for r in ranges),
                              "people": allocation["stages"][a.stage]["people"]}, indent=1))
            return 0
        if not a.dest or not a.log:
            raise Refused("--dest and --log are required for a real run")
        log = Path(a.log)
        log.parent.mkdir(parents=True, exist_ok=True)
        evaluate_gates(a.stage, HERE, git, real=False)            # local checks first: no request yet
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"phase": "before", "name": "git ls-remote", "url": PUBLIC_REPOSITORY,
                                     "stage": a.stage, "utc": utc()}) + "\n")
        try:
            tip = evaluate_gates(a.stage, HERE, git, real=True)
        finally:
            with open(log, "a", encoding="utf-8") as handle:
                handle.write(json.dumps({"phase": "after", "name": "git ls-remote", "stage": a.stage,
                                         "local_copy": git.rev(LOCAL_COPY_OF_PUBLIC_BRANCH), "utc": utc()}) + "\n")
        summary = Run(a.stage, a.dest, log).execute(resume=a.resume)
        print(json.dumps(dict(summary, stage=a.stage, public_tip=tip), indent=1))
        return 0
    except Refused as reason:
        print(f"refused: {reason}", file=sys.stderr)
        return REFUSED
    except Halt as reason:
        print(f"halted: {reason}", file=sys.stderr)
        return HALTED


if __name__ == "__main__":
    sys.exit(main())
