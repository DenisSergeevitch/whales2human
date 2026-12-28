"""Verify the observed reference, reproduce historical trials, then run locked variants."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"recurring-tracks")]
from records import load, send
from score import estimate, screen, wilson, test

SEED = 20261223
TRIALS = 24
EXPECTED = [(71, 451, -.0087, .629), (74, 433, .0064, .723),
            (70, 448, -.0108, .552), (76, 437, .0085, .645),
            (140, 742, -.0051, .681), (20, 116, .0072, .838)]


def dump(dest, obj):
    with dest.open("x") as fh:
        json.dump(obj, fh, indent=1, allow_nan=False)
        fh.write("\n")


def table(dest, rows):
    with dest.open("x", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def shift(rng):
    return rng.uniform(60, 600)*rng.choice([-1, 1])


def references(size):
    data = np.empty((999, size), dtype="<f8")
    for j in range(999):
        rng = np.random.default_rng((SEED, j))
        for r in range(size):
            data[j, r] = shift(rng)
    return data.T.copy()


def save(dest, a):
    with dest.open("xb") as f:
        f.write(a.astype("<i4", copy=False).tobytes())


def counts(dest, groups):
    return np.fromfile(dest, dtype="<i4").reshape(-1, 1000, groups, 4)


class Counter:
    def __init__(self, root, program):
        self.data, _ = load(root)
        names = [q[0] for q in self.data]
        assert names == sorted(names[:4])+sorted(names[4:])
        self.groups = sorted({q[1] for q in self.data})
        self.n = len(self.groups)
        self.refs = references(len(names))
        self.job = subprocess.Popen([str(program.resolve())], stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE)
        send(self.job.stdin, self.data)
        self.job.stdin.write(self.refs.tobytes())
        self.job.stdin.flush()

    def command(self, code):
        self.job.stdin.write(struct.pack("<i", code))
        self.job.stdin.flush()

    def read(self, n):
        raw = self.job.stdout.read(n)
        if len(raw) != n:
            raise EOFError(f"expected {n} bytes, got {len(raw)}")
        return raw

    def receive(self, *shape):
        return np.frombuffer(self.read(4*int(np.prod(shape))), dtype="<i4").reshape(*shape)

    def close(self):
        if self.job.poll() is None:
            self.command(0)
        assert self.job.wait() == 0

    def gate(self, folder):
        self.command(1)
        q = self.receive(6, 1000, self.n, 4)
        save(folder/"observed.i32", q)
        items = [estimate(panel) for panel in q]
        dump(folder/"observed.json", {"groups": self.groups, "scores": items,
                                     "moves_sha256": sha256(self.refs.tobytes()).hexdigest()})
        check_gate(q)
        return q

    def trial(self, k, full):
        rng = np.random.default_rng((SEED, 99, k))
        rows, placements = [], []
        self.command(3 if full else 2)
        for name, group, _, _ in self.data:
            move = shift(rng)
            self.job.stdin.write(struct.pack("<d", move))
            self.job.stdin.flush()
            n, = struct.unpack("<i", self.read(4))
            assert 0 <= n < 1000000
            ends = self.read(16*n)
            for row, first, end in struct.iter_unpack("<iid", ends):
                if rng.random() < .2:
                    l = end+rng.uniform(.3, 2.)
                    h = l+rng.uniform(4.5, 8.)
                    rows.append(dict(trial=k, table=name, row=row, first=first, left=l, right=h))
                else:
                    l, h = -1., -1.
                self.job.stdin.write(struct.pack("<dd", l, h))
            self.job.stdin.flush()
            placements.append(dict(trial=k, table=name, shift=float(move), eligible=n))
        info = self.receive(4)
        assert info[0] == sum(p["eligible"] for p in placements) and info[1] == len(rows)
        cube = self.receive(11, 1000, self.n, 4) if full else self.receive(self.n, 4)
        return rows, placements, info, cube


def check_gate(q):
    assert len(q) == len(EXPECTED)
    for k, (cube, target) in enumerate(zip(q, EXPECTED)):
        m = estimate(cube)
        key = (m["y"], m["n"], round(m["x"], 4), m["p"])
        assert key == target, (k, key, target)


def with_ref(obs, ref):
    return np.concatenate([obs[None], ref[1:]])


def historical(folder, base):
    rows = []
    for k in range(TRIALS):
        path = folder/f"old{k:02d}.i32"
        q = np.fromfile(path, dtype="<i4").reshape(base.shape[2], 4)
        rows.append(dict(trial=k, **estimate(with_ref(q, base[0]))))
    xs = np.array([m["x"] for m in rows])
    got = (round(float(xs.mean()), 3), round(float(xs.std()), 3),
           sum(m["pos"] for m in rows), sum(m["interval"] for m in rows))
    assert got == (.101, .016, 24, 19), got
    return rows


def check(folder):
    groups = json.loads((folder/"observed.json").read_text())["groups"]
    base = counts(folder/"observed.i32", len(groups))
    check_gate(base)
    old = historical(folder, base)
    return groups, base, old


def restore(root, program, folder):
    folder.mkdir()
    counter = Counter(root, program)
    base = counter.gate(folder)
    print("All six observed checks passed", flush=True)
    selected, placements, edits = [], [], []
    for k in range(TRIALS):
        cuts, d, info, cube = counter.trial(k, False)
        save(folder/f"old{k:02d}.i32", cube)
        selected.extend(cuts)
        placements.extend(d)
        edits.append(info)
    counter.close()
    table(folder/"chosen.tsv", selected)
    table(folder/"moves.tsv", placements)
    save(folder/"edits.i32", np.stack(edits))
    old = historical(folder, base)
    table(folder/"published.tsv", old)
    print("Printed calibration reproduced, including the interval count", flush=True)


def run_batch(root, program, folder, start, end):
    labels, base, _ = check(folder)
    counter = Counter(root, program)
    assert labels == counter.groups and 0 <= start < end <= TRIALS
    assert sha256(counter.refs.tobytes()).hexdigest() == json.loads(
        (folder/"observed.json").read_text())["moves_sha256"]
    edits = np.fromfile(folder/"edits.i32", dtype="<i4").reshape(TRIALS, 4)
    def expected(f):
        with (folder/f).open() as stream:
            return list(csv.DictReader(stream, delimiter="\t"))
    rows, locations = expected("chosen.tsv"), expected("moves.tsv")
    for k in range(start, end):
        dest = folder/f"trial{k:02d}.i32"
        assert not dest.exists()
        cuts, d, info, q = counter.trial(k, True)
        for got, all_rows in [(cuts, rows), (d, locations)]:
            assert [{f:str(v) for f, v in x.items()} for x in got] == [
                x for x in all_rows if int(x["trial"]) == k]
        assert np.array_equal(info, edits[k])
        assert q[0, 0].tobytes() == (folder/f"old{k:02d}.i32").read_bytes()
        assert np.array_equal(q[1, 0], q[2, 0]) and np.array_equal(q[1, 0], q[3, 0])
        assert np.array_equal(q[3:7], q[7:]) or info[3] > info[2]
        save(dest, q)
        print(k, sha256(dest.read_bytes()).hexdigest(), flush=True)
    counter.close()


def result_docs(folder):
    labels, base, hist = check(folder)
    target = estimate(base[2])["x"]
    groups = len(labels)
    edits = np.fromfile(folder/"edits.i32", dtype="<i4").reshape(TRIALS, 4)
    results, decisions, raw, deleted = [], [], [], []
    active = set()
    for k in range(TRIALS):
        q = counts(folder/f"trial{k:02d}.i32", groups)
        assert q.shape == (11, 1000, groups, 4)
        assert q[0, 0].tobytes() == (folder/f"old{k:02d}.i32").read_bytes()
        panels = dict(published=with_ref(q[0, 0], base[0]),
                      corrected=with_ref(q[1, 0], base[2]),
                      original_rebuilt=q[0], rebuilt=q[1], recentered=q[2],
                      clipped=q[3], complete=q[7])
        for key, panel in panels.items():
            results.append(dict(trial=k, arm=key, **estimate(panel)))
        active.update(np.nonzero(q[7, 0, :, 2])[0])
        for start, arm in [(3, "clipped"), (7, "complete")]:
            detail = screen(q[start:start+4])
            raw.append(dict(trial=k, arm=arm, **detail))
            flags = {key:val for key,val in detail.items() if isinstance(val, bool)}
            assert len(flags) == 6
            decisions.append(dict(trial=k, arm=arm, eligible=int(edits[k, 0]),
                                  drawn=int(edits[k, 1]), removed=int(edits[k, 2+(start==7)]),
                                  **flags))
    for k in range(TRIALS):
        q = counts(folder/f"trial{k:02d}.i32", groups)[7:11]
        for g in sorted(active):
            z = screen(np.delete(q, g, axis=2))
            deleted.append(dict(trial=k, omit=labels[g], x=z["main"]["x"],
                                passed=z["passed"], both=z["main"]["both"]))
    def passed(arm):
        if arm.endswith("_controls"):
            return [r["passed"] for r in decisions if r["arm"]==arm[:-9]]
        return [r["both"] for r in results if r["arm"]==arm]
    def paired(a, b):
        x, y = passed(a), passed(b)
        assert len(x)==len(y)==TRIALS
        return dict(left=a, right=b, both=sum(i and j for i, j in zip(x,y)),
                    lost=[k for k,(i,j) in enumerate(zip(x,y)) if i and not j],
                    added=[k for k,(i,j) in enumerate(zip(x,y)) if j and not i])
    report = {}
    arms = list(dict.fromkeys(r["arm"] for r in results))
    for arm in arms:
        rows = [r for r in results if r["arm"] == arm]
        x = np.array([r["x"] for r in rows])
        entry = dict(mean=float(x.mean()), sd=float(x.std()), minimum=float(x.min()),
                     maximum=float(x.max()), le_observed=int(np.sum(x <= target)),
                     pos=sum(r["pos"] for r in rows), interval=sum(r["interval"] for r in rows),
                     both=sum(passed(arm)), pairs=sum(r["n"] for r in rows),
                     mean_base=float(np.mean([r["base"] for r in rows])))
        if arm in ("clipped", "complete"):
            sub = [d for d in decisions if d["arm"]==arm]
            entry.update(enough=sum(d["enough"] for d in sub),
                         after_before=sum(d["after_before"] for d in sub),
                         removed=sum(d["removed"] for d in sub),
                         **{f:sum(d["enough"] and d[f] for d in sub)
                            for f in ("before_flag", "ordinary_flag", "burst_flag")},
                         passed=sum(passed(arm+"_controls")))
        report[arm] = entry
    report["deletions"] = {labels[g]:sum(r["passed"] for r in deleted if r["omit"]==labels[g])
                           for g in sorted(active)}
    report["switches"] = [paired("published", arm) for arm in
                          arms[1:]+["clipped_controls", "complete_controls"]]
    report["switches"] += [paired("clipped_controls", "complete_controls")]
    report["chosen"] = int(edits[:,1].sum())
    report["eligible"] = int(edits[:,0].sum())
    report["wilson"] = wilson(report["complete"]["passed"], TRIALS)
    report["corrected_observed"] = target
    table(folder/"primary.tsv", results)
    table(folder/"decisions.tsv", decisions)
    table(folder/"deleted.tsv", deleted)
    dump(folder/"vetoes.json", raw)
    dump(folder/"summary.json", report)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["restore", "batch", "report"])
    p.add_argument("root", type=Path)
    p.add_argument("program", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("begin", type=int, nargs="?")
    p.add_argument("end", type=int, nargs="?")
    a = p.parse_args()
    assert __debug__ and np.__version__ == "1.26.4"
    test()
    if a.mode == "restore":
        restore(a.root, a.program, a.folder)
    elif a.mode == "batch":
        run_batch(a.root, a.program, a.folder, a.begin, a.end)
    else:
        result_docs(a.folder)
