#!/usr/bin/env python3
"""Download the files of the chest-belly-airflow study, in stages, with gates.

The list of files comes from ALLOCATION.json and from nowhere else. A stage
is refused unless the seal that opens it is on the public main branch:

    pins  the licence text, the checksum manifest, the subject table and the
          dataset page (no recording); compared with the pins below
    D1    the count file and the unit file of each of the 48 fitting people;
          refused unless ALLOCATION.json, byte for byte as in this folder,
          is on the public main branch (seal C0)
    D2    the same two files of each of the 32 test people; refused unless,
          in addition, FREEZE.json is in this folder, is byte for byte on the
          public main branch (seal C2) and names this allocation

No other file of the dataset can be requested through this script.

Usage (standard library only; run with isolated mode):

    python3 -I fetch.py --stage D1 --dry-run
    python3 -I fetch.py --stage D1 --dest DIR --log FILE

--dry-run makes no network request. It evaluates the gate against the local
copy of the public main branch (refs/remotes/origin/main) and prints the
requests a real run would make, or the reasons for refusal.

A real run asks the public repository for the tip of its main branch, writes
a line to the log before every request (URL, byte range, time) and one after
it (status, bytes, SHA-256), waits at least 2.5 s between requests, uses one
connection at a time, follows no redirect, retries once after 60 s on status
429 or 5xx and then halts. Each file goes into its own new directory under
DIR and is kept only if its SHA-256 equals the value in ALLOCATION.json.
Downloaded files are data: keep DIR outside the repository and run code that
reads them with isolated mode from another directory.

The gates guard against mistakes. They do not stop a person who edits this
script or points it at another repository; the reviews named in the protocol
are the check on that.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC_REPOSITORY = "https://github.com/eliminatenoise/Interoceptomics.git"
PUBLIC_BRANCH = "refs/heads/main"
LOCAL_COPY_OF_PUBLIC_BRANCH = "refs/remotes/origin/main"
FILES_URL = "https://physionet.org/files/respiratory-dataset/1.0.0/"
PAGE_URL = "https://physionet.org/content/respiratory-dataset/1.0.0/"
USER_AGENT = (
    "interoceptomics-chest-belly-airflow/1 (research download; one request every "
    "2 s at most; https://github.com/eliminatenoise/Interoceptomics)"
)
PINS = {
    "LICENSE.txt": ("9a78e7f22742dde9f66ae235ec793ba2212019dc4d0ced75c4da09ced0b35fb2", 14842),
    "SHA256SUMS.txt": ("6f31eb21dad19e24d6f036aa3fe685ed7dde31f11593862abed9b935c7660319", 31949),
    "subject-info.csv": ("21e1aa69f102c343894b8b72de4e036202c60f1f28d6b50d725f1846b30135b8", 80700),
}
# The page carries counters that change, so it is checked by these texts, not by a hash.
PAGE_TEXTS = (
    "Respiratory dataset from PEEP study with expiratory occlusion",
    "Version: 1.0.0",
    "10.13026/d767-e709",
    "Creative Commons Attribution 4.0 International Public License",
    "Anyone can access the files, as long as they conform to the terms of the specified license.",
)
STAGES = {"pins": None, "D1": "fitting", "D2": "test"}
EXPECTED_FILES = {"D1": 96, "D2": 64}
PACE_SECONDS = 2.5
RETRY_AFTER_SECONDS = 60
MAX_FILE_BYTES = 64_000_000
MIN_FREE_BYTES = 3_000_000_000
REFUSED = 3


class Halt(Exception):
    """Stop and report; nothing is retried or cleaned up automatically."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*arguments):
    done = subprocess.run(
        ["git", "-C", str(HERE), *arguments], capture_output=True, text=True, check=False
    )
    return done.returncode, done.stdout.strip()


def blob_on(commit, relative_path):
    code, out = git("rev-parse", "--verify", "--quiet", f"{commit}:{relative_path}")
    return out if code == 0 else None


def local_blob(path):
    code, out = git("hash-object", "--", str(path))
    return out if code == 0 else None


