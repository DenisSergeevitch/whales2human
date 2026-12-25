"""T-787. Classify one marked click and forecast the wearer's next opening."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
DAYS = ("2015-03-02", "2018-05-20", "2018-05-23")
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
WAV_DIGEST = "f5b5f3115fc07a30258fc2db369a1ea259a2339a428027b56fe818906e241348"


@dataclass
class Call:
    day: str
    rec: str
    row: int
    focal: int | None
    marks: np.ndarray   # recording seconds
    gap: float          # seconds, zero if first interval unavailable
    clip: int = 0       # S07 number, zero for May
    barred: bool = False
    x: tuple = ()       # peak dB, RMS dB, background dB, clipped, ratio dB, sham dB
    delay_sd: float | None = None

    @property
    def key(self):
        return f"{self.rec}/{self.row}"


def worksheet(path):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    for i in range(1, sheet.nrows):
        n, label, _, _, *ts = sheet.row_values(i)
        m = np.array([v for v in ts if v != ""])
        if len(m) != n or np.any(np.diff(m) <= 0):
            raise ValueError((path.name, i+1))
        day = DAYS[1] if path.name.startswith("sw140") else DAYS[2]
        yield Call(day, path.stem, i+1, int(label) if label in (0, 1) else None,
                   m, m[1]-m[0])


def source(root, strict):
    sheets = []
    for name in ("inputs.sha256", "may-audio.sha256"):
        for line in (HERE / name).read_text(encoding="utf8").splitlines():
            h, f = line.split()
            if (f.startswith("S04/") or f == "retag.csv") and digest(root/f).hex() != h:
                raise ValueError(f)
            if f.startswith("S04/") and f.endswith(".xls"):
                sheets.append(root/f)
    for path in sorted(sheets):
        yield from worksheet(path)

    files = {i: root/"S07"/f"{i}.wav" for i in range(1204, 1423)}
    if hashlib.sha256(b"".join(map(digest, files.values()))).hexdigest() != WAV_DIGEST:
        raise ValueError("S07 inventory")
    with (root/"retag.csv").open(encoding="utf8", newline="") as f:
        table = list(csv.DictReader(f))
    rows = dict(zip(range(2, 220), table))
    all_frames = np.array([(1+float(r["Duration"]))*120000 for r in table]) if strict else None
    durations = {i: float(r["Duration"]) for i, r in rows.items()}
    joined, ambiguous = {}, set()
    for clip, path in files.items():
        frames = sf.info(path).frames
        matches = [i for i, d in durations.items() if abs(frames-(1+d)*120000) <= 2]
        if clip == 1390 and not matches:
            continue
        i, = matches
        joined[clip] = i
        if strict and np.count_nonzero(abs(all_frames-frames) <= 2) != 1:
            ambiguous.add(i)
    # Check the earlier sequence join, never use it to choose between marks.
    order = sorted(rows, key=lambda i: (int(rows[i]["REC"].split("_")[-1]),
                                        int(rows[i]["Whale"]), i))
    if list(joined.values()) != order or 1390 in joined:
        raise ValueError("March mapping")
    for clip, i in joined.items():
        r = rows[i]
        gaps = np.array([float(r[f"ICI{j}"]) for j in range(1, 41)])
        m = float(r["TsTo"]) + np.r_[0, gaps[gaps > 0].cumsum()]
        if r["Tag"] != "sw061b" or abs(m[-1]-m[0]-durations[i]) > 2/120000:
            raise ValueError(i)
        incomplete = (gaps[:int(r["nClicks"])-1] <= 0).any()
        barred = strict and (i in ambiguous or incomplete)
        yield Call(DAYS[0], r["REC"], i, int(float(r["Focal"])), m, gaps[0], clip, barred)


def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()


def window(signal, rate, t):
    p, k = round(rate*t), rate//250
    if p < k or p+k > len(signal):
        return None
    return signal[p-k:p+k]


def taper(v):
    return (v-v.mean()) * np.hanning(len(v))


def ratio(v):
    # 8 ms at either rate gives 125 Hz bins.
    p = abs(np.fft.rfft(taper(v)))**2
    return 10*np.log10(p[4:20].sum()/p[24:144].sum())


def lag(w):
    a, b = map(taper, w.T)
    # Signed, zero-padded cross-correlation. Lags in samples.
    c = np.correlate(np.pad(a, 3), b)
    k = int(c.argmax())
    if k in (0, 6):
        return k-3
    x, y, z = c[k-1:k+2]
    return k-3 + .5*(x-z)/(x-2*y+z)


def measure(calls, root):
    counts = Counter()
    times = np.sort(np.concatenate([c.marks for c in calls]))

    def alone(t):
        return np.count_nonzero(abs(times-t) <= .008 + 1e-10) == 1

    if not calls[0].clip:
        audio, fs = sf.read(root/"S04"/(calls[0].rec+".flac"), always_2d=True)
        if fs != 60000 or audio.shape[1] != 1:
            raise ValueError(calls[0].rec)
    for c in calls:
        counts["rows"] += 1
        counts["marks"] += len(c.marks)
        if c.rec in DISPUTED:
            counts["disputed"] += 1
            continue
        if c.barred:
            counts["link_excluded"] += 1
            continue
        if c.focal not in (0, 1):
            counts["no_flag"] += 1
            continue
        t = c.marks[0]
        if not alone(t):
            counts["collision"] += 1
            continue
        if c.clip:
            audio, fs = sf.read(root/"S07"/f"{c.clip}.wav", always_2d=True)
            if fs != 120000 or audio.shape[1] != 2:
                raise ValueError(c.clip)
            t = .5
        first = window(audio, fs, t)
        back = window(audio, fs, t-.03)
        if first is None or back is None:
            counts["edge"] += 1
            continue
        v, u = first[:, 0], back[:, 0]
        peak = abs(v).max()
        with np.errstate(divide="ignore", invalid="ignore"):
            x = (20*np.log10(peak), 10*np.log10(v@v/len(v)), 10*np.log10(u@u/len(u)),
                 int(peak >= .999), ratio(v), ratio(u))
        if not np.isfinite(x).all():
            counts["invalid"] += 1
            continue
        c.x = x
        counts["scored"] += 1
        counts["clipped"] += x[3]
        if c.clip:
            m = c.marks[:5]
            if len(m) < 5:
                counts["short5"] += 1
            elif not all(map(alone, m)):
                counts["collision5"] += 1
            else:
                w = [window(audio, fs, t+(a-m[0])) for a in m]
                if any(a is None or abs(a).max() >= .999 for a in w):
                    counts["clip_or_edge5"] += 1
                else:
                    c.delay_sd = np.std([lag(a) for a in w[1:]])
    return counts


def logistic(x, y, train):
    z = (x-x[train].mean(axis=0)) / np.maximum(x[train].std(axis=0), 1e-10)
    z = np.column_stack((np.ones(len(z)), z))
    a, b = z[train], y[train]

    def objective(w):
        v = a@w
        loss = np.logaddexp(0, (1-2*b)*v).sum() + .5*(w[1:]@w[1:])
        return loss, a.T@(expit(v)-b) + np.r_[0, w[1:]]

    fit = minimize(objective, np.zeros(a.shape[1]), jac=True, method="BFGS")
    if not np.all(np.isfinite(fit.x)) or not np.max(abs(fit.jac)) <= 1e-4:
        raise ArithmeticError(fit.message)
    return z[~train]@fit.x


def held_out(calls):
    x = np.array([c.x for c in calls])
    y = np.array([c.focal for c in calls])
    days = np.array([c.day for c in calls])
    scores = np.empty((len(x), 4))
    # Complete recording dates stay together, including both May 20 tags.
    for day in DAYS:
        for j, columns in enumerate(([0, 1, 2, 3], [0, 1, 2, 3, 4], [4], [0, 1, 2, 3, 5])):
            scores[days == day, j] = logistic(x[:, columns], y, days != day)
    bits = np.logaddexp(0, (1-2*y[:, None])*scores)/np.log(2)
    return x, y, days, scores, bits


def classify(calls, details):
    x, y, days, scores, bits = held_out(calls)
    mistakes = (scores >= 0) != y[:, None]
    gains = []
    print("day n focal | bits level +band band +sham | errors | gain all unclipped")
    delta = bits[:, 0]-bits[:, 1]
    for day in DAYS:
        d = days == day
        gains.append([delta[d].mean(), delta[d & (x[:, 3] == 0)].mean(),
                      (bits[d, 3]-bits[d, 1]).mean()])
        print(day, int(d.sum()), int(y[d].sum()), fmt(bits[d].mean(0)),
              *mistakes[d].sum(0), fmt(gains[-1][:2]))
        print("band model missed focal / missed other",
              *[int(mistakes[d & (y == v), 1].sum()) for v in (1, 0)])
    print("equal-date bits", fmt(np.mean([bits[days == d].mean(0) for d in DAYS], axis=0)))
    print("mean gain all unclipped vs_sham", fmt(np.mean(gains, axis=0)))
    g = np.array(gains)[:, 0]
    print("omit test date", fmt((g.sum()-g)/2))
    if details:
        print("click columns: record/row wav focal peak rms prior clipped ratio prior_ratio",
              "p_focal[4] bits[4] in model order above")
        for c, p, loss in zip(calls, scores, bits):
            print("click", c.key, c.clip, c.focal, fmt(c.x), fmt(expit(p)), fmt(loss))
    return {c.key: s for c, s in zip(calls, scores, strict=True)}


def pairs(calls, stereo=False):
    edges = []
    for a, b in combinations(sorted(calls, key=lambda c: c.row), 2):
        if not a.x or not b.x:
            continue
        if stereo:
            if a.delay_sd is None or b.delay_sd is None:
                continue
        elif a.focal == b.focal:
            continue
        diff = abs(a.x[1]-b.x[1])
        if diff <= 3:
            edges.append((diff, a.row, b.row, a, b))
    used = set()
    for _, i, j, a, b in sorted(edges):
        if i not in used and j not in used:
            used.update((i, j))
            yield a, b


def matched(records, details):
    for stereo in (False, True):
        tag = "delay" if stereo else "label"
        if details:
            print("pair columns: test row1 row2 target_difference wins_band louder sham")
        all_votes = []
        for day in DAYS[:1] if stereo else DAYS:
            votes = []
            for calls in records.values():
                if calls[0].day != day:
                    continue
                for a, b in pairs(calls, stereo):
                    truth = b.delay_sd-a.delay_sd if stereo else a.focal-b.focal
                    v = [.5+.5*np.sign(truth*(a.x[j]-b.x[j])) for j in (4, 1, 5)]
                    votes.append(v)
                    if details:
                        print(tag, a.key, b.key, truth, *v)
            print(tag, day, len(votes), "wins band louder sham", np.sum(votes, axis=0))
            all_votes.extend(votes)
        print(tag, "total", len(all_votes), np.sum(all_votes, axis=0))


def triples(calls, counts):
    for i, a in enumerate(calls):
        if a.focal != 0:
            continue
        counts["nonfocal"] += 1
        if i == 0 or calls[i-1].focal != 1:
            counts["no_prior_B"] += 1
            continue
        if i == len(calls)-1:
            counts["end_of_list"] += 1
            continue
        b, n = calls[i-1], calls[i+1]
        if n.focal != 1:
            counts["next_not_B"] += 1
            continue
        counts["BAB"] += 1
        if b.barred or a.barred or n.barred:
            counts["link_excluded"] += 1
        elif not a.x:
            counts["no_cue"] += 1
        elif min(b.gap, a.gap, n.gap) <= 0:
            counts["invalid"] += 1
        elif max(a.marks[0]-b.marks[0], n.marks[0]-a.marks[0]) > 10:
            counts["late"] += 1
        elif b.marks[1] >= a.marks[0]:
            counts["unfinished_prior_gap"] += 1
        elif n.marks[0] <= a.marks[1]+.1:
            counts["early_return"] += 1
        else:
            yield b, a, n


def pace(records, scores, details):
    totals = []
    print("gap MAE ms: band hold always level rotated | band gains | settled n gain")
    if details:
        print("return columns: rec B A B rows, moved band level, five errors as above")
    for day in DAYS:
        losses, settled, counts = [], [], Counter()
        for calls in records.values():
            if calls[0].day != day or calls[0].rec in DISPUTED:
                continue
            turns = list(triples(calls, counts))
            counts["singleton"] += len(turns) == 1
            for i, (b, a, n) in enumerate(turns):
                level, band = scores[a.key][:2] < 0
                update = .25*(a.gap-b.gap)
                decoy = .25*(turns[i-1][1].gap-b.gap)
                pred = b.gap + np.array([band*update, 0, update, level*update, band*decoy])
                error = 1000*abs(pred-n.gap)
                losses.append(error)
                counts["improved"] += int(error[0] < error[1])
                counts["worsened"] += int(error[0] > error[1])
                counts["use_band"] += int(band)
                counts["use_level"] += int(level)
                if b.marks[-1] < a.marks[0]:
                    settled.append(error)
                if details:
                    print("return", a.rec, b.row, a.row, n.row, int(band), int(level), fmt(error))
        print(day, dict(counts))
        if losses:
            mean = np.mean(losses, axis=0)
            totals.append(mean)
            print(day, len(losses), fmt(mean), fmt(mean[1:]-mean[0]), len(settled),
                  fmt([np.mean([s[1]-s[0] for s in settled])]) if settled else "-")
    if len(totals) == len(DAYS):
        m = np.mean(totals, axis=0)
        print("equal dates", fmt(m), fmt(m[1:]-m[0]))
        g = np.array(totals)[:, 1]-np.array(totals)[:, 0]
        print("hold minus band, omit test date", fmt((g.sum()-g)/2))


def challenge(records, scores):
    """Post hoc. Even a perfect choice between the two actions has a ceiling."""
    wins, gain, clear, stable = [], [], [], []
    matched_wins, decisions = defaultdict(list), defaultdict(list)
    for rec, seq in records.items():
        data = [c for c in seq if c.x]
        for a, b in combinations(data, 2):
            if a.focal != b.focal:
                wins.append((a.day, [.5+.5*np.sign((a.focal-b.focal)*(a.x[j]-b.x[j]))
                                     for j in (0, 1, 4)]))
        for a, b in pairs(seq):
            vote = (a.focal-b.focal)*(scores[a.key]-scores[b.key])
            matched_wins[a.day].append(.5+.5*np.sign(vote))
            if not a.x[3] and not b.x[3]:
                margin = (a.focal-b.focal)*(a.x[4]-b.x[4])
                clear.append((a.day, .5+.5*np.sign(margin)))
        for a, b in pairs([c for c in seq if c.delay_sd is not None]):
            stable.append(.5+.5*np.sign((a.focal-b.focal)*(b.delay_sd-a.delay_sd)))
        for b, a, n in triples(seq, Counter()):
            hold = abs(n.gap-b.gap)
            step = abs(n.gap-(.75*b.gap+.25*a.gap))
            gain.append((a.day, rec, a.row, 1000*(hold-step)))
            decisions[a.day].append((scores[a.key][1], 1000*(hold-step)))

    print("post hoc: stable delay favors focal", sum(stable), "/", len(stable))
    best = []
    for day in DAYS:
        ranks = [v for d, v in wins if d == day]
        u = [v for d, v in clear if d == day]
        print(day, "within-file wins peak rms band", np.sum(ranks, axis=0), "/", len(ranks),
              "unclipped band", sum(u), "/", len(u))
        g = [s for d, _, _, s in gain if d == day]
        print(day, "better steps", sum(s > 0 for s in g), "/", len(g),
              "ceiling ms", fmt([np.maximum(g, 0).mean()]))
        # Every possible cutoff on the held-out logit gives a prefix in score order.
        s, change = np.array(decisions[day]).T
        best.append(max(change[s < t].sum() for t in [*s, np.inf])/len(s))
        print(day, "threshold ceiling", round(best[-1], 6),
              "matched model wins", np.sum(matched_wins[day], axis=0))
    print("equal-date threshold ceiling", round(np.mean(best), 6))

    def ceiling(drop):
        return np.mean([np.mean([max(0, s) for d, rec, _, s in gain if d == day and rec != drop])
                        for day in DAYS])

    omissions = [(round(float(ceiling(rec)), 6), rec) for rec in sorted({r for _, r, _, _ in gain})]
    print("equal-date ceiling", round(ceiling(None), 6), "delete recording",
          len(omissions), min(omissions), max(omissions))
    day, rec, row, saving = max(gain, key=lambda case: case[-1])
    print("largest saving", day, rec, row, round(float(saving), 6))


def cross_tag(records, root):
    """Post-review audit. Extra worksheets supply timing keys only, never scores."""
    left = [c for rec in records if rec.startswith("sw140a") for c in records[rec]]
    right = [c for rec in records if rec.startswith("sw140b") for c in records[rec]]
    for line in (HERE/"sensor-shape.sha256").read_text().splitlines():
        h, name = line.split()
        if name.startswith("sw140b") and name.endswith(".xls"):
            path = root/"S04"/name
            if path.stem in records or digest(path).hex() != h:
                raise ValueError(name)
            right.extend(worksheet(path))

    # Each b row has at most one a neighbor here. Thus each component has
    # one a row, which supplies its key even if several b rows fit.
    links = defaultdict(list)
    for b in right:
        hits = [a for a in left if len(a.marks) == len(b.marks) and
                max(abs(np.diff(a.marks)-np.diff(b.marks))) <= .002]
        if hits:
            a, = hits
            links[a.key].append(b)
    scored = {c.key for seq in records.values() for c in seq if c.x}
    print("cross-tag components", len(links), "edges", sum(map(len, links.values())))
    print("omission | n bits_saved band_wins pairs returns combined_ms hold_ms")

    def refit(label, omit):
        # Keep full chronological sequences. Removing a row cannot create a triple.
        keep = [[c for c in seq if c.key not in omit] for seq in records.values()]
        calls = [c for seq in keep for c in seq if c.x]
        x, y, days, scores, bits = held_out(calls)
        per_day = np.array([bits[days == d].mean(0) for d in DAYS])
        losses = per_day.mean(0)
        choices = {c.key: s[1] < 0 for c, s in zip(calls, scores, strict=True)}
        votes = [.5+.5*np.sign((a.focal-b.focal)*(a.x[4]-b.x[4]))
                 for seq in keep for a, b in pairs(seq)]
        errors = defaultdict(list)
        for seq in records.values():
            for b, a, n in triples(seq, Counter()):
                if omit.isdisjoint((b.key, a.key, n.key)):
                    g = b.gap+.25*(a.gap-b.gap)*choices[a.key]
                    errors[a.day].append(1000*abs(np.array([g, b.gap])-n.gap))
        mae = np.mean([np.mean(errors[d], axis=0) for d in DAYS], axis=0)
        print("omit", label, len(x), fmt([losses[0]-losses[1]]), sum(votes), len(votes),
              sum(map(len, errors.values())), fmt(mae))
        if label.startswith("all-"):
            for d, loss in zip(DAYS, per_day, strict=True):
                print(label, d, "n/focal", sum(days == d), sum(y[days == d]),
                      "level +band bits", fmt(loss[:2]), "returns", len(errors[d]),
                      "combined hold", fmt(np.mean(errors[d], axis=0)))

    linked = set()
    for key, others in sorted(links.items()):
        group = {key, *(c.key for c in others)}
        if len(group & scored) > 1:
            raise ValueError(f"Two votes for {key}")
        print("cluster", key, "scored", len(group & scored), "partners",
              *(c.key+(" (lookup)" if c.rec not in records else " (excluded)") for c in others))
        refit(key, group)
        linked.update(group)
    refit("all-linked", linked)
    refit("all-140a", {c.key for c in left})
    refit("all-140b", {c.key for c in right})


def fmt(v):
    return " ".join(f"{x:.6f}" for x in v)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    optional = parser.add_mutually_exclusive_group()
    optional.add_argument("--cross-tag", action="store_true", help="check three omitted May sheets")
    optional.add_argument("--strict", action="store_true", help="stress-test March linkage")
    args = parser.parse_args()
    records, counts = defaultdict(list), defaultdict(Counter)
    for c in source(args.root, args.strict):
        records[c.rec].append(c)
    for calls in records.values():
        calls.sort(key=lambda c: c.marks[0])
        counts[calls[0].day].update(measure(calls, args.root))
    for day in DAYS:
        print(day, dict(counts[day]))
        if args.details:
            for name, calls in sorted(records.items()):
                if calls[0].day == day:
                    print("record", name, len(calls), "scored", sum(bool(c.x) for c in calls))
    largest = min(records, key=lambda k: (-sum(bool(c.x) for c in records[k]), k))
    for drop in (None, largest):
        groups = {r: seq for r, seq in records.items() if r != drop}
        print("omit recording", drop)
        details = args.details and drop is None
        scores = classify([c for seq in groups.values() for c in seq if c.x], details)
        matched(groups, details)
        pace(groups, scores, details)
        if drop is None:
            challenge(records, scores)
    if args.cross_tag:
        cross_tag(records, args.root)


if __name__ == "__main__":
    main()
