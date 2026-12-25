"""Do sperm whales begin to click in step with the pings of a naval sonar?

python3 -I ping_step.py Supplement_data.csv structure   counts only
python3 -I ping_step.py Supplement_data.csv check       made-up answers and faults, real sonar-free times
python3 -I ping_step.py Supplement_data.csv score       the planned test
Needs numpy. Input: SOURCES.md, S299R, SHA-256 6727f0d7...
"""
import collections
import csv
import hashlib
import sys

import numpy as np

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
PERIOD = 20.0            # seconds from ping to ping
LENGTH = 2400.0          # a session: 121 pings, the last at second 2400
MIN_GAP = 5.0            # a silence is at least this long
MIN_TRAIN = 1.0          # shorter rows are markers behind a buzz, not clicking
WINDOW = (-1.0, 5.0)     # "in step": seconds from the ping's arrival at the whale
WIDTH = (WINDOW[1] - WINDOW[0]) / PERIOD
CATCH = 0.8              # share of real answers taken to fall in the window
CODA = 0.11              # share of a tagged whale's codas set off by another's (T-737: (262 - 153.1) / 959)
FAR = ("sw17_182a", "sw17_186a")   # second whales, tens of km from the ship
SONAR = ("HPS", "MPS")
T95 = {8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179}
T90 = {8: 1.860, 9: 1.833, 10: 1.812, 11: 1.796, 12: 1.782}


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("another version of the input")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    sound, sessions = collections.defaultdict(dict), collections.defaultdict(set)
    for r in rows:
        tag, t = r["ind"], float(r["sfromtot"])
        kind = "buzz" if r["label"].startswith("BUZZ") else "train"
        sound[tag][(t, kind)] = (t, t + float(r["duration"]), kind)     # drops repeated rows
        if r["ExposureType"] != "BP":
            sessions[tag].add((round(t - 60 * float(r["ExposureTime"])), r["ExposureType"]))
    return {k: sorted(v.values()) for k, v in sound.items()}, {k: sorted(v) for k, v in sessions.items()}


def events(sound, gap=MIN_GAP):
    """Starts of clicking after a silence, and the moments a click train ends in one."""
    starts, stops, end, last = [], [], None, None
    for a, b, kind in sound:
        if end is not None and a - end >= gap:
            if kind == "train" and b - a >= MIN_TRAIN:
                starts.append(a)
            if last[2] == "train" and last[1] - last[0] >= MIN_TRAIN:
                stops.append(end)
        if end is None or b >= end:
            end, last = b, (a, b, kind)
    return np.array(starts), np.array(stops)


def travel(t):
    """Seconds the ping needs to the whale: ship starts 7.4 km away and comes on at 4.1 m/s."""
    return np.maximum(np.abs(7400 - 4.1 * np.clip(t, 0, LENGTH)), 300) / 1480


def lags(ev, begin, shift=0.0):
    """Seconds since the last ping arrived, for events of one session. 0 to 20."""
    t = ev - begin
    arrived = t - travel(t) - shift
    keep = (arrived >= 0) & (arrived < LENGTH + PERIOD)
    return arrived[keep] % PERIOD


def inside(lag):
    return ((lag - WINDOW[0]) % PERIOD) < WINDOW[1] - WINDOW[0]


def test(per_whale, rng, turns=4000):
    """per_whale: list of arrays of lags, one per whale. Turning each whale's clock gives chance."""
    per_whale = [x for x in per_whale if len(x)]
    n = np.array([len(x) for x in per_whale])
    o = np.array([inside(x).sum() for x in per_whale])
    total, k = n.sum(), len(n)
    # the count for every turn of a whale's clock, in steps of 0.05 s
    grid = np.arange(0, PERIOD, 0.05)
    table = [inside(x[:, None] + grid).sum(0) for x in per_whale]
    chance = np.zeros(turns)
    for row in table:
        chance += row[rng.integers(0, len(grid), turns)]
    up = (1 + (chance >= o.sum()).sum()) / (turns + 1)
    down = (1 + (chance <= o.sum()).sum()) / (turns + 1)
    p = min(1.0, 2 * min(up, down))
    d = o.sum() / total - WIDTH
    whales = np.sqrt(((o - o.sum() / total * n) ** 2).sum() * k / (k - 1)) / total
    se = max(whales, np.sqrt(WIDTH * (1 - WIDTH) / total))
    scale = CATCH - WIDTH
    df = k - 1
    share = d / scale
    return dict(n=int(total), whales=k, inside=int(o.sum()), expected=WIDTH * total, p=p, share=share,
                low=share - T95.get(df, 2.3) * se / scale, high=share + T95.get(df, 2.3) * se / scale,
                high90=share + T90.get(df, 1.86) * se / scale, se=se / scale)


