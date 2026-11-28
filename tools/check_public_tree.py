"""Fail closed on files outside PUBLIC_FILES.txt and common private payloads.

Reads Git blobs, not ignored local files. Run with --staged immediately before
committing. No secret values are included in error output.
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [
    ("personal home path", re.compile(rb"(?:/Users/|/home/)[A-Za-z0-9_.-]+")),
    ("non-demo WeChat ID", re.compile(rb"wxid_(?!(?:demo|friend)\b)[A-Za-z0-9_]+")),
    ("private key block", re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("GitHub credential", re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("key-like literal", re.compile(rb'''["'](?:aeskey|pw|password|api_key|token|key)["']\s*:\s*["'][A-Za-z0-9+/=_-]{24,}["']''', re.I)),
]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def scan_payload(path, data):
    errors = []
    if len(data) > 256 * 1024 or b"\0" in data:
        errors.append(f"{path}: binary or oversized payload")
    for label, pattern in PATTERNS:
        if pattern.search(data):
            errors.append(f"{path}: {label}")
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--staged", action="store_true")
    args = p.parse_args()
    tree = git("ls-files", "--stage", "-z").split(b"\0")
    if not any(tree):
        raise SystemExit("No Git-index files found; explicitly stage the public allowlist first")
    # The allowlist itself must be the reviewed staged blob, not a mutable worktree file.
    allow = set(git("show", ":PUBLIC_FILES.txt").decode().splitlines())
    errors, files = [], []
    for item in filter(None, tree):
        metadata, encoded_path = item.split(b"\t", 1)
        mode, oid, stage = metadata.decode().split()
        path = encoded_path.decode()
        files.append(path)
        if path not in allow or mode not in ("100644", "100755") or stage != "0":
            errors.append(f"{path}: path or mode is outside the public allowlist")
            continue
        data = git("cat-file", "blob", oid) if args.staged else git("show", f"HEAD:{path}")
        errors.extend(scan_payload(path, data))
    if set(files) != allow:
        errors.append("Allowlist and index do not contain exactly the same files")
    if errors:
        raise SystemExit("PUBLICATION BLOCKED\n" + "\n".join(errors))
    print(f"Public boundary passed: {len(files)} allowlisted text files; no matched private payloads.")


if __name__ == "__main__":
    main()
