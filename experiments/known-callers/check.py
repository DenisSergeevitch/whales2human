"""A second count with its own readers and random slides: near, before and after for each set, and a
plain version of `join` (starts with a cue against the share of equally old silences with a cue).

python3 -I experiments/known-callers/check.py INPUTS
"""
import csv, io, os, random, re, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET

root, rng = sys.argv[1], random.Random(11)
CODA = 1.008


def apart():
    """Marmosets apart from the authors' table of features, not from the call lists."""
    z = zipfile.ZipFile(root + "/marmoset-model-11505713/data.zip")
    s = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open("vocal_turn_taking_data/metadata/Fig_2_features.csv"), "utf-8-sig")):
        r = {k.strip(): v for k, v in r.items()}
        s.setdefault(r["Session"], []).append((r["Monkey 1"], r["Monkey 2"], float(r["Start time"]), float(r["Call length"])))
    who = {}
    for k, v in s.items():
        who[k] = {}
        for a, b, t, d in v:
            who[k].setdefault((a, b), []).append((t, t + d))
    return who


def meetings(kind):
    z = zipfile.ZipFile(root + "/AMI/ami_public_manual_1.6.2.zip")
    out = {}
    names = {}
    for m in ET.fromstring(z.read("corpusResources/meetings.xml")):
        for x in m:
            if x.tag.endswith("speaker"):
                names[m.get("observation") + "." + x.get("nxt_agent")] = x.get("global_name")
    for f in z.namelist():
        m = re.match(r"words/((?:ES|IS|TS)\d{4})([a-z])\.([A-Z])\.words", f)
        if not m:
            continue
        ev = []
        for e in ET.fromstring(z.read(f)):
            a, b = e.get("starttime"), e.get("endtime")
            if a and b and ((kind == "laugh" and e.get("type") == "laugh" and float(b) > float(a)) or
                            (kind == "talk" and e.tag == "w" and e.get("punc") is None and re.search(r"\w", e.text or ""))):
                ev.append((float(a) + 1e4 * (ord(m[2]) - 97), float(b) + 1e4 * (ord(m[2]) - 97)))
        out.setdefault(m[1], {}).setdefault(names[f"{m[1]}{m[2]}.{m[3]}"], []).extend(ev)
    for g in out.values():
        for k in g:
            runs = []
            for a, b in sorted(g[k]):
                if runs and a - runs[-1][1] < .5:
                    runs[-1][1] = max(b, runs[-1][1])
                else:
                    runs.append([a, b])
            g[k] = runs
    return out


def count(groups, name):
    scale = CODA / st.median(b - a for g in groups.values() for v in g.values() for a, b in v)
    O, E, hits, expect = [0, 0, 0], [0.0] * 3, 0, 0.0
    for g in groups.values():
        f = max(g, key=lambda k: len(g[k]))
        me = sorted((a * scale, b * scale) for a, b in g[f])[:200]
        last = me[-1][0] if len(me) == 200 else 1e18
        you = sorted((a * scale, b * scale) for k in g if k != f for a, b in g[k] if a * scale <= last)
        both, runs = sorted([(a, b, 0) for a, b in me] + [(a, b, 1) for a, b in you]), []
        for c in both:
            if runs and c[0] <= runs[-1][1] + 30:
                runs[-1][0].append(c)
                runs[-1][1] = max(runs[-1][1], c[1])
            else:
                runs.append([[c], c[1]])
        waits = []
        for cs, end in runs:
            t0 = cs[0][0]
            w, o = [c[0] for c in cs if c[2] == 0], [c[0] for c in cs if c[2]]
            mine = [c for c in cs if c[2] == 0]
            for i, c in enumerate(mine):
                nxt = mine[i + 1][0] if i + 1 < len(mine) else None
                stop = min(c[1] + 60, end) if nxt is None or nxt > c[1] + 60 else nxt
                if stop > c[1]:
                    waits.append((c[1], stop - c[1], nxt is not None and stop == nxt, o))
            if len(w) < 2 or len(o) < 2 or end - t0 < 25:
                continue

            def tally(ot):
                n = [0, 0, 0]
                for a in w:
                    for b in ot:
                        d = b - a
                        if abs(d) < 1:
                            n[0 if abs(d) < .15 else 1 if d < 0 else 2] += 1
                return n
            O = [x + y for x, y in zip(O, tally(o))]
            for _ in range(40):
                u = rng.choice((-1, 1)) * rng.uniform(2, 10)
                E = [x + y / 40 for x, y in zip(E, tally([(b - t0 + u) % (end - t0) + t0 for b in o]))]
        cue = lambda t, o: any(t - 1 < b <= t for b in o)
        for e, n, ev, o in waits:
            if ev:
                risk = [cue(e2 + n, o2) for e2, n2, _, o2 in waits if n2 >= n]
                hits += cue(e + n, o)
                expect += sum(risk) / len(risk)
    print(f"{name}: near {O[0]} / {E[0]:.1f} = {O[0] / E[0]:.2f}, before {O[1] / E[1]:.2f}, after {O[2] / E[2]:.2f}; "
          f"starts with a cue {hits}, expected {expect:.1f}, ratio {hits / expect:.2f}")


count(meetings("laugh"), "people laughing")
t = meetings("talk")
count(t, "people talking")
a = apart()
print("marmosets apart: sessions in the authors' table", len(a), "calls", sum(len(v) for s in a.values() for v in s.values()))
used, take = set(), {}
z = zipfile.ZipFile(root + "/marmoset-model-11505713/data.zip")
for k in sorted(a, key=lambda k: (-min(map(len, a[k].values())) if len(a[k]) == 2 else 0, k)):
    ids = {x for p in a[k] for x in p}
    if len(a[k]) == 2 and min(map(len, a[k].values())) >= 10 and not ids & used:
        used |= ids
        take[k] = a[k]
print("pairs used", len(take))
count(take, "marmosets apart")