def excess(r, before):
    """One-sided 95% limit of the share above the same whales' starts before any session."""
    return r["share"] - before["share"] + T90.get(r["whales"] - 1, 1.86) * np.hypot(r["se"], before["se"])


def verdict(r, pulsed, silent, before):
    """r: all sonar sessions. pulsed: 1 s pings alone. silent: ship without sonar. before: no session yet."""
    if r["p"] <= 0.05 and r["share"] > 0:
        if pulsed["share"] < r["share"] / 2:
            return "undecided"
        if silent["p"] <= 0.05 and silent["share"] > 0:
            return "undecided"
        return "in step"
    if r["p"] <= 0.05:
        return "avoided"
    return "not as with codas" if max(r["high90"], excess(r, before)) < CODA else "undecided"


def show(name, r):
    print(f"{name:44s} n {r['n']:4d} whales {r['whales']:2d} | in window {r['inside']:4d} expected {r['expected']:6.1f}"
          f" | p {r['p']:.3f} | share {r['share']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f}), one-sided limit {r['high90']:+.3f}")


def collect(sound, sessions, kinds, which=0, gap=MIN_GAP, far=False, shift=0.0, back=0.0, part=None):
    out = {}
    for tag in sorted(sessions):
        if (tag in FAR) != far:
            continue
        ev = events(sound[tag], gap)[which]
        got = []
        for begin, kind in sessions[tag]:
            if kind in kinds:
                x = ev if part is None else ev[(ev - begin >= part[0]) & (ev - begin < part[1])]
                got.append(lags(x, begin - back, shift))
        if got:
            out[tag] = np.concatenate(got)
    return out


def free(sound, sessions):
    """Starts of clicking before the first session of a tag."""
    out = {}
    for tag in sessions:
        if tag in FAR:
            continue
        ev = events(sound[tag])[0]
        first = min(b for b, _ in sessions[tag])
        out[tag] = ev[ev < first - 60]
    return out


def before_any(sound, sessions):
    """Their lags on the clock of the first session, run backwards. The way of the sound is that of its start."""
    return {t: (v - sessions[t][0][0] - travel(0.0)) % PERIOD for t, v in free(sound, sessions).items()}


def structure(sound, sessions):
    for gap in (3.0, 4.0, 5.0):
        print("silence of at least", gap, "s")
        for kinds in (SONAR, ("CAS",), ("NS",)):
            for which, name in ((0, "starts"), (1, "stops")):
                c = collect(sound, sessions, kinds, which, gap)
                print("  ", "+".join(kinds), name, sum(map(len, c.values())), {k[2:]: len(v) for k, v in c.items()})
    print("sessions", {k: v for k, v in sessions.items()})
    f = free(sound, sessions)
    print("starts before the first session", {k[2:]: len(v) for k, v in f.items()})


WORDS = ("in step", "not as with codas", "avoided", "undecided")


