"""Which programs would a change to a shared file stop? Read-only. Standard library only, Python 3.11+ and Git.

    python3 -I tools/pinned_by.py tools/coda-pairs.csv           who pins this file, before you change it
    python3 -I tools/pinned_by.py --base origin/main             the same for all files that your branch changed
    python3 -I tools/pinned_by.py --base origin/main --head REF  for another branch or commit, without checking it out

It lists and does not block. See tools/pinned-by.md."""
import argparse
import hashlib
import os
import re
import subprocess
from pathlib import PurePosixPath

PROGRAMS = (".py", ".sh", ".mjs", ".js", ".r", ".R", ".jl", ".ipynb")
SHARED = ("tools", "experiments")      # their own files are pinned by many studies that live beside them
HELPER = "tools/as_published.py"
MANY = 40                              # digests searched as fixed strings
PINS = "pin the old version"
ENV = {**os.environ, "LC_ALL": "C", "GIT_NO_LAZY_FETCH": "1"}       # a partial clone is not filled from its remote


def git(root, *args, stdin=None):
    done = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off", "-c", "diff.autoRefreshIndex=false", *args],
                          input=stdin, capture_output=True, env=ENV)
    unread = args[0] == "grep" and b"unable to read" in done.stderr       # git grep passes over such a file and goes on
    if unread or done.returncode and not (args[0] == "grep" and done.returncode == 1):
        raise SystemExit(done.stderr.decode(errors="replace").strip())
    return done.stdout


def names(out):
    return [n for n in out.decode(errors="surrogateescape").split("\0") if n]


def read(root, ref, path):
    """Bytes of a file at a commit, or in the working tree if ref is None. None if it is not there."""
    if ref is None:
        try:
            with open(f"{root}/{path}", "rb") as f:
                return f.read()
        except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
            return None
    done = subprocess.run(["git", "-C", root, "cat-file", "blob", f"{ref}:{path}"], capture_output=True, env=ENV)
    if done.returncode and b" blob " in git(root, "ls-tree", ref, "--", path):
        raise SystemExit(f"{path}: it is there at {ref[:12]}, but git cannot read it. " + done.stderr.decode(errors="replace").strip())
    return None if done.returncode else done.stdout


def holders(root, head, wanted):
    """{digest: files at the head that hold it as a whole string}, pages left out"""
    if len(wanted) > MANY:       # git slows down with every fixed string: one pass for all digests is then faster
        patterns = ["-E", "-e", "[0-9a-f]{40}([0-9a-f]{24})?"]
    else:
        patterns = ["-F", *(a for digest in wanted for a in ("-e", digest))]
    where = [head] if head else []
    out = git(root, "grep", "-Iowz", "--full-name", *patterns, *where, "--", ":(top)", ":(top,exclude)*.md")
    found = {}
    for line in out.decode(errors="surrogateescape").split("\n"):
        if "\0" in line:
            path, digest = line.split("\0")[:2]
            if digest in wanted:
                found.setdefault(digest, set()).add(path[len(head) + 1:] if head else path)
    # a plan can be the list itself: rows "digest  name" that the program reads
    rows = "[0-9a-f]{64}" if len(wanted) > MANY else "(" + "|".join(sorted(wanted)) + ")"
    out = git(root, "grep", "-Ioz", "--full-name", "-E", "-e", f"^{rows}  ", *where, "--", ":(top,glob)**/*.md")
    for line in out.decode(errors="surrogateescape").split("\n"):
        if "\0" in line:
            path, digest = line.split("\0")[:2]
            if digest[:64] in wanted:
                found.setdefault(digest[:64], set()).add(path[len(head) + 1:] if head else path)
    return found


def readers(root, head, listed):
    """Programs of the same folder in which the name of this file stands"""
    p = PurePosixPath(listed)
    folder = "" if str(p.parent) == "." else f"{p.parent}/"
    globs = [f":(top,glob){folder}*{suffix}" for suffix in PROGRAMS]
    where = [head] if head else []
    out = git(root, "grep", "-IlFz", "--full-name", "-e", p.name, *where, "--", *globs)
    return sorted(n[len(head) + 1:] if head else n for n in names(out))