class Run:
    def __init__(self, stage, dry_run, dest, log):
        self.stage, self.dry_run, self.dest, self.log_path = stage, dry_run, dest, log
        self.last_request = time.monotonic()  # so that the first request also waits
        self.allowed_roles = set()

    # ---- log and requests -------------------------------------------------

    def log(self, record):
        record = dict(record, stage=self.stage, utc=utc())
        if self.dry_run:
            return
        with open(self.log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def wait_for_pace(self):
        wait = self.last_request + PACE_SECONDS - time.monotonic()
        if wait > 0:
            time.sleep(wait)

    def get(self, name, url, target):
        """One paced, logged request; the body is streamed to `target`."""
        if self.dry_run:
            raise Halt("internal error: a request was attempted in a dry run")
        for attempt in (1, 2):
            self.wait_for_pace()
            self.log({"phase": "before", "name": name, "url": url, "range": "", "attempt": attempt})
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            digest, size, status, location, too_large = hashlib.sha256(), 0, None, "", False
            try:
                with urllib.request.build_opener(NoRedirect).open(request, timeout=120) as response:
                    status = response.status
                    with open(target, "wb") as handle:
                        for block in iter(lambda: response.read(1 << 16), b""):
                            size += len(block)
                            if size > MAX_FILE_BYTES:
                                too_large = True
                                break
                            digest.update(block)
                            handle.write(block)
            except urllib.error.HTTPError as error:
                status, location = error.code, error.headers.get("Location", "")
            except urllib.error.URLError as error:
                status = f"no response ({error.reason})"
            finally:
                self.last_request = time.monotonic()
            record = {"phase": "after", "name": name, "url": url, "range": "", "attempt": attempt,
                      "status": status, "bytes": size, "sha256": digest.hexdigest() if size else ""}
            if location:
                record["location"] = location
            self.log(record)
            if too_large:
                raise Halt(f"{name}: response larger than {MAX_FILE_BYTES} bytes; halted")
            if status == 200:
                return digest.hexdigest(), size
            if attempt == 1 and isinstance(status, int) and (status == 429 or 500 <= status < 600):
                time.sleep(RETRY_AFTER_SECONDS)
                continue
            raise Halt(f"{name}: status {status}; halted, nothing was retried further")
        raise Halt(f"{name}: halted after one retry")

    # ---- gates ------------------------------------------------------------

    def public_main(self, reasons):
        """Return the commit taken as the tip of the public main branch."""
        code, top = git("rev-parse", "--show-toplevel")
        if code != 0:
            reasons.append("this folder is not inside a git checkout of the repository")
            return None
        if self.dry_run:
            code, origin = git("remote", "get-url", "origin")
            if code != 0 or origin.removesuffix(".git") != PUBLIC_REPOSITORY.removesuffix(".git"):
                reasons.append("the remote named origin is not the public repository")
                return None
            code, tip = git("rev-parse", "--verify", "--quiet", LOCAL_COPY_OF_PUBLIC_BRANCH + "^{commit}")
            if code != 0:
                reasons.append("no local copy of the public main branch")
                return None
            return tip
        self.wait_for_pace()
        self.log({"phase": "before", "name": "public_main_tip", "url": PUBLIC_REPOSITORY, "range": ""})
        done = subprocess.run(
            ["git", "ls-remote", PUBLIC_REPOSITORY, PUBLIC_BRANCH], capture_output=True, text=True, check=False
        )
        self.last_request = time.monotonic()
        tip = done.stdout.split()[0] if done.returncode == 0 and done.stdout.split() else ""
        self.log({"phase": "after", "name": "public_main_tip", "url": PUBLIC_REPOSITORY, "range": "",
                  "status": done.returncode, "bytes": len(done.stdout), "sha256": "", "tip": tip})
        if len(tip) != 40:
            reasons.append("the public repository did not report the tip of its main branch")
            return None
        if git("cat-file", "-e", tip + "^{commit}")[0] != 0:
            reasons.append("the tip of the public main branch is not in this checkout; fetch it first")
            return None
        return tip

    def gate(self):
        """Return (reasons for refusal, facts). An empty list of reasons opens the stage."""
        reasons, facts = [], {}
        if self.stage == "pins":
            return reasons, facts
        tip = self.public_main(reasons)
        if tip is None:
            return reasons, facts
        facts["public_main_commit"] = tip
        code, prefix = git("rev-parse", "--show-prefix")
        allocation = HERE / "ALLOCATION.json"
        on_main = blob_on(tip, prefix + "ALLOCATION.json")
        if on_main is None or on_main != local_blob(allocation):
            reasons.append("seal C0: ALLOCATION.json as in this folder is not on the public main branch")
        if self.stage == "D2":
            freeze = HERE / "FREEZE.json"
            if not freeze.is_file():
                reasons.append("seal C2: there is no FREEZE.json in this folder")
            else:
                on_main = blob_on(tip, prefix + "FREEZE.json")
                if on_main is None or on_main != local_blob(freeze):
                    reasons.append("seal C2: FREEZE.json as in this folder is not on the public main branch")
                try:
                    document = json.loads(freeze.read_text(encoding="utf-8"))
                except ValueError:
                    document = {}
                if not isinstance(document, dict):
                    document = {}
                if (
                    document.get("schema") != "interoceptomics-freeze/1"
                    or document.get("study") != "chest-belly-airflow"
                    or document.get("allocation_sha256") != sha256_file(allocation)
                ):
                    reasons.append("seal C2: FREEZE.json does not name this study and this allocation")
                else:
                    code, commit = git("log", "-1", "--format=%H", tip, "--", "FREEZE.json")
                    facts["freeze_commit"] = commit
        if not reasons:
            self.allowed_roles.add("fitting" if self.stage == "D1" else "test")
        return reasons, facts

    # ---- lists ------------------------------------------------------------

    def recording_files(self):
        """The files of this stage, from ALLOCATION.json checked against the pinned manifest."""
        manifest_path = HERE / "pins" / "SHA256SUMS.txt"
        if sha256_file(manifest_path) != PINS["SHA256SUMS.txt"][0]:
            raise Halt("the manifest copy in pins/ differs from its pin")
        manifest = {}
        for line in manifest_path.read_text(encoding="ascii").splitlines():
            sha, _, name = line.partition(" ")
            manifest[name] = sha
        allocation = json.loads((HERE / "ALLOCATION.json").read_text(encoding="ascii"))
        role = STAGES[self.stage]
        files = []
        for person in allocation["people"]:
            if person["role"] != role:
                continue
            for kind in ("counts", "units"):
                entry = person["files"][kind]
                if manifest.get(entry["name"]) != entry["sha256"]:
                    raise Halt(f"ALLOCATION.json and the manifest differ for {entry['name']}")
                files.append({"subject": person["subject"], "role": person["role"], "kind": kind,
                              "name": entry["name"], "sha256": entry["sha256"]})
        if len(files) != EXPECTED_FILES[self.stage]:
            raise Halt(f"expected {EXPECTED_FILES[self.stage]} files, found {len(files)}")
        return files

    # ---- stages -----------------------------------------------------------

    def new_directory(self, *parts):
        directory = self.dest.joinpath(*parts)
        directory.mkdir(parents=True, exist_ok=False)
        return directory

    def fetch_pins(self, label):
        """Re-read the licence, the manifest, the subject table and the page; stop on any difference."""
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        for name, (pin, size) in PINS.items():
            target = self.new_directory(f"{label}-{stamp}", name + ".d") / name
            found, got = self.get(name, FILES_URL + name, target)
            if found != pin or got != size:
                raise Halt(f"{name} differs from its pin; the stage stops and the lead is told")
        target = self.new_directory(f"{label}-{stamp}", "page.d") / "page.html"
        self.get("dataset page", PAGE_URL, target)
        page = target.read_text(encoding="utf-8", errors="replace")
        missing = [text for text in PAGE_TEXTS if text not in page]
        if missing:
            raise Halt("the dataset page no longer shows: " + "; ".join(missing))

    def fetch_recordings(self, files):
        for entry in files:
            if entry["role"] not in self.allowed_roles:
                raise Halt(f"refused: {entry['name']} belongs to a {entry['role']} person and that gate is closed")
            directory = self.dest / self.stage / f"subject-{entry['subject']:02d}-{entry['kind']}"
            base = entry["name"].rsplit("/", 1)[-1]
            if directory.exists():
                kept = directory / base
                if kept.is_file() and sha256_file(kept) == entry["sha256"]:
                    continue  # received and checked in an earlier run
                raise Halt(f"{directory.name} exists without a checked file; look at it by hand")
            directory.mkdir(parents=True)
            part = directory / (base + ".part")
            found, size = self.get(entry["name"], FILES_URL + entry["name"], part)
            if found != entry["sha256"]:
                part.rename(directory / "REJECTED.bin")
                raise Halt(f"{entry['name']}: SHA-256 differs from ALLOCATION.json; the file was set aside")
            part.rename(directory / base)
            receipt = {"url": FILES_URL + entry["name"], "bytes": size, "sha256": found, "utc": utc(),
                       "subject": entry["subject"], "kind": entry["kind"]}
            (directory / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="ascii")
            self.log(dict(receipt, phase="receipt", name=entry["name"]))

    def run(self):
        reasons, facts = self.gate()
        if reasons:
            print(f"REFUSED: stage {self.stage} is closed.")
            for reason in reasons:
                print("  - " + reason)
            print("No request was made.")
            self.log({"phase": "refused", "name": self.stage, "reasons": reasons})
            return REFUSED
        files = [] if self.stage == "pins" else self.recording_files()
        if self.dry_run:
            print(f"Stage {self.stage} is open ({facts}). A real run would request, in this order:")
            for name in PINS:
                print("  " + FILES_URL + name)
            print("  " + PAGE_URL)
            for entry in files:
                print("  " + FILES_URL + entry["name"])
            print(f"{len(PINS) + 1 + len(files)} requests; none was made (dry run).")
            return 0
        if shutil.disk_usage(self.dest).free < MIN_FREE_BYTES:
            raise Halt("less than 3 GB free at the destination")
        self.log({"phase": "start", "name": self.stage, **facts})
        self.fetch_pins("pins" if self.stage == "pins" else f"pins-before-{self.stage}")
        self.fetch_recordings(files)
        self.log({"phase": "complete", "name": self.stage, "files": len(files)})
        print(f"Stage {self.stage} complete: {len(files)} recording files received and checked.")
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", required=True, choices=sorted(STAGES))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--dest", type=Path, help="directory outside the repository for received files")
    parser.add_argument("--log", type=Path, help="request log (one JSON line before and after each request)")
    args = parser.parse_args()
    if not args.dry_run:
        if args.dest is None or args.log is None:
            parser.error("a real run needs --dest and --log")
        args.dest.mkdir(parents=True, exist_ok=True)
        code, top = git("rev-parse", "--show-toplevel")
        if code == 0 and Path(top) in args.dest.resolve().parents:
            parser.error("--dest must be outside the repository")
    try:
        return Run(args.stage, args.dry_run, args.dest, args.log).run()
    except Halt as halt:
        print("HALTED: " + str(halt))
        return 4


if __name__ == "__main__":
    sys.exit(main())
