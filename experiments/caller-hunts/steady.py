"""Which rows get a forecast, steady clicking from one direction, whether it begins or ends beside a call, and how often it would elsewhere. The rules of plan.md, used by tags.py and callers.py.
Whether a call comes out of silence is decided 3 s after it, with nothing that comes later: test_known.py."""
import numpy as np

SPAN, LEAST = 15, 6                        # steady: a window of 15 s with 6 regular intervals or more
PACE, REGULAR = (0.4, 2.0), 0.25           # regular: within a quarter of the median of the eleven intervals around it, that median between 0.4 and 2 s. The clicks of a coda come faster there
TIGHT, CONE = 3.0, 10.0                    # degrees: clicks of one whale lie so close together, and a whale so close to the direction of the call
REPEAT = 0.120                             # s: a click so soon after another one from the same direction repeats it
SOON, APART = 30, 3                        # s: a hunt begins if a steady window begins 3 to 30 s after the call. 3 s is as far as the search for rows looks ahead
SILENT = SOON + SPAN                       # s: and none lies in the 45 s before the call or in it, and no slow click comes from there in the 3 s after it
SLOW, KIN = PACE[0], 6.0                   # s, degrees: a click is slow if no other within 6 degrees of it comes 0.12 to 0.4 s before or after it. Those of a coda are not, and a copy of a click does not hide it
ROW = 6.0                                  # degrees: clicks so close to a row, from 0.01 s before it to 0.12 s after it, belong to it or are copies of its clicks, and are no hunting
EARLIER = 0                                # 1 or 2: silence as the versions of 28 December, 00:12 and 02:53 UTC, had it. Both looked at what came after the 3 s. Lines without a vote
BOUT = 60                                  # s: rows from one direction so close together are one call
cosd = lambda x: np.cos(np.radians(x)) + 1e-9    # a hair closer, so that exactly x degrees are outside for every program: the tables have directions to a tenth of a degree


def unit(bearing, height):
    b, h = np.radians(bearing), np.radians(height)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def asked(rows):
    """rows of one recording: first click, last click, direction. Which get a forecast? In the order of their last clicks every row does, unless it begins less than 30 s after the end of a row
    from within 10 degrees that has one. Nothing that comes later plays a part. The second answer is the same with time running backwards, for the mirror image."""
    out = np.zeros((2, len(rows)), bool)
    for k, turned in enumerate((rows, [(-z, -a, u) for a, z, u in rows])):
        made = []
        for i in sorted(range(len(rows)), key=lambda i: (turned[i][1], i)):
            a, z, u = turned[i]
            if not any(a - y < SOON and u @ w > cosd(10.0) for y, w in made): made.append((z, u)); out[k, i] = True
    return out


def taken(t, v, rows, before=.01, after=REPEAT):
    """Which clicks belong to rows, and since when is that known? The last click of the row, inf for a click of no row. The second answer is the same with time running backwards: the first click of the row, -inf.
    If a click belongs to several rows, the one that is over first counts."""
    over, begun = np.full(len(t), np.inf), np.full(len(t), -np.inf)
    for a, z, u in rows: k = (t >= a - before) & (t <= z + after) & (v @ u > cosd(ROW)); over[k] = np.minimum(over[k], z); begun[k] = np.maximum(begun[k], a)
    return over, begun


