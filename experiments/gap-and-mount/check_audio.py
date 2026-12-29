"""Independent direct-form detector, selection recount and coverage diagnostics."""
import sys
import wave
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.signal import butter, filtfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

FILES = {"081356": [(3, 3, 4), (4, 6, 5)], "085315": [], "085452": [(8, 8, 9), (9, 11, 10)]}


def receiver(path, ch, highpass, target, refs):
    with wave.open(str(path)) as f:
        assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (256000, 2, 5)
        signal = np.frombuffer(f.readframes(f.getnframes()), "<i2")[ch::5].astype(float)
    b, a = butter(4, highpass / 128000, btype="high")
    y = filtfilt(b, a, signal)
    del signal
    trace = y[1:-1]**2 - y[:-2]*y[2:]
    del y
    np.maximum(0, trace, out=trace)
    # Median of the square roots, without sorting the entire file.
    middle = len(trace)//2
    norm = np.sqrt(np.partition(trace, [middle-1, middle])[middle-1:middle+1]).mean()

    def starts(level):
        edges = []
        prev = None
        for index in np.nonzero(trace > (level*norm)**2)[0].tolist():
            if (prev is None and index) or (prev is not None and index-prev >= 566):
                edges.append(index-1)
            prev = index
        return np.array(edges[1:])

    if highpass == 5000:
        weak = set(starts(40))
        missing = [i for i, t in enumerate(target) if t not in weak]
        assert missing == ([378] if "085452" in path.name else [])
    edges = starts(80)
    if refs:
        assert set(refs) <= set(edges)
    return {t: (min(abs(edges-t)), np.sqrt(trace[t-255:t+258].max()) / norm,
                min(abs(edges-t-5120))) for t in target}


def position(mark, image, ident):
    if len(image) == 1:
        row, = image
        if (row["scene_id"] == mark["scene_id"] and row["track"]
                and F(row["track"]) == F(mark["track"]) and row["final_ID"] == ident
                and F(row["focal"]) == F(row["optical_subset"]) == 1
                and abs(F(row["T_H0_loc"])-F(mark["T_H0"])) <= F(1, 1000)):
            x, y = F(row["ref_anat_x_fov"]), F(row["ref_anat_y_fov"])
            if abs(x) <= 59 and abs(y) <= F(69, 2):
                return x, y


def squared_speed(a, b, dt, c=(0, 0), d=(0, 0)):
    return sum((b[i]-a[i]-d[i]+c[i])**2 for i in range(2)) / dt**2


def select(paths):
    optics = inputs.rows(paths["localization_optical_dataset.csv"])
    tally, source = Counter(), Counter()
    result = []
    print("track all H0loss H1loss eligible")
    for key, pairs in FILES.items():
        name = "20230504_" + key
        table = inputs.rows(paths[name + "_validated_clicks.csv"])
        times = [F(r["T_H0"]) for r in table]
        target = [round(x*256000) for x in times]
        links, reference = defaultdict(list), []
        for r in optics:
            if r["session_id"].zfill(6) == key:
                if r["T_H0_clust"]:
                    links[F(r["T_H0_clust"])].append(r)
                reference.append(round(F(r["T_H0_loc"])*256000))
        stream = paths[name + "UTC_V12.wav"]
        h0 = receiver(stream, 0, 3000, target, reference)
        h1 = receiver(stream, 1, 3000, target, [])
        alt = receiver(stream, 0, 5000, target, [])
        for s, ali, daren in pairs:
            names = {ali: "Ali", daren: "Daren"}
            seq = {k: [] for k in names}
            pos = {k: {} for k in names}
            for r, t in zip(table, times):
                if r["scene_id"] != "scene"+str(s) or not r["track"]:
                    continue
                k = F(r["track"])
                if k in names:
                    seq[k].append(t)
                    xy = position(r, links[t], names[k])
                    if xy is not None:
                        pos[k][t] = xy
            for k, stamps in seq.items():
                points, other = pos[k], pos[ali+daren-k]
                ts = sorted(stamps)
                ok = 0
                for idx, t in enumerate(ts):
                    tick = round(t*256000)
                    p, q, r = h0[tick], h1[tick], alt[tick]
                    if idx == 0 or idx == len(ts)-1:
                        stage = "endpoint"
                    else:
                        x, y = ts[idx-1], ts[idx+1]
                        close = min(abs(t-u) for u in times if u != t)
                        if min(t-x, y-t) < F(1, 20) or max(t-x, y-t) > F(3, 5):
                            stage = "pace"
                        elif close <= F(1, 500):
                            stage = "competing"
                        elif x not in points or y not in points:
                            stage = "no flanks"
                        else:
                            stage = "eligible"
                            ok += 1
                            v = squared_speed(points[x], points[y], y-x)
                            l, u = (min(other, key=lambda a: (abs(a-z), a)) for z in (x, y))
                            paired = None
                            if u > l and max(abs(l-x), abs(u-y)) <= F(1, 10):
                                paired = squared_speed(points[x], points[y], y-x, other[l], other[u])
                            result.append(dict(scene=s, track=k, i=idx, d=y-x, raw=v, adj=paired,
                                               clean=close > F(1, 100), h0=p, h1=q, alt=r))
                    tally[stage, "n"] += 1
                    for label, obs in zip(("H0", "H1"), (p, q)):
                        source[k, label] += int(obs[0] > 256)
                        tally[stage, label] += int(obs[0] > 256)
                print(k, len(ts), source[k, "H0"], source[k, "H1"], ok)
    print("stage all H0loss H1loss")
    for step in ("endpoint", "pace", "competing", "no flanks", "eligible"):
        print(step, *[tally[step, field] for field in ("n", "H0", "H1")])
    return result


