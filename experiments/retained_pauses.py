"""Transfer the #925 timing models to complete and truncated S04 recording windows."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest, sha256
from math import log
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
PIN = "a226c75b5f9a4f3eadc7c146c311fc8bccbcd9b3e7e9a45304f329b021316491"
HZ = 60000
STEP = HZ//4
LIMIT = 30*HZ
NAMES = ("M0", "M1", "Start", "Prefix", "Click")


def stabilize(h, x, y, original):
    """Add half a positive and half a negative at the first training intercept only."""
    from scipy.special import expit

    w, mu, sd = original
    design = np.column_stack([h, (x-mu)/sd])
    z = np.vstack([design, np.eye(1, design.shape[1])])
    target = np.r_[y, .5]
    penalty = np.ones(len(w))
    penalty[:6] = 0
    beta = w.copy()
    beta[0] = log(.5/(h[:, 0].sum()+.5))
    for _ in range(40):
        p = expit(z @ beta)
        grad = z.T @ (p-target) + penalty*beta
        if max(abs(grad)) < 1e-8:
            return beta, mu, sd
        curvature = z.T @ ((p*(1-p))[:, None]*z) + np.diag(penalty)
        beta -= np.linalg.solve(curvature, grad)
    raise ValueError("Half-count fit did not converge")


def train(args):
    code = args.prefix.read_bytes()
    if sha256(code).hexdigest() != PIN:
        raise ValueError("Expected #925 at 6ed3088f")
    module = {"__name__": "clicks_so_far"}
    exec(compile(code, "clicks_so_far.py", "exec"), module)
    prior = SimpleNamespace(**module)
    base = prior.parent(args.omnibus)
    rows = prior.read(base, args.csv)
    gaps, recs = prior.opportunities(base, rows, "all", True)
    h, bf, y, _ = base.assemble(gaps)
    if (len(gaps), len(y)) != (991, 17417):
        raise ValueError("Training risk set changed")
    x, _ = prior.designs(base, recs, gaps, bf)
    fits = {name: base.fit(h, x[name], y) for name in NAMES}
    if not args.check:
        return {"original": fits}
    print("development exposure events", h.sum(0), h.T @ y)
    later = prior.opportunities(base, rows, "all", False)[0]
    lh, _, ly, _ = base.assemble(later)
    print("reuse exposure events", lh.sum(0), lh.T @ ly)
    finite = {k: stabilize(h, x[k], y, fits[k]) for k in NAMES}
    for k in NAMES:
        print("early intercept original half-count", k, fits[k][0][0], finite[k][0][0])
    return {"original": fits, "half-count": finite}


def pins(filename):
    return {name: h for h, name in (s.split() for s in (HERE/filename).read_text().splitlines())
            if name.startswith("S04/")}


@dataclass
class Row:
    line: int
    wearer: bool
    marks: np.ndarray

    @property
    def start(self):
        return int(self.marks[0])

    @property
    def end(self):
        return int(self.marks[-1])


def load(root):
    books, audio = pins("inputs.sha256"), pins("may-audio.sha256")
    for name, digest in {**books, **audio}.items():
        with (root / name).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)
    clips = {}
    for name in sorted(books):
        sheet = xlrd.open_workbook(str(root / name)).sheet_by_index(0)
        key = Path(name).stem
        if set(sheet.col_values(1)[1:]) - {0, 1} or key in ("sw140b_Coda_27", "sw143a_Coda_8"):
            print("skip sheet", key, sheet.nrows-1)
            continue
        info = sf.info(str(root / name.replace(".xls", ".flac")))
        if info.samplerate != HZ:
            raise ValueError(key)
        rows = []
        for i in range(1, sheet.nrows):
            marks = np.array([round(x*HZ) for x in sheet.row_values(i)[4:] if x != ""])
            if not len(marks) or marks[0] < 0 or marks[-1] >= info.frames or np.any(np.diff(marks) <= 0):
                raise ValueError((key, i+1))
            rows.append(Row(i+1, sheet.cell_value(i, 1) == 1, marks))
        clips[key] = (info.frames, sorted(rows, key=lambda r: (r.start, r.line)))
    all_rows = [r for _, rows in clips.values() for r in rows]
    if (len(clips), len(all_rows), sum(r.wearer for r in all_rows)) != (17, 399, 228):
        raise ValueError("Expected the #794 May files")
    return clips


def age_bins(age, edges):
    return np.column_stack([(age >= lo*HZ) & (age < hi*HZ) for lo, hi in zip(edges, edges[1:])])


def other(t, a, frames, offset):
    # Circular shifts move the onset, keeping the entire series together.
    # All lookups exclude marks exactly at the prediction time.
    s = np.array([(r.start+offset) % frames for r in a], dtype=int)
    ordered = np.sort(s)
    n = np.searchsorted(ordered, t) - np.searchsorted(ordered, t-LIMIT)
    slow = np.column_stack([np.log1p(n), n == 0])
    far = -1000*HZ
    latest = np.r_[ordered, far][np.searchsorted(ordered, t)-1]
    click = np.full(len(t), far)
    end = np.full(len(t), far)
    for r, start in zip(a, s):
        marks = r.marks-r.start+start
        last = np.r_[marks, far][np.searchsorted(marks, t)-1]
        click = np.maximum(click, last)
        end = np.maximum(end, np.where(t-last >= STEP, last, far))
    ages = [0, .25, 1, 2, 4, 8]
    return {"Start": age_bins(t-latest, ages),
            "Prefix": np.column_stack([t-click < STEP, age_bins(t-end, [0, 1, 2, 4, 8])]),
            "Click": age_bins(t-click, ages)}, slow


@dataclass
class PathScore:
    file: str
    line: int
    right: int
    event: bool
    bins: int
    beyond: bool
    bits: np.ndarray
    hit: np.ndarray
    early: float

    @property
    def day(self):
        return self.file[2:5]


def evaluate(key, clip, fits, horizon, partial, offset=0, null=False):
    frames, rows = clip
    a = [r for r in rows if not r.wearer]
    b = [r for r in rows if r.wearer]
    starts = np.array([r.start for r in b])
    tail = max(r.end for r in rows)
    keys, clocks, history, elapsed, hits = [], [], [], [], []
    exclusions = Counter()
    for j, p in enumerate(b):
        nxt = b[j+1].start if j+1 < len(b) else None
        if nxt is not None and nxt <= p.end:
            exclusions["overlap"] += 1
            continue
        right = min(horizon*4, (frames-p.end)//STEP)
        if not right or (not partial and right < horizon*4):
            exclusions["edge"] += 1
            continue
        # Define the recording bound before using the event for stopping.
        event = nxt is not None and nxt < p.end+right*STEP
        count = (nxt-p.end)//STEP+1 if event else right
        u = np.arange(count)*STEP
        t = p.end+u
        prev = p.start-b[j-1].end if j else 0
        ok = 0 < prev <= LIMIT
        rate = np.searchsorted(starts, t)-np.searchsorted(starts, t-60*HZ)
        own = [log(len(p.marks)), log(max((p.end-p.start)/HZ, .001)),
               log(prev/HZ) if ok else 0., float(not ok)]
        history.append(np.column_stack([np.tile(own, (count, 1)), np.log1p(rate)]))
        y = np.zeros(count)
        y[-1] = event
        keys.append((p.line, right, event, count, p.end+right*STEP > tail))
        clocks.append(t)
        elapsed.append(u)
        hits.append(y)
    if not keys:
        return [], exclusions
    bf = np.vstack(history)
    y = np.concatenate(hits)
    hazard = age_bins(np.concatenate(elapsed), [0, .5, 1, 2, 4, 8, 1e9])
    fine, slow = other(np.concatenate(clocks), a, frames, offset)
    base = np.column_stack([bf, slow])
    x = {"M0": bf, "M1": base, **{m: np.column_stack([base, z]) for m, z in fine.items()}}
    names = ("Start", "Prefix") if null else NAMES
    scores = []
    for m in names:
        w, mu, sd = fits[m]
        eta = hazard @ w[:6] + ((x[m]-mu)/sd) @ w[6:]
        scores.append((y*eta-np.logaddexp(0, eta))/log(2))
    bits = np.column_stack(scores)
    paths, i = [], 0
    for line, right, event, count, beyond in keys:
        seg = bits[i:i+count]
        early = 0 if null else (seg[:2, 2]-seg[:2, 3]).sum()
        paths.append(PathScore(key, line, right, event, count, beyond, seg.sum(0), seg[-1]*event, early))
        i += count
    return paths, exclusions


def score(rows):
    return np.mean([r.bits for r in rows], axis=0)


def show(label, rows):
    if not rows:
        print(label, "empty")
        return
    v = score(rows)
    bins = sum(r.bins for r in rows)
    diff = v[2]-v[3]
    e = np.mean([r.hit[2]-r.hit[3] for r in rows])
    print(label, len(rows), "hits", sum(r.event for r in rows), "bins", bins,
          "beyond", sum(r.beyond for r in rows), "Start minus M0 M1 Prefix Click",
          *(f"{v[2]-v[j]:+.6f}" for j in (0, 1, 3, 4)),
          "per1000", round(diff*1000*len(rows)/bins, 6), "event wait", round(e, 6), round(diff-e, 6))


def unsupported(label, rows):
    early = sum(r.early for r in rows)
    hit = sum(r.hit[2]-r.hit[3] for r in rows if r.bins <= 2)
    late = sum(r.bits[2]-r.bits[3] for r in rows)-early
    print("early-hit early-wait tied", label, *(round(v/len(rows), 8) for v in (hit, early-hit, late)))


def describe(label, paths, details, check):
    print("panel", label)
    days = []
    for d in ("140", "143"):
        rows = [r for r in paths if r.day == d]
        yes, no = ([r for r in rows if r.event == flag] for flag in (True, False))
        show(d, rows)
        show("returns", yes)
        show("no-mark", no)
        print("unmarked files", sorted({r.file for r in no}), "full-denominator contributions",
              *(round(sum(r.bits[2]-r.bits[3] for r in g)/len(rows), 6) for g in (yes, no)))
        days.append(score(rows))
        if check:
            for group, subset in zip(("all", "returns", "no-mark"), (rows, yes, no)):
                if subset:
                    unsupported(group, subset)
        for file in sorted({r.file for r in rows}):
            v = score([r for r in rows if r.file != file])
            print("omit", file, round(v[2]-v[3], 6))
        if details:
            for r in sorted(rows, key=lambda r: r.bits[2]-r.bits[3]):
                print("anchor", r.file, r.line, r.right, int(r.event), r.bins, int(r.beyond),
                      *(f"{v:.8f}" for v in r.bits))
    means = np.mean(days, axis=0)
    print("equal-day mean LL", *NAMES, *(f"{v:.8f}" for v in means))
    return means[2]-means[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("folder", "csv", "omnibus", "prefix"):
        parser.add_argument(option, type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--nulls", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    models, clips = train(args), load(args.folder)
    if args.check:
        for key, (_, rows) in sorted(clips.items()):
            b = [r for r in rows if r.wearer]
            for j, (r, q) in enumerate(zip(b, b[1:])):
                if 0 < q.start-r.end < HZ//2:
                    print("early", key, r.line, q.line, "counts", len(r.marks), len(q.marks),
                          "gap samples", q.start-r.end,
                          "previous", r.start-b[j-1].end if j else None,
                          "following", b[j+2].start-q.end if j+2 < len(b) else None)
                if q.start-r.end >= LIMIT and r.end+LIMIT <= clips[key][0]:
                    print("late", key, r.line, q.line, "gap samples", q.start-r.end)
    for name, fits in models.items():
        print("fit", name)
        run(clips, fits, args)


def run(clips, fits, args):
    for horizon, partial in ((30, False), (8, False), (30, True)):
        paths, exclusions = [], defaultdict(Counter)
        for key, clip in sorted(clips.items()):
            rows, skipped = evaluate(key, clip, fits, horizon, partial)
            paths.extend(rows)
            exclusions[key[2:5]].update(skipped)
        print("excluded", dict(exclusions))
        gain = describe("partial" if partial else horizon, paths, args.details, args.check)
        if partial:
            short = [r for r in paths if r.right < 120]
            show("truncated only", short)
            for day in ("140", "143"):
                show("truncated " + day, [r for r in short if r.day == day])
        if horizon == 30 and not partial:
            observed = gain
            describe("omit a15/a16", [r for r in paths if r.file not in
                                      ("sw140a_Coda_15", "sw140a_Coda_16")], False, args.check)
    if args.nulls:
        rng = np.random.default_rng(92537)
        nulls = []
        for k in range(199):
            groups = defaultdict(list)
            for key, clip in sorted(clips.items()):
                shift = round(rng.uniform(.25, .75)*clip[0])
                rows, _ = evaluate(key, clip, fits, 30, False, shift, True)
                groups[key[2:5]].extend(rows)
            a, b = np.mean([score(g) for g in groups.values()], axis=0)
            nulls.append(a-b)
            if args.details:
                print("shift", k+1, f"{a-b:+.9f}")
        print("observed q95 matches", observed, np.quantile(nulls, .95), sum(v >= observed for v in nulls))


if __name__ == "__main__":
    main()
