#!/usr/bin/env python3
"""python3 run/host.py final.mp4 -> puts the file on the "media" branch and prints its public URL.

The branch is always one parentless commit holding one file, so the repo does not grow.
Only git plumbing is used: main, the index and the working tree are never touched.
"""
import os
import secrets
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = "refs/heads/media"   # the only ref this script ever pushes
MAX_BYTES = 95_000_000
WAIT_SECONDS = 420


def git(*args, stdin=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="Claude", GIT_AUTHOR_EMAIL="noreply@anthropic.com",
               GIT_COMMITTER_NAME="Claude", GIT_COMMITTER_EMAIL="noreply@anthropic.com")
    p = subprocess.run(["git", "-C", ROOT, *args], input=stdin, capture_output=True, text=True, env=env, timeout=600)
    if p.returncode:
        # not the arguments or the remote URL: either could carry a token
        sys.exit(f"host: git {args[0]} failed: {p.stderr.strip().splitlines()[-1:]}")
    return p.stdout.strip()


def size_at(url):
    req = urllib.request.Request(url, method="HEAD", headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return int(r.headers["Content-Length"]) if r.status == 200 else None


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 run/host.py final.mp4")
    path = os.path.abspath(sys.argv[1])
    if not os.path.isfile(path):
        sys.exit(f"host: no such file: {path}")
    size = os.path.getsize(path)
    if not 0 < size <= MAX_BYTES:
        sys.exit(f"host: {size} bytes; must be over 0 and at most {MAX_BYTES}")
    owner_repo = "/".join(git("remote", "get-url", "origin").removesuffix("/").removesuffix(".git")
                          .replace(":", "/").split("/")[-2:])
    name = secrets.token_urlsafe(24) + ".mp4"
    blob = git("hash-object", "-w", "--no-filters", path)
    tree = git("mktree", stdin=f"100644 blob {blob}\t{name}\n")
    commit = git("commit-tree", tree, "-m", "media")
    git("push", "--quiet", "--force", "origin", f"{commit}:{BRANCH}")

    # the commit id, not the branch name, so no stale branch cache is involved
    url = f"https://raw.githubusercontent.com/{owner_repo}/{commit}/{name}"
    deadline, last = time.time() + WAIT_SECONDS, "no answer"
    while time.time() < deadline:
        try:
            got = size_at(url)
            if got == size:
                print(url)
                return
            last = f"size {got}, expected {size}"
        except (OSError, TypeError, ValueError) as e:
            last = str(e)
        time.sleep(10)
    sys.exit(f"host: pushed, but the URL did not serve the file within {WAIT_SECONDS} s ({last})")


if __name__ == "__main__":
    main()
