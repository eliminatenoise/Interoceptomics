"""A throwaway git repository for the gate tests. It lives in a temporary folder, reads no user or
system git configuration (GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1) and is told its
remote's address through the environment only, so no configuration file outside it is touched.
Nothing is fetched or pushed: the 'public main branch' is the ref refs/remotes/origin/main set
by hand, as the downloader's dry run reads it."""

import os
import shutil
import subprocess
from pathlib import Path

PUBLIC = "https://github.com/eliminatenoise/Interoceptomics.git"
V2 = Path(__file__).resolve().parent.parent
V1 = V2.parent


def environment(origin=PUBLIC):
    env = dict(os.environ)
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@invalid", GIT_COMMITTER_NAME="test",
               GIT_COMMITTER_EMAIL="test@invalid", GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="remote.origin.url",
               GIT_CONFIG_VALUE_0=origin)
    return env


class Repo:
    def __init__(self, top):
        self.top = Path(top)
        self.v1 = self.top / "models" / "chest-belly-airflow"
        self.v2 = self.v1 / "v2"
        self.v2.mkdir(parents=True)
        self.git("init", "-q")

    def git(self, *args, env=None):
        done = subprocess.run(["git", "-C", str(self.top), *args], capture_output=True, text=True,
                              env=env or environment(), check=False)
        if done.returncode != 0:
            raise RuntimeError(done.stderr)
        return done.stdout.strip()

    def copy_v1(self, code=False):
        shutil.copyfile(V1 / "ALLOCATION.json", self.v1 / "ALLOCATION.json")
        if code:
            shutil.copytree(V1 / "pipeline", self.v1 / "pipeline", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(V1 / "run_s2.py", self.v1 / "run_s2.py")

    def copy_v2(self, names):
        for name in names:
            source = V2 / name
            if source.is_dir():
                shutil.copytree(source, self.v2 / name, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                (self.v2 / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, self.v2 / name)

    def commit_and_publish(self, message="seal"):
        """Commit everything and point refs/remotes/origin/main at the commit."""
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def run(self, *args, origin=PUBLIC, cwd=None):
        import sys
        done = subprocess.run([sys.executable, "-I", "-B", *map(str, args)], capture_output=True, text=True,
                              env=environment(origin), cwd=cwd or self.top, check=False)
        return done.returncode, done.stdout + done.stderr
