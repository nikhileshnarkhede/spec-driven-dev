"""Summarise the current branch's change since it left the base branch, with a fingerprint.

  changeset.py [--base BRANCH] [--write NAME]       full change since the base branch (+ fingerprint)
  changeset.py --snapshot NAME                       also record the current state, to diff against later
  changeset.py --since NAME [--write NAME2]          also show only what changed since that snapshot
  changeset.py ... --print                           also print the diff (the delta with --since) after the summary

If spec/.cdd/ can't be written (a shell that sees the project read-only), --write and --snapshot
exit with code 3 and say so; nothing is half-written. Run again with --print and save the diff with
a file tool instead.

Files the workflow writes (diffs, snapshots) go to spec/.cdd/, a folder that ignores itself
(its own .gitignore holds '*'). Nothing is written inside .git: Claude Code may refuse writes
there. Snapshots are copies of the changed files' contents, not git objects, so nothing is
committed, staged, stashed or added to git's object store.
spec/ is excluded everywhere, so report edits never count as code changes.
"""
import argparse
import base64
import difflib
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

EXCLUDE = ":(exclude)spec"
STATE_DIR = Path("spec") / ".cdd"


def git(*args: str, ok_codes: tuple[int, ...] = (0,)) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    if result.returncode not in ok_codes:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def base_branch(requested: str | None) -> str:
    if requested:
        return requested
    for name in ("main", "master"):
        if subprocess.run(["git", "rev-parse", "--verify", "--quiet", name], capture_output=True).returncode == 0:
            return name
    sys.exit("no main or master branch found; pass --base")


def state_dir() -> Path:
    """spec/.cdd/, created on first use with a .gitignore that ignores the whole folder."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    ignore = STATE_DIR / ".gitignore"
    if not ignore.is_file():
        ignore.write_text("*\n", encoding="utf-8")
    return STATE_DIR


def state_file(name: str) -> Path:
    if not name or Path(name).name != name or name in (".", "..", ".gitignore"):
        sys.exit(f"bad name {name!r}: give a plain file name, it is stored in {STATE_DIR.as_posix()}/")
    return STATE_DIR / name


def base_content(merge_base: str, path: str) -> bytes | None:
    result = subprocess.run(["git", "show", f"{merge_base}:{path}"], capture_output=True)
    return result.stdout if result.returncode == 0 else None


def now_content(path: str) -> bytes | None:
    p = Path(path)
    return p.read_bytes() if p.is_file() else None


def as_lines(data: bytes | None) -> list[str] | None:
    """Text lines, or None for a binary file. A missing file is an empty list."""
    if data is None:
        return []
    if b"\0" in data:
        return None
    return data.decode("utf-8", errors="replace").splitlines(keepends=True)


def file_diff(path: str, old: bytes | None, new: bytes | None) -> tuple[str, int]:
    """Unified diff of one file and its number of changed lines (added + removed)."""
    a, b = as_lines(old), as_lines(new)
    if a is None or b is None:
        return f"Binary files a/{path} and b/{path} differ\n", 0
    lines = list(difflib.unified_diff(a, b, "/dev/null" if old is None else f"a/{path}",
                                      "/dev/null" if new is None else f"b/{path}"))
    text = "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
                   for line in lines)
    changed = sum(1 for line in lines if line[:1] in "+-" and not line.startswith(("+++", "---")))
    return text, changed


def read_snapshot(name: str) -> dict[str, bytes | None]:
    path = state_file(name)
    if not path.is_file():
        sys.exit(f"no snapshot named {name} in {STATE_DIR.as_posix()}/; run with --snapshot {name} first "
                 "(a snapshot an older version of this workflow kept inside .git is not read: do a full review)")
    recorded = json.loads(path.read_text(encoding="utf-8"))
    return {p: (None if v is None else base64.b64decode(v)) for p, v in recorded["files"].items()}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="base branch (default: main, else master)")
    parser.add_argument("--write", metavar="NAME", help="save the diff as spec/.cdd/NAME (the delta when --since is given)")
    parser.add_argument("--snapshot", metavar="NAME", help="record the current state as spec/.cdd/NAME")
    parser.add_argument("--since", metavar="NAME", help="diff against the state recorded in spec/.cdd/NAME")
    parser.add_argument("--print", action="store_true", help="print the diff (the delta with --since) after the summary")
    args = parser.parse_args()

    os.chdir(git("rev-parse", "--show-toplevel").strip())
    base = base_branch(args.base)
    merge_base = git("merge-base", base, "HEAD").strip()
    tracked = [p for p in git("diff", "--name-only", "-z", merge_base, "--", ".", EXCLUDE).split("\0") if p]
    untracked = [p for p in git("ls-files", "--others", "--exclude-standard", "-z", "--", ".", EXCLUDE).split("\0") if p]

    diff = git("diff", merge_base, "--", ".", EXCLUDE)
    for path in untracked:
        diff += git("diff", "--no-index", "--", "/dev/null", path, ok_codes=(0, 1))
    fingerprint = hashlib.sha256(diff.encode("utf-8")).hexdigest()[:12]

    print(f"base: {base} (merge-base {merge_base[:12]})")
    print(f"fingerprint: {fingerprint}")
    print("changed tracked files:", *(tracked or ["(none)"]), sep="\n  ")
    print("new untracked files:", *(untracked or ["(none)"]), sep="\n  ")

    output = diff
    current = sorted(set(tracked) | set(untracked))
    if args.since:  # read before --snapshot can overwrite the same file
        then = read_snapshot(args.since)
        delta_text, delta_lines, delta_files, full_lines = "", 0, [], 0
        for path in current:
            full_lines += file_diff(path, base_content(merge_base, path), now_content(path))[1]
        for path in sorted(set(then) | set(current)):
            base_now = None
            if path not in then or path not in current:
                base_now = base_content(merge_base, path)
            old = then[path] if path in then else base_now
            new = now_content(path) if path in current else base_now
            if old == new:
                continue
            text, changed = file_diff(path, old, new)
            delta_files.append(path)
            delta_text += text
            delta_lines += changed
        output = delta_text
        share = 100.0 * delta_lines / full_lines if full_lines else 0.0
        print(f"since {args.since}: {len(delta_files)} files, {delta_lines} changed lines "
              f"({share:.0f}% of the {full_lines} changed lines in the full change)")
        print("changed since the snapshot:", *(delta_files or ["(none)"]), sep="\n  ")

    if args.write or args.snapshot:
        try:
            state_dir()
            if args.write:  # the diff first: without it nothing can be reviewed
                target = state_file(args.write)
                target.write_text(output, encoding="utf-8")
                print(f"diff written: {target.as_posix()}")
            if args.snapshot:
                target = state_file(args.snapshot)
                files = {p: (None if (c := now_content(p)) is None else base64.b64encode(c).decode("ascii"))
                         for p in current}
                target.write_text(json.dumps({"merge_base": merge_base, "fingerprint": fingerprint, "files": files},
                                             indent=1, sort_keys=True), encoding="utf-8")
                print(f"snapshot: {fingerprint} recorded as {target.as_posix()}")
        except OSError as err:
            print(f"cannot write in {STATE_DIR.as_posix()}/: {err.strerror or err}. Nothing more was saved. "
                  "Run the same command without --write/--snapshot and with --print, then save the printed diff "
                  "with a file tool.", file=sys.stderr)
            sys.exit(3)

    if args.print:
        print("----- diff -----")
        sys.stdout.write(output)

if __name__ == "__main__":
    main()
