#!/usr/bin/env python3
"""Does git show each study's plan before its result? Standard library and git only.

python3 -I experiments/plan-order/order.py --base SHA --pilot | --score [--out rows.csv]
Reads history only. Runs no program of the studies.
"""
import argparse, collections, csv, pathlib, random, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUTCOME = re.compile(r"(output|result|score|verdict)", re.I)
BEFORE = re.compile(r"(design|sample|count|power|inventory|sensitiv|simul|synthetic|plant|null|eligib|input)", re.I)
CLAIM = re.compile(r"\bplan\b[^.\n|]{0,80}\b(before|first|frozen|public|committed|pushed)\b"
                   r"|\b(frozen|planned|pre-?registered|committed|fixed)\b[^.\n|]{0,40}\bbefore\b", re.I)


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True,
                          errors="replace", check=True).stdout


def is_plan(p):
    return p.endswith(".md") and p.startswith("experiments/") and "plan" in p.split("/", 1)[1].lower()


def is_outcome(p):
    n = p.rsplit("/", 1)[-1]
    if not p.startswith("experiments/") or is_plan(p) or n == "README.md" or BEFORE.search(n):
        return False
    if n.endswith((".py", ".sh", ".c", ".R", ".r", ".sha256", ".js")):
        return False
    return n.endswith((".txt", ".log")) and "requirements" not in n or bool(OUTCOME.search(n))


class History:
    def __init__(self, base):
        self.base = base
        self.parents, self.pos, self.meta = {}, {}, {}
        for i, l in enumerate(git("log", "--reverse", "--topo-order", "--format=%H|%P|%at|%an", base).splitlines()):
            h, p, t, n = l.split("|", 3)
            self.parents[h], self.pos[h], self.meta[h] = p.split(), i, (int(t), n)
        self.first = {}      # path -> first commit that adds it (rename carries the older birth over)
        c = None
        for l in git("log", "--reverse", "--topo-order", "-M60%", "--diff-filter=AR", "--name-status",
                     "--format=@%H", base).splitlines():
            if l.startswith("@") and len(l) == 41:
                c = l[1:]
            elif l:
                f = l.split("\t")
                if f[0] == "A":
                    self.first.setdefault(f[1], c)
                elif f[0].startswith("R"):
                    self.first.setdefault(f[2], self.first.get(f[1], c))
        self.entry = {}      # path -> commit of main's first-parent line that brings it in
        self.brought = collections.defaultdict(set)
        for l in git("log", "--reverse", "--first-parent", "-m", "-M60%", "--diff-filter=AR", "--name-status",
                     "--format=@%H", base).splitlines():
            if l.startswith("@") and len(l) == 41:
                c = l[1:]
            elif l:
                f = l.split("\t")
                if f[0] == "A":
                    self.entry.setdefault(f[1], c)
                    self.brought[c].add(f[1])
                else:
                    self.entry.setdefault(f[2], self.entry.get(f[1], c))

    def before(self, a, b):
        """a is a strict ancestor of b"""
        if a == b:
            return False
        stop, seen, todo = self.pos[a], {b}, [b]
        while todo:
            for p in self.parents[todo.pop()]:
                if p == a:
                    return True
                if p in self.pos and p not in seen and self.pos[p] > stop:
                    seen.add(p); todo.append(p)
        return False


def birth(h, path):
    """A few files were added inside a merge commit, which the main pass does not list."""
    if path not in h.first:
        c = git("log", "--topo-order", "--full-history", "--format=%H", h.base, "--", path).split()
        if c:
            h.first[path] = c[-1]
    return path in h.first


def later(h, plan, after):
    """Edits of the plan after the first outcome file: how many, and removed lines that hold a number."""
    n = cut = 0
    for c in git("log", "--format=%H", h.base, "--", plan).split():
        if c in h.pos and h.before(after, c):
            n += 1
            d = git("show", "--format=", "--unified=0", "--word-diff=none", c, "--", plan).splitlines()
            cut += sum(bool(re.search(r"\d", l)) for l in d if l.startswith("-") and not l.startswith("---"))
    return n, cut


def study(h, page):
    text = git("show", f"{h.base}:{page}")
    row = dict(page=page, folder=page.split("/")[1], author="", claims=int(bool(CLAIM.search(text))),
               order="", minutes="", plan="", plan_commit="", outcome="", outcome_commit="",
               later_edits="", cut_lines="")
    if not birth(h, page) or page not in h.entry:
        return {**row, "order": "no history"}
    row["author"] = h.meta[h.first[page]][1]
    came = h.brought[h.entry[page]]
    named = [p for p in came if is_plan(p) and birth(h, p)]
    linked = [p for p in named if p.split("experiments/", 1)[1] in text]
    plans = linked or named
    if not plans:
        return {**row, "order": "no plan file"}
    plan = min(plans, key=lambda p: (h.pos[h.first[p]], p))
    stem = plan.rsplit("/", 1)[0] if plan.count("/") > 1 else None
    outs = [page] + [p for p in came if is_outcome(p) and (stem is None or p.startswith(stem + "/")) and birth(h, p)]
    out = min(outs, key=lambda p: (h.pos[h.first[p]], p != page, p))
    a, b = h.first[plan], h.first[out]
    if a == b:
        o = "same commit"
    elif all(h.before(a, h.first[p]) for p in outs):
        o = "plan first"
    else:
        o = "outcome file first"
    return {**row, "order": o, "minutes": round((h.meta[b][0] - h.meta[a][0]) / 60, 1), "plan": plan,
            "plan_commit": a[:12], "outcome": out, "outcome_commit": b[:12],
            **dict(zip(("later_edits", "cut_lines"), later(h, plan, b)))}


def listed():
    rows = csv.DictReader(open(ROOT / "experiments/listener-summary/pages.csv", encoding="utf-8"))
    return {r["page"]: r["in_scope"] for r in rows}


def pages(h, pilot):
    now = set(git("ls-tree", "-r", "--name-only", h.base, "theories", "discoveries").splitlines())
    known = listed()
    if pilot:
        rest = sorted(p for p in now if p.startswith(("theories/current/", "theories/failed/"))
                      and p.endswith(".md") and p not in known and not p.endswith("README.md"))
        return sorted(random.Random(20261225).sample(rest, 40))
    return sorted(p for p, s in known.items() if s != "no" and p in now)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.pilot == a.score:
        sys.exit("choose --pilot or --score")
    h = History(git("rev-parse", a.base).strip())
    rows = [study(h, p) for p in pages(h, a.pilot)]
    w = csv.DictWriter(open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout, rows[0].keys(),
                       lineterminator="\n")
    w.writeheader(); w.writerows(rows)
