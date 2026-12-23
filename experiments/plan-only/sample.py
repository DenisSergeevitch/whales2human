"""Draw one frozen plan per contributor from the repository history.

Usage: python3 -I experiments/plan-only/sample.py [COMMIT]
Run from the root of a full clone. Standard library only.

The owner is the handle named most often in log rows that link the page. Review
showed that this is wrong for ranks 12, 13, 17, 53 and 64. The draw is kept as
frozen. See "One contributor counted twice" in README.md.
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

PIN = "e44246b3dc9b0555da21ab4e4fc82c95be4fc406"
PAGES = ("theories/failed", "theories/current", "discoveries")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def plans_committed_alone(pin):
    """Plan files whose first commit has no program, finding, failed theory or log row."""
    plans = [f for f in git("ls-tree", "-r", "--name-only", pin, "experiments").splitlines()
             if re.search(r"plan[^/]*\.md$", f)]
    history = git("log", "--no-renames", "--diff-filter=A", "--name-only", "--format=@%H",
                  pin, "--", "experiments")
    first, commit = {}, None
    for line in history.splitlines():
        if line.startswith("@"):
            commit = line[1:]
        elif line:
            first[line] = commit
    for plan in plans:
        if plan not in first:
            continue
        files = git("show", "--no-renames", "--name-only", "--format=", first[plan]).split()
        results = [f for f in files if f.endswith(".py")
                   or f in ("LOG.md", "DISCOVERY_REVIEWS.md")
                   or (f.startswith(("theories/failed", "discoveries")) and "README" not in f)]
        if not results:
            yield plan, first[plan]


def links_and_owners(pin):
    pages = [f for f in git("ls-tree", "-r", "--name-only", pin, *PAGES).splitlines()
             if f.endswith(".md") and "README" not in f]
    links = collections.defaultdict(set)
    for page in pages:
        for target in re.findall(r"\]\(([^)#\s]+)", git("show", f"{pin}:{page}")):
            if "plan" in target and not target.startswith("http"):
                links[os.path.normpath(os.path.join(os.path.dirname(page), target))].add(page)
    owners = collections.defaultdict(collections.Counter)
    for row in git("show", f"{pin}:LOG.md").splitlines():
        handles = re.findall(r"@([A-Za-z0-9-]+)", row) if row.startswith("|") else []
        if handles:
            for page in re.findall(r"\]\(((?:theories|discoveries)/[^)#\s]+)", row):
                owners[page][handles[0]] += 1
    return links, owners


def first_commit_of_page(pin, page):
    name = os.path.basename(page)
    paths = [f"{folder}/{name}" for folder in PAGES]
    added = git("log", "--no-renames", "--diff-filter=A", "--format=%H", "--topo-order",
                pin, "--", *paths).split()
    return added[-1] if added else None


def main():
    pin = sys.argv[1] if len(sys.argv) > 1 else PIN
    links, owners = links_and_owners(pin)
    frame, alone = [], 0
    for plan, commit in plans_committed_alone(pin):
        alone += 1
        pages = links.get(plan, ())
        if len(pages) == 1 and owners[min(pages)]:
            page = min(pages)
            key = hashlib.sha256(f"{pin}\n{plan}".encode()).hexdigest()
            frame.append((key, owners[page].most_common(1)[0][0], plan, page, commit))
    print(f"{alone} plans committed alone, {len(frame)} linked from one page with an owner",
          file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["rank", "owner", "plan", "page", "plan_commit", "page_commit"])
    seen = {"sgordeychuk"}
    for _, owner, plan, page, commit in sorted(frame):
        added = None if owner in seen else first_commit_of_page(pin, page)
        if not added or added == commit or subprocess.run(
                ["git", "merge-base", "--is-ancestor", commit, added]).returncode:
            continue
        seen.add(owner)
        out.writerow([len(seen) - 1, owner, plan, page, commit[:10], added[:10]])


if __name__ == "__main__":
    main()