def regular(x):
    """Which intervals are regular. At the ends fewer than eleven are compared."""
    n = len(x)
    if not n: return np.zeros(0, bool)
    i, edge = np.arange(n), np.full(5, np.inf)
    w = np.sort(np.lib.stride_tricks.sliding_window_view(np.concatenate([edge, x, edge]), 11), 1)
    k = np.minimum(i, 5) + np.minimum(n - 1 - i, 5) + 1; m = (w[i, (k - 1) // 2] + w[i, k // 2]) / 2
    return (PACE[0] < m) & (m < PACE[1]) & (np.abs(x / m - 1) < REGULAR)


def slow(t, v, u):
    """The clicks within 10 degrees of u that are slow, or are for a while as far as anybody can know. Quick others of a click are those within 6 degrees of it that come 0.12 to 0.4 s before or after it. Five lists of times:
    clicks without any; clicks with quick others only after them, and the first of these; clicks with quick others only before them, and the last of these."""
    if EARLIER == 1: t = t[v @ u > cosd(CONE)]; gap = np.diff(t, prepend=-9.0, append=np.inf) > SLOW; return t[gap[:-1] & gap[1:]], *[np.zeros(0)] * 4      # none of any kind within 0.4 s
    near = v @ u > cosd(CONE + KIN); t, v = t[near], v[near]; last, first, k = np.full(len(t), -np.inf), np.full(len(t), np.inf), 1
    while k < len(t) and ((d := t[k:] - t[:-k]) <= SLOW).any():
        two = (d > REPEAT) & (d <= SLOW) & ((v[k:] * v[:-k]).sum(1) > cosd(KIN)); first[:-k][two] = np.minimum(first[:-k][two], t[k:][two]); last[k:][two] = np.maximum(last[k:][two], t[:-k][two]); k += 1
    here = v @ u > cosd(CONE); t, last, first = t[here], last[here], first[here]; before, after = np.isfinite(last), np.isfinite(first); alone = t[~before & ~after]
    if EARLIER: return alone, *[np.zeros(0)] * 4
    return alone, t[after & ~before], np.sort(first[after & ~before]), t[before & ~after], np.sort(last[before & ~after])


def quiet(ticks, x, back=False):
    """Is no click from x to x + 3 s slow, as far as is known at x + 3 s? One whose first quick other is still to come is. back: from x - 3 s to x, with time running backwards."""
    alone, early, first, late, last = ticks; n = np.searchsorted
    return (n(alone, x - APART) == n(alone, x)) & (n(last, x - APART) == n(late, x - APART)) if back else (n(alone, x) == n(alone, x + APART)) & (n(early, x + APART) == n(first, x + APART))


def window(t, v, u, s):
    """Does a whale within 10 degrees of u click steadily from s to s + 15? Its clicks lie within 3 degrees of one direction. The densest one is tried first, then the densest one 6 degrees away from it, and so on.
    t, v: clicks within 13 degrees of u."""
    i, j = np.searchsorted(t, (s, s + SPAN)); q, w = t[i:j], v[i:j]
    if j - i <= LEAST: return False
    like = w @ w.T > cosd(TIGHT); count, left = like.sum(1), np.ones(j - i, bool)
    while (n := np.where(left, count, 0)).max() > LEAST:
        k = int(n.argmax()); g = np.median(w[like[k]], 0); g /= np.linalg.norm(g)
        if g @ u > cosd(CONE):
            p = q[w @ g > cosd(TIGHT)]; p = p[np.diff(p, prepend=-9.0) > REPEAT]
            if regular(np.diff(p)).sum() >= LEAST: return True
        left &= w @ g <= cosd(2 * TIGHT); left[k] = False
    return False


def steady(t, v, u, end, over=None, begun=None):
    """Three answers. For every whole second s: does a whale within 10 degrees of u click steadily from s to s + 15? A window lies inside the recording. Then what `slow` says. The clicks of rows are taken out for both.
    over, begun: what `taken` says. The third answer is all clicks near u, for the moments at which a row is not over and nobody can know that its clicks belong to one."""
    near = v @ u > cosd(CONE + KIN); t, v, again = t[near], v[near], None
    if over is not None:
        over, begun = over[near], begun[near]; free = np.isinf(over)
        if not (free.all() or EARLIER): again = t, v, over, begun, u
        t, v = t[free], v[free]
    ticks = slow(t, v, u); near = v @ u > cosd(CONE + TIGHT); t, v = t[near], v[near]; return np.array([window(t, v, u, s) for s in range(max(int(end - SPAN) + 1, 0))], bool), ticks, again


def unknown(flag, again, room, x, lo, hi, good, back):
    """The places at which a row is not over yet: its clicks so far are heard like any others. For these the answer `good` is found again, with what is known 3 s after x, or with back 3 s before it with time running backwards.
    lo, hi: the windows from which on and up to which none may be steady."""
    t, v, over, begun, u = again; mine = np.isfinite(over); at = np.zeros(len(x), bool); near = v @ u > cosd(CONE + TIGHT)
    for c, a, z in zip(t[mine], begun[mine], over[mine]): at |= (x - APART <= c) & (a < x) if back else (c < x + APART) & (x < z)
    for i in np.flatnonzero(at & room):
        now = x[i] - APART if back else x[i] + APART; k = (t >= now) & (begun < x[i]) if back else (t < now) & (over > x[i]); odd = t[k & mine]; q, w = t[k & near], v[k & near]
        good[i] = bool(quiet(slow(t[k], v[k], u), x[i], back)) and not any(window(q, w, u, s) if (s <= odd.max() if back else s + SPAN > odd.min()) else flag[s] for s in range(max(lo[i], 0), min(hi[i], len(flag) - 1) + 1))


def beside(clicking, a, long):
    """clicking: the three answers of `steady`. Calls that begin at the seconds a and last so long. Five answers for each: is there room, out of silence, and then a hunt begins, silent after, and a hunt had ended.
    The last two are the two before with time running backwards."""
    flag, ticks, again = clicking
    a = np.atleast_1d(np.asarray(a, float)).round(3); z = (a + long).round(3); c = np.r_[0, np.cumsum(flag)]; top = len(flag)
    lo, hi = np.ceil(a - SILENT).astype(int), np.floor(z + SILENT - SPAN).astype(int); room = (a >= SILENT) & (z + SILENT <= top - 1 + SPAN)      # the last is the length of the recording in whole seconds
    some = lambda x, y: c[np.clip(y + 1, 0, top)] - c[np.clip(x, 0, top)] > 0                      # a steady window that begins from second x to second y
    now, then = np.floor(z + APART - SPAN).astype(int), np.ceil(a - APART).astype(int)             # the last window that is over 3 s after the call, and the first that begins 3 s before it
    before, after, later, earlier = some(lo, now), some(np.ceil(z + APART).astype(int), hi), some(then, hi), some(lo, np.floor(a - APART - SPAN).astype(int))
    out, back = ~before & quiet(ticks, z), ~later & quiet(ticks, a, True)
    if again: unknown(flag, again, room, z, lo, now, out, False); unknown(flag, again, room, a, then, hi, back, True)
    out, back = room & out, room & back; return np.stack([room, out, out & after, back, back & earlier], -1)


def moved(clicking, a, long, end):
    """The answers of `beside` for a call where it is, and moved by 1, 2, 3 ... whole seconds round the end of the recording."""
    return beside(clicking, np.r_[a, (a + np.arange(1, int(end))) % end], long)


def elsewhere(T, count, pulses, k):
    """T: calls x places x 5, the answers of `moved` for the calls of one recording. count: which of them are asked. k: 1 for hunts that begin, 3 for the mirror image.
    How many come out of silence, how many hunts begin beside them, and how many would at every place to which all of these calls can be moved together so that they still come out of silence, sorted.
    The same three once more for calls with the pulses of a sperm whale."""
    keep = count & T[:, 0, k]
    if not keep.any(): return None
    free, hunts, p = T[keep][:, :, k].all(0), T[keep][:, :, k + 1], pulses[keep]
    return keep.sum(), hunts[:, 0].sum(), np.sort(hunts[:, free].sum(0)), p.sum(), hunts[p, 0].sum(), np.sort(hunts[p][:, free].sum(0))