def check(sound, sessions):
    rng = np.random.default_rng(7)
    tries = 500
    kinds = (SONAR, ("CAS",), ("NS",))
    tags = sorted(collect(sound, sessions, SONAR + ("CAS",)))
    size = [{k: len(v) for k, v in collect(sound, sessions, q).items()} for q in kinds]
    size.append({k: len(v) for k, v in free(sound, sessions).items()})

    def run(make, label):
        """make(j) gives the lags of every whale: pulsed (0), continuous (1), no sonar (2), before any session (3)."""
        got, shares = collections.Counter(), []
        for _ in range(tries):
            a, b, c, d = make(0), make(1), make(2), make(3)
            both = [np.concatenate([a.get(t, np.zeros(0)), b.get(t, np.zeros(0))]) for t in tags]
            r = test(both, rng, 1000)
            got[verdict(r, test(list(a.values()), rng, 200), test(list(c.values()), rng, 1000),
                        test([d[t] for t in tags], rng, 100))] += 1
            shares.append(r["share"])
        print(f"{label:74s} " + "  ".join(f"{v} {100 * got[v] / tries:5.1f}%" for v in WORDS)
              + f"  middle share {np.median(shares):+.3f}", flush=True)

    def answers(f, clock, way, slow=2.0, half=False, pulsed_only=False):
        def make(j):
            out = {}
            if j == 0:
                make.clock = {t: rng.normal(0, clock) for t in sound}      # one tag, one clock error
            for i, (tag, n) in enumerate(size[j].items()):
                g = f * (0 if half and i % 2 else 1) * (0 if j >= 2 or (pulsed_only and j == 1) else 1)
                hit = rng.random(n) < g
                x = np.where(hit, rng.uniform(0, slow, n) + rng.normal(0, way), rng.uniform(0, PERIOD, n))
                out[tag] = (x + make.clock[tag]) % PERIOD
            return out
        return make

    print("made-up starts, as many per whale and kind of session as in truth")
    for f in (0.0, 0.05, 0.11, 0.15, 0.2, 0.3):
        run(answers(f, 1, 1), f"  share {f:.2f} set off within 2 s; tag clock and way of sound off by 1 s")
    for f in (0.11, 0.2):
        run(answers(f, 0.3, 0.3), f"  share {f:.2f}; both off by 0.3 s")
        run(answers(f, 2, 1), f"  share {f:.2f}; clock off by 2 s, way by 1 s")
        run(answers(f, 1, 1, slow=5), f"  share {f:.2f} set off within 5 s; both off by 1 s")
        run(answers(f, 1, 1, pulsed_only=True), f"  share {f:.2f}, but only by the 1 s pings; both off by 1 s")
    run(answers(0.22, 1, 1, half=True), "  every second whale answers with a share of 0.22")

    print("real starts from before the first session (no ping), ship clock put on at a random moment")
    f = free(sound, sessions)

    def pieces(change=None, tag_clock=False):
        def make(j):
            out = {}
            if j == 3:
                for tag, v in f.items():
                    v = v if change is None or not tag_clock else change(v, 0)
                    b = sessions[tag][0][0] if tag_clock else rng.uniform(0, PERIOD)
                    out[tag] = (v - b - travel(0.0)) % PERIOD
                return out
            for tag in size[j]:
                ev, got = f[tag], []
                lo, hi = ev.min(), max(ev.max() - LENGTH, ev.min() + 1)
                for b0 in [b for b, k in sessions[tag] if k in kinds[j]]:
                    b = rng.uniform(lo, hi)
                    if tag_clock:        # ship and tag clock stand to each other as in truth
                        b = np.floor(b / PERIOD) * PERIOD + b0 % PERIOD
                    got.append(lags(np.sort(ev if change is None or j == 2 and not tag_clock else change(ev, b)), b))
                out[tag] = np.concatenate(got)
            return out
        return make

    def masked(e, b):       # a click under the ping is missed: starts in the ping second move to its end
        lag = (e - b - travel(e - b)) % PERIOD
        return np.where(lag < 1, e + 1 - lag, e)

    def broken(e, b):       # 5% of pings hide clicks and leave a false silence of 1 to 2.5 s
        k = np.arange(120)[rng.random(120) < 0.05]
        return np.concatenate([e, b + 20 * k + travel(20.0 * k) + rng.uniform(1, 2.5, len(k))])

    def screens(e, b):      # 30% of marks sit on the edges of 20 s screens that began with the tag
        return np.where(rng.random(len(e)) < 0.3, np.round(e / PERIOD) * PERIOD, e)

    run(pieces(), "  as they are (own rhythm kept)")
    run(pieces(masked), "  FAULT: starts under a ping are written down at its end")
    run(pieces(broken), "  FAULT: false silences of 1 to 2.5 s behind 5% of pings, IF they counted")
    run(pieces(screens, True), "  FAULT: 30% of marks on the edges of 20 s screens")
    print("are marks bound to a 20 s clock where no ping sounded? (starts before the first session)")
    show("  ship clock", test([before_any(sound, sessions)[t] for t in tags], rng))
    for s in (0, 5, 10, 15):
        show(f"  tag clock, moved by {s} s", test([(f[t] - s) % PERIOD for t in tags], rng))