def ranks(pool, channel, width=256, motion="raw", strength=False):
    by_track, by_scene = defaultdict(list), defaultdict(list)
    used = links = 0
    for row in pool:
        by_track[row["scene"], row["track"]].append(row)
    for (scene, track), obs in by_track.items():
        votes = defaultdict(list)
        for a, b in combinations(obs, 2):
            if b["i"]-a["i"] < 3 or not F(4, 5) <= a["d"]/b["d"] <= F(5, 4):
                continue
            if strength:
                delta = (float(a[motion]-b[motion])) * (b[channel][1]-a[channel][1])
                votes[0].append(1 if delta > 0 else 0 if delta < 0 else .5)
            elif (a[channel][0] > width) != (b[channel][0] > width):
                lost, hit = (a, b) if a[channel][0] > width else (b, a)
                delta = lost[motion] - hit[motion]
                votes[lost["i"]].append(1 if delta > 0 else 0 if delta < 0 else .5)
        if votes:
            used += len(votes)
            links += sum(len(v) for v in votes.values())
            by_scene[scene].append(mean(mean(v) for v in votes.values()))
    scores = [mean(by_scene[s]) if s in by_scene else None for s in (3, 4, 8, 9)]
    total = mean(mean(v) for v in by_scene.values()) if by_scene else None
    formatted = ["-" if x is None else f"{x:.6f}" for x in scores+[total]]
    if strength:
        return links, *formatted
    return sum(int(a[channel][0] > width) for a in pool), used, links, *formatted


def run(root):
    toy = [dict(scene=3, track=1, d=1, i=3*i, raw=i, adj=-i, test=(i*300, 5-i))
           for i in range(3)]
    assert ranks(toy, "test", strength=True)[-1] == "1.000000"
    assert ranks(toy, "test", motion="adj", strength=True)[-1] == "0.000000"
    assert ranks(toy, "test")[-1] == "1.000000"
    pool = select(inputs.cian(root))
    adjusted = [a for a in pool if a["adj"] is not None]
    clean = [a for a in pool if a["clean"]]
    lost = [a for a in pool if a["h1"][0] > 256]
    print("eligible paired isolated late_hits", len(pool), len(adjusted), len(clean),
          sum(int(a["h0"][2] <= 256) for a in pool))
    print("H1 lost recovered_2ms crossed_80", len(lost),
          sum(int(a["h1"][0] <= 512) for a in lost), sum(int(a["h1"][1] > 80) for a in lost))
    print("channel samples subset lost matched comparisons s3 s4 s8 s9 mean")
    for channel in ("h0", "h1", "alt"):
        for width in ((256,) if channel == "alt" else (128, 256, 512)):
            print(channel, width, "all", *ranks(pool, channel, width))
        if channel != "alt":
            print(channel, 256, "clean", *ranks(clean, channel))
            for motion in ("raw", "adj"):
                print(channel, 256, "pair-"+motion, *ranks(adjusted, channel, motion=motion))
    print("strength channel subset motion pairs s3 s4 s8 s9 mean")
    for channel in ("h0", "h1"):
        for obs, v in ((pool, "raw"), (adjusted, "raw"), (adjusted, "adj")):
            print("strength", channel, len(obs), v, *ranks(obs, channel, motion=v, strength=True))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