def pinners(root, base, head=None, paths=()):
    """[(file, changed, deleted or unchanged, base SHA-256, {group: [holders]}, own, other)]"""
    diffed = bool(base)
    if base:
        base = git(root, "merge-base", base, head or "HEAD").decode().strip()
        diff = ["diff", "--name-only", "--no-renames", "--diff-filter=a", "-z", base, *([head] if head else []), "--", *paths]
        changed = names(git(root, *diff))
    else:
        base, changed = "HEAD", list(paths)
    files = {}
    for path in changed:
        old = read(root, base, path)
        if old is None:
            if not paths:
                continue
            raise SystemExit(f"{path}: not a file at the base")
        sha = hashlib.sha256(old).hexdigest()
        blob = hashlib.sha1(b"blob %d\0" % len(old) + old).hexdigest()
        new = read(root, head, path)
        if diffed and new == old:       # only its time stamp or its mode differs
            continue
        files[path] = (sha, blob, "deleted" if new is None else "changed" if new != old else "unchanged")
    if not files:
        return []
    found = holders(root, head, {d for sha, blob, _ in files.values() for d in (sha, blob)})
    published = dict(re.findall(r'"([0-9a-f]{64})": \("([^"]+)"', (read(root, head, HELPER) or b"").decode(errors="replace")))
    named, texts = {}, {}

    def mentions(program):
        if program not in texts:
            texts[program] = read(root, head, program) or b""
        return b"as_published" in texts[program]

    result = []
    for path, (sha, blob, status) in files.items():
        folder = str(PurePosixPath(path).parent)
        groups = {PINS: [], "as_published, needs a row in PUBLISHED": [], "safe (as_published)": [],
                  "git blob id (safe if it reads the file from history)": []}
        own = other = 0
        held = found.get(sha, set()) | found.get(blob, set())
        beside = {str(PurePosixPath(h).parent) for h in held if h.endswith(PROGRAMS)}
        for holder in sorted(held):
            if holder in (path, HELPER):
                continue
            if str(PurePosixPath(holder).parent) == folder and folder not in SHARED:
                own += 1
                continue
            if holder.endswith(PROGRAMS):
                line, programs = holder, [holder]
            else:
                name = PurePosixPath(holder).name
                if name == "README.md" or name == "results.json" and str(PurePosixPath(holder).parent) in beside:
                    other += 1                  # a page for readers, or the output of a program that is listed
                    continue
                if holder not in named:
                    named[holder] = readers(root, head, holder)
                programs = named[holder]
                if not programs and not holder.endswith((".sha256", "SHA256SUMS")):
                    other += 1
                    continue
                line = holder + (", named in " + ", ".join(PurePosixPath(p).name for p in programs) if programs else "")
            if holder not in found.get(sha, set()):
                group = "git blob id (safe if it reads the file from history)"
            elif not any(mentions(p) for p in programs):
                group = PINS
            elif published.get(sha) == path:
                group = "safe (as_published)"
            else:
                group = "as_published, needs a row in PUBLISHED"
            groups[group].append(line)
        result.append((path, status, sha, groups, own, other))
    return result


def by_folder(lines):
    """One line for each study folder: how many holders, and their names unless there are many"""
    folders = {}
    for line in lines:
        holder, _, programs = line.partition(", named in ")
        folder, _, name = holder.rpartition("/")
        folders.setdefault(folder or ".", []).append(name + (f" (named in {programs})" if programs else ""))
    return [f"{folder}/  {len(held)}" + (": " + ", ".join(held) if len(held) <= 4 else " files") for folder, held in folders.items()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("paths", nargs="*", help="files, from the current folder")
    parser.add_argument("--base", help="take the files changed since this branch left REF")
    parser.add_argument("--head", help="a commit to look at instead of the working tree; needs --base")
    args = parser.parse_args(argv)
    if not args.paths and not args.base:
        parser.error("name files or give --base")
    if args.head and not args.base:
        parser.error("--head needs --base")
    root = git(".", "rev-parse", "--show-toplevel").decode().strip()
    top = os.path.realpath(root)
    full = [os.path.abspath(p) for p in args.paths]
    paths = [os.path.relpath(os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)), top) for p in full]
    listed = 0
    for path, status, sha, groups, own, other in pinners(root, args.base, args.head, paths):
        if not any(groups.values()):
            continue
        listed += 1
        print(f"{path}  (base {sha[:12]}, {status})")
        for group, lines in groups.items():
            if lines:
                print(f"  {'pin it' if status == 'unchanged' and group == PINS else group}: {len(lines)}")
                for line in by_folder(lines):
                    print(f"    {line}")
        if own or other:
            print(f"  not listed: {own} in its own folder, {other} other records")
    if not listed:
        print("No program or list elsewhere holds the base digest of these files.")
    print("Not seen: shortened digests, digests built while a program runs, programs that only import one that pins.")


if __name__ == "__main__":
    main()