def score(sound, sessions):
    rng = np.random.default_rng(11)
    c = collect(sound, sessions, SONAR + ("CAS",))
    main = test(list(c.values()), rng, 20000)
    pulsed = test(list(collect(sound, sessions, SONAR).values()), rng, 20000)
    silent = test(list(collect(sound, sessions, ("NS",)).values()), rng, 20000)
    show("PLANNED TEST: starts, all sonar sessions", main)
    show("  condition: 1 s pings alone", pulsed)
    show("  condition: ship without sonar", silent)
    before = test([before_any(sound, sessions)[t] for t in c], rng, 20000)
    show("  comparison: before any session", before)
    print(f"one-sided 95% limit of the share: {main['high90']:+.3f}, above 'before any session' {excess(main, before):+.3f}")
    print("VERDICT:", verdict(main, pulsed, silent, before))
    print("whale by whale (starts, in window, expected), and the test without that whale")
    for tag, x in c.items():
        r = test([v for k, v in c.items() if k != tag], rng)
        limit = r["high90"]
        print(f"  {tag} {len(x):3d} {int(inside(x).sum()):3d} {WIDTH * len(x):5.1f}   without it: share {r['share']:+.3f}"
              f" p {r['p']:.3f} one-sided limit {limit:+.3f}")
    rows = [
        ("40 minutes before each sonar session", dict(kinds=SONAR + ("CAS",), back=LENGTH + 40)),
        ("continuous sonar (a new sweep every 20 s)", dict(kinds=("CAS",))),
        ("medium loud pulses", dict(kinds=("MPS",))),
        ("loud pulses", dict(kinds=("HPS",))),
        ("first 20 minutes (getting louder)", dict(kinds=SONAR + ("CAS",), part=(0, 1200))),
        ("last 20 minutes (full strength)", dict(kinds=SONAR + ("CAS",), part=(1200, 2425))),
        ("silences of 3 s or more", dict(kinds=SONAR + ("CAS",), gap=3.0)),
        ("silences of 10 s or more", dict(kinds=SONAR + ("CAS",), gap=10.0)),
        ("falling silent, all sonar", dict(kinds=SONAR + ("CAS",), which=1)),
        ("falling silent, no sonar", dict(kinds=("NS",), which=1)),
        ("falling silent, 1 s pings", dict(kinds=SONAR, which=1)),
    ]
    print("rows without a say")
    for name, kw in rows:
        show("  " + name, test(list(collect(sound, sessions, **kw).values()), rng))
    print("starts in each second after a ping arrived, all sonar (even spread:", round(main["n"] / 20, 1), ")")
    x = np.concatenate(list(c.values()))
    y = np.concatenate(list(collect(sound, sessions, SONAR).values()))
    print("  ", np.bincount(x.astype(int), minlength=20).tolist())
    n = np.concatenate(list(collect(sound, sessions, ("NS",)).values()))
    print("   1 s pings", np.bincount(y.astype(int), minlength=20).tolist())
    print("   no sonar", np.bincount(n.astype(int), minlength=20).tolist())
    print("window moved by s seconds: starts in it")
    print("  ", {s: int(inside(x - s).sum()) for s in range(20)})
    far = collect(sound, sessions, SONAR + ("CAS",), far=True)
    print("two far whales, way of the sound unknown, starts by second:",
          {k: np.bincount(v.astype(int), minlength=20).tolist() for k, v in far.items()})


if __name__ == "__main__":
    data = load(sys.argv[1])
    {"structure": structure, "check": check, "score": score}[sys.argv[2]](*data)
