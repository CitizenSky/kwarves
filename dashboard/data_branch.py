#!/usr/bin/env python3
"""Keep the generated dashboard folders on the dashboard-data branch instead of main.

The light-curve images (dashboard/lightcurves) and the per-candidate files
(dashboard/candidate-details) change with every run. Kept on main, every version
stayed in git history forever. The dashboard-data branch holds only the current
state as one commit without parents, so the repository no longer grows with them.

  pull [--ref SHA]   replace both folders with the branch's files (default: branch head)
  push -m MESSAGE    publish both folders. Files another job changed in the meantime
                     are kept: only the files that differ from the state fetched by
                     `pull` are written onto the newest branch head.
  sha                print the commit the local folders came from

Workflows call `pull` before they read or change the folders and `push` afterwards.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BRANCH = "dashboard-data"
REF = f"refs/heads/{BRANCH}"
FOLDERS = ("dashboard/lightcurves", "dashboard/candidate-details")
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
ATTEMPTS = 6


def git(*args: str, env: dict | None = None, input: str | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=REPO, env=env, input=input, text=True,
                            capture_output=True)
    if result.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout.strip()


def base_file() -> Path:
    return REPO / git("rev-parse", "--git-path", "dashboard-data-base")


def remote_head() -> str | None:
    """Current head of the branch on origin, or None when it does not exist yet."""
    line = git("ls-remote", "origin", REF)
    return line.split()[0] if line else None


def fetch(sha: str) -> None:
    git("fetch", "--quiet", "--no-tags", "--depth=1", "origin", sha)


def pull(ref: str | None) -> str:
    sha = ref or remote_head()
    if not sha:
        raise RuntimeError(f"origin has no {BRANCH} branch")
    try:
        fetch(sha)
    except RuntimeError:
        if not ref:
            raise
        # A pinned state can disappear when another job replaces the branch meanwhile.
        sha = remote_head()
        print(f"{BRANCH}: {ref[:12]} is gone, using the current head {sha[:12]}", file=sys.stderr)
        fetch(sha)
    for folder in FOLDERS:
        shutil.rmtree(REPO / folder, ignore_errors=True)
        (REPO / folder).mkdir(parents=True)
    stored = [folder for folder in FOLDERS if git("ls-tree", sha, "--", folder)]
    if stored:
        archive = subprocess.run(["git", "archive", "--format=tar", sha, *stored], cwd=REPO,
                                 capture_output=True, check=True).stdout
        with tempfile.TemporaryFile() as handle:
            handle.write(archive)
            handle.seek(0)
            with tarfile.open(fileobj=handle) as tar:
                tar.extractall(REPO, filter="data")
    base_file().write_text(sha + "\n")
    print(f"{BRANCH} {sha[:12]} -> {', '.join(FOLDERS)}")
    return sha


def local_tree(env: dict) -> str:
    """Tree of the two folders exactly as they are on disk (ignores .gitignore)."""
    git("read-tree", "--empty", env=env)
    present = [folder for folder in FOLDERS if (REPO / folder).is_dir()]
    if present:
        # --sparse: the deploy watcher uses a sparse checkout that excludes these folders
        git("add", "--force", "--sparse", "--all", "--", *present, env=env)
    return git("write-tree", env=env)


def tree_of(sha: str | None) -> str:
    return git("rev-parse", f"{sha}^{{tree}}") if sha else EMPTY_TREE


def push(message: str) -> bool:
    base = base_file().read_text().strip() if base_file().exists() else None
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        ours = local_tree(env)
        if base and ours == tree_of(base):
            print(f"{BRANCH}: no changes")
            return False
        changes = git("diff-tree", "-r", "--no-renames", tree_of(base), ours)
        for _ in range(ATTEMPTS):
            head = remote_head()
            if head:
                fetch(head)
            if head == base or not head:
                tree = ours
            else:
                # Another job published since our pull: apply only our own changes onto its state.
                git("read-tree", head, env=env)
                lines = []
                for line in changes.splitlines():
                    meta, path = line.split("\t", 1)
                    _, new_mode, _, new_sha, status = meta[1:].split()
                    lines.append(f"0 {'0' * 40}\t{path}" if status == "D" else f"{new_mode} {new_sha}\t{path}")
                if lines:
                    git("update-index", "--index-info", env=env, input="\n".join(lines) + "\n")
                tree = git("write-tree", env=env)
            if head and tree == tree_of(head):
                print(f"{BRANCH}: already up to date")
                base_file().write_text(head + "\n")
                return False
            commit = git("commit-tree", tree, "-m", message)
            lease = f"--force-with-lease={REF}:{head or ''}"
            result = subprocess.run(["git", "push", "--quiet", lease, "origin", f"{commit}:{REF}"],
                                    cwd=REPO, text=True, capture_output=True)
            if result.returncode == 0:
                base_file().write_text(commit + "\n")
                print(f"{BRANCH}: published {commit[:12]} ({len(changes.splitlines())} files changed)")
                return True
            print(f"{BRANCH}: branch moved during push, retrying", file=sys.stderr)
    raise RuntimeError(f"could not publish {BRANCH} after {ATTEMPTS} attempts")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    pull_parser = sub.add_parser("pull")
    pull_parser.add_argument("--ref", default=None, help="commit to use instead of the branch head")
    push_parser = sub.add_parser("push")
    push_parser.add_argument("-m", "--message", required=True)
    sub.add_parser("sha")
    args = parser.parse_args(argv)
    if args.command == "pull":
        pull(args.ref)
    elif args.command == "push":
        push(args.message)
    else:
        print(base_file().read_text().strip() if base_file().exists() else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
