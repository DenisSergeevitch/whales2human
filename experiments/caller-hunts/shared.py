"""What if the recordings of an encounter are alike? The test draws a place for every recording by itself. Here studies without any effect are made in which they share the draw, and the whole reading is made for each (asked by @eugeneasib, #4500).

python3 shared.py FOLDER SETS STUDIES     FOLDER: the click tables that "callers.py fetch" gets. SETS times every recording of a call is exchanged for one without a call, STUDIES made-up studies of each kind with each

Reads no click of a recording in which somebody has found a call. The callers are there: the rows of a recording are turned so that the first call comes from a whale that hunts at some time of the other recording. In a fifth
of the recordings, in half of them, or in all that have such a whale among up to 6 tried. Its calls say nothing: the first one stands at any second at which it comes out of silence, all others of the recording as far from it as they are.
How the recordings of an encounter share the draw:
  by itself     every recording has a place of its own, as the test supposes
  same part     all recordings of an encounter take the same part of their silent seconds, say the last of the first tenth
  same rank     the silent seconds of each recording are put in order by how many more hunts than usual begin there, and all recordings of an encounter take the same rank. No other way to share makes the sum of an encounter
                vary more. Once in the order of question 1 and once in that of question 2

These are arrangements that we made up, and the shares below hold for them alone. They are no upper bound: what makes a sum vary most need not make it cross both limits most often (@DenisSergeevitch)"""
import collections, concurrent.futures, os, pathlib, sys
if "--help" in sys.argv or len(sys.argv) != 4: print(__doc__); raise SystemExit
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import callers

KINDS = "by itself", "same part", "same rank, by question 1", "same rank, by question 2"
THERE = 0.2, 0.5, 1.0                                         # in so many of the recordings the caller is a whale that hunts there
MOVES, TRY = 999, 6                                       # places drawn for the p of each study, 9,999 in the score; recordings tried for each one with calls


def onto(u, g):
    """The rotation that takes direction u to direction g the short way."""
    x, c = np.cross(u, g), u @ g; K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def answers(folder, k, there):
    """For both questions and every recording: encounter, answers of `moved` at every place, and which calls count."""
    F, rng, main = callers.free(), np.random.default_rng([callers.SEED, k, int(100 * there)]), (callers.calls(), callers.forecasts()); R, C, turned, kept = callers.by_recording(callers.rows()), {}, {}, {}
    H = [(q, some, list(h)) for q, some, h in callers.hosts([b for B in main for b in B if callers.has_room(b)], F, rng, TRY) if h]
    for name in sorted({q[0] for q, _, _ in H}):
        heard = callers.clicks(folder, name, sorted({x for q, _, h in H for x in h if q[0] == name}))
        for q, some, h in H:
            h = [x for x in h if x in heard]
            if q[0] != name or not h: continue
            use, M = h[0], np.eye(3)
            for x in h if rng.random() < there else ():
                t, v, w = heard[x]; g = [v[w == i].mean(0) for i in rng.permutation(np.unique(w[w >= 0])) if (w == i).sum() >= 60]; g = [callers.turn(i / np.linalg.norm(i), rng.uniform(0, 4), rng) for i in g]
                g = next((i for i in g if callers.steady(t, v, i, F[name][x])[0].any()), None)
                if g is not None: use, M = x, onto(some[0]["u"], g); break
            C[q] = callers.put(*heard[use][:2], [{**r, "u": M @ r["u"]} for r in R[q]]); turned[q] = F[name][use], M
    def places(b):
        end, M = turned[b["key"]]; q = b["key"], *b["u"]
        if q not in kept: t, v, *known = C[b["key"]]; kept[q] = callers.steady(t, v, M @ b["u"], end, *known)
        return callers.moved(kept[q], b["a"], b["z"] - b["a"], end)
    return [{q: (some[0]["encounter"], np.stack([places(b) for b in some]), *(np.array([b[x] for b in some], bool) for x in ("fore", "back", "pulses"))) for q, some in callers.by_recording([b for b in B if b["key"] in C]).items()} for B in main]


def at(T, count, pulses, k, s):
    """`elsewhere` of steady.py if the calls stood at place s."""
    return callers.elsewhere(np.concatenate([T[:, s:s + 1], np.delete(T, s, 1)], 1), count, pulses, k)


def surplus(x, n):
    """Hunts more than usual at every place of a recording."""
    if x is None: return np.zeros(n)
    silent, hunt = x[1][x[2]][:, :, 1], x[1][x[2]][:, :, 2]; return hunt.sum(0) - (hunt.sum(1) / np.maximum(silent.sum(1), 1)) @ silent


def studies(job):
    folder, k, many, there = job; G = answers(folder, k, there); n = {q: x[1].shape[1] for g in G for q, x in sorted(g.items())}; enc = {q: x[0] for g in G for q, x in g.items()}; more = [{q: surplus(g.get(q), n[q]) for q in n} for g in G]; out = collections.Counter()
    first = {q: next((g[q] for g in G if q in g and g[q][2].any()), next(g[q] for g in G if q in g)) for q in n}; free = {q: np.flatnonzero(x[1][np.argmax(x[2])][:, 1]) for q, x in first.items()}; free = {q: s if len(s) else np.arange(n[q]) for q, s in free.items()}      # the seconds at which the first call that is asked comes out of silence
    for i, kind in enumerate(KINDS):
        for w in range(many):
            rng = np.random.default_rng([callers.SEED, k, w, i, int(100 * there)]); u = {e: rng.random() for e in sorted(set(enc.values()))}; said = []
            x = {q: min(int((rng.random() if i == 0 else u[enc[q]]) * len(s)), len(s) - 1) for q, s in free.items()}; place = {q: int((s if i < 2 else s[np.lexsort((rng.random(len(s)), more[3 - i][q][s], more[i - 2][q][s]))])[x[q]]) for q, s in free.items()}
            for j, g in enumerate(G):
                r = callers.judge([(e, at(T, fore, pulses, 1, place[q]), at(T, back, pulses, 3, place[q])) for q, (e, T, fore, back, pulses) in g.items()], rng, MOVES); words = callers.reading(r, j); said.append(words == "holds"); out[there, kind, f"p{j}"] += r["p"] <= callers.LEVEL
                for what, much in (("usual", r["usual"]), ("calls", r["silent"]), ("encounters", r["encounters"]), ("few", words == "too few")): out[there, what, j] += much
            out[there, kind, "studies"] += 1; out[there, kind, "first"] += said[0]; out[there, kind, "second"] += said[1]; out[there, kind, "both"] += all(said)
    return out


if __name__ == "__main__":
    folder, sets, many = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); T = collections.Counter()
    with concurrent.futures.ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        for x in pool.map(studies, [(folder, k, many, there) for there in THERE for k in range(sets)]): T.update(x)
    print(f"{sets} sets of recordings without a call, {many} studies of each kind with each. No call says anything here")
    for there in THERE:
        N = sum(T[there, kind, "studies"] for kind in KINDS)
        print(f"\nThe caller hunts at some time in {there:.0%} of the recordings: {T[there, 'calls', 0] / N:.0f} calls out of silence in {T[there, 'encounters', 0] / N:.0f} encounters, a hunt usually begins after {T[there, 'usual', 0] / N:.1%} of them. {T[there, 'calls', 1] / N:.0f} rows in {T[there, 'encounters', 1] / N:.0f} encounters, {T[there, 'usual', 1] / N:.1%}. Too few to read: {T[there, 'few', 0] / N:.1%} and {T[there, 'few', 1] / N:.1%}\n{'recordings of an encounter':28s}{'studies':>8s}{'p of question 1 <= .05':>25s}{'question 1 holds':>19s}{'p of question 2 <= .05':>25s}{'question 2 would':>19s}{'both hold':>12s}")
        for kind in KINDS: n = T[there, kind, "studies"]; print(f"{kind:28s}{n:8d}{T[there, kind, 'p0'] / n:25.1%}{T[there, kind, 'first'] / n:19.2%}{T[there, kind, 'p1'] / n:25.1%}{T[there, kind, 'second'] / n:19.2%}{T[there, kind, 'both'] / n:12.2%}")
