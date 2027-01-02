"""Label-support and omission audit. Only published summaries, no audio."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
from io import StringIO
from math import log, log1p
from pathlib import Path
from statistics import fmean, median, pstdev

PINS = {
    "missed-codas/recordings.csv": "f5c70e4c8772f8d99e92df779a655014d3a30df14218a07312c44d132d8cf816",
    "who-clicks/voices.csv.gz": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "who-clicks/codas-voices.csv": "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc",
    "hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "hawaii-codas-false-alarms-minutes.csv": "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28",
    "hawaii-codas-false-alarms-judged.csv": "21c08f06f6c55392706c57a743c3a271499aed8a6b0fe206dc7bae3eec954371",
    "hawaii-codas-key.csv": "c24d3e18ec1eee58cb028a0a3f8cdd0f660b0de1ed647912890bbf3d6c0ec27e",
    "hawaii-codas-judge-1.csv": "6e89e25b610e57baba1a19d88239c54331cb83c8059f1b780903a355ab697d5f",
    "hawaii-codas-judge-2.csv": "cbbf565a847f8b86602368f5c455c3f3baa6b8491bc9708892aaf5f49219e52f",
    "hawaii-codas-key-second.csv": "941c0060cbf2e3c7752d7c1a118028fe66f3d7287e48bad801d4ec4fe0afe787",
    "hawaii-codas-judge-second-1.csv": "5f527263c6fd7b81391e8398de9edd6d59ed6e4bd29fe45f73ede86fa12d3cdc",
    "hawaii-codas-judge-second-2.csv": "959450ad698cfa0420126b64e37ff16002ebd9272e2b316e70f5b81c0faceec4",
    "hawaii-codas-key-third.csv": "2631a662118452d48455d088a1ed2e5228a81ff3754c37dff47f7ab947259900",
    "hawaii-codas-judge-third-1.csv": "8f8345cc711855efa9c9d5991d18d0f4dbf1b0e390e770c18241f4eece77ac55",
    "hawaii-codas-judge-third-2.csv": "fe52c349fa797aaa893160ae85a940905bc1c0aca362d7f9434cd16fb4740b92"
}
HERE = Path("experiments")


def table(path):
    raw = (HERE/path).read_bytes()
    if not path.endswith(".gz"):
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PINS[path]:
        raise ValueError(path)
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    return list(csv.DictReader(StringIO(raw.decode())))


def island(label):
    return table("hawaii-codas" + label + ".csv")


def may():
    rows = table("missed-codas/recordings.csv")
    excluded = {"sw140b_Coda_"+i for i in ("19", "21", "26")}
    assert excluded <= {r["recording"] for r in rows}
    print("May selection day files minutes listed possible_additions conditional_missing")
    for selected in ("all", "launch"):
        for day in ("140", "143", "both"):
            sample = [r for r in rows if (selected == "all" or r["recording"] not in excluded)
                      and (day == "both" or r["recording"][2:5] == day)]
            listed, found = [sum(int(r[what+"_"+k]) for k in ("u25", "25_40", "40_55", "o55")
                                 for r in sample) for what in ("listed", "accepted")]
            print(selected, day, len(sample), f"{sum(float(r['minutes']) for r in sample):.3f}",
                  listed, found, f"0..{found/(listed+found):.5f}")


def candidates():
    fields = {r["encounter"]: r["field_encounter"] for r in island("-encounters")}
    out = {}
    for j, r in enumerate(island("")):
        n = int(r["clicks"])
        if r["kind"] != "coda" or not 5 <= n <= 14:
            continue
        g = list(map(float, r["gaps_ms"].split()))
        assert len(g) == n-1
        r["n"], r["tempo"] = n, median(g)
        r["field"] = fields[r["encounter"]]
        r["rhythm"] = -pstdev(g)/fmean(g)
        r["context"] = r["rhythm"]-log1p(float(r["near"]))/4
        out[j] = r
    return out


def supported(x, y):
    gaps = sorted(g for n, g in y)
    per = defaultdict(list)
    for n, g in sorted(y, key=lambda a: a[1]):
        per[n].append(g)
    counts = [0, 0]
    for n, lower, upper in x:
        for k, pool in enumerate((gaps, per[n])):
            j = bisect_left(pool, lower-1e-9)
            if j < len(pool) and pool[j] <= upper+1e-9:
                counts[k] += 1
    return counts


def confounding(records):
    hawaii = [(v["n"], v["tempo"]) for v in records.values()]
    norway = [(int(v["clicks"]), 1000*float(v["gap"])) for v in table("who-clicks/voices.csv.gz")]
    print("setup rows min_max_count min_max_median_ms gate_fail correct_pace correct_archive")
    rates = []
    for site, rows, lo, hi in (("S08", hawaii, 59.949, 330.051), ("S09", norway, 349.49, 2500.51)):
        n, g = zip(*rows)
        right = sum((x < 340) == (site == "S08") for x in g)
        print(site, len(n), min(n), max(n), f"{min(g):.3f}", f"{max(g):.3f}",
              sum(not lo <= x <= hi for x in g), right, len(n))
        rates.append(right/len(n))
    print("constructed sensitivity_S08 specificity_S09 balanced_pace balanced_archive",
          *rates, fmean(rates), 1.)
    print("pace only / plus count")
    print("S08", *supported([(k, .8*g, 1.2*g) for k, g in hawaii], norway))
    print("S09", *supported([(k, g/1.2, g/.8) for k, g in norway], hawaii))
    print("S08 field groups", len({r["field"] for r in records.values()}))


def signature(r):
    return (r["encounter"], *(float(r[k]) for k in ("start", "end", "delay_ms")))


def opinion(votes):
    if all(x in ("B", "C") for x in votes):
        return "positive"
    if all(x == "N" for x in votes):
        return "negative"
    return "other"


def labels(records):
    keys = defaultdict(list)
    for j, r in records.items():
        keys[signature(r)].append(j)
    votes = defaultdict(list)
    print("pictures waves wrong_clock no_unique_eligible_key joined")
    for wave in ("", "-second", "-third"):
        readers = [{int(r["number"]): r["verdict"].strip().upper()
                    for r in island("-judge"+wave+"-"+i)} for i in ("1", "2")]
        bad = lost = joined = 0
        for r in island("-key"+wave):
            if r["class"] != "coda" or r["kind"] != "coda":
                continue
            if wave != "-third" and r["encounter"] == "2017-10-28" and float(r["start"]) >= 77164:
                bad += 1
                continue
            match = keys[signature(r)]
            if len(match) != 1:
                lost += 1
                continue
            votes[match[0]].append(opinion([d[int(r["number"])] for d in readers]))
            joined += 1
        print(wave or "first", bad, lost, joined)
    verdict = {j: x[0] if len(set(x)) == 1 else "conflict" for j, x in votes.items()}
    print("joined distinct positive negative uncertain conflict", len(verdict),
          *(sum(v == k for v in verdict.values()) for k in ("positive", "negative", "other", "conflict")))
    return verdict


def matched(records, verdict):
    pulse = {int(r["row"]): float(r["quality"]) for r in table("who-clicks/codas-voices.csv")}
    for j, r in records.items():
        if j in pulse:
            r["pulse"] = r["context"]+log1p(pulse[j])/4
    pos, neg = [sorted(j for j in verdict if verdict[j] == v) for v in ("positive", "negative")]
    groups = lambda ids: {records[j]["field"] for j in ids}
    print("proxy groups positive negative both", len(groups(pos)), len(groups(neg)), len(groups(pos)&groups(neg)))
    print("with pulse positive negative", len(set(pos)&pulse.keys()), len(set(neg)&pulse.keys()))
    pairs = []
    for i in pos:
        a = records[i]
        options = []
        for j in neg:
            b = records[j]
            if b["field"] != a["field"] or b["n"] != a["n"]:
                continue
            ratio = b["tempo"]/a["tempo"]
            if .8 <= ratio <= 1.2:
                options.append((abs(log(ratio)), j))
        if options:
            _, j = min(options)
            neg.remove(j)
            pairs.append((a, records[j]))
    print("set pairs fields | score wins ties ranking omit_low omit_high")
    for mode in ("all", "common"):
        dataset = [pair for pair in pairs if mode == "all" or all("pulse" in r for r in pair)]
        fields = {x["field"] for x, _ in dataset}
        print(mode, len(dataset), len(fields))
        if not dataset:
            continue
        for k in (("rhythm", "context") if mode == "all" else ("rhythm", "context", "pulse")):
            by = [(x["field"], float(x[k] > y[k])+.5*(x[k] == y[k])) for x, y in dataset]
            wins = sum(v == 1 for _, v in by)
            ties = sum(v == .5 for _, v in by)
            omitted = [fmean(v for g, v in by if g != keep) for keep in fields] if len(fields)>1 else []
            print(k, wins, ties, f"{fmean(v for _, v in by):.5f}",
                  f"{min(omitted):.5f} {max(omitted):.5f}" if omitted else "unavailable")


def alarm():
    minutes = island("-false-alarms-minutes")
    judges = [r for r in island("-false-alarms-judged") if r["group"] == "false alarm check: rule"]
    places = {r["place"] for r in minutes}
    assert {r["place"] for r in judges} <= places
    print("away minutes alerts judged accepted rejected other places unconditional conditional / h")
    bounds = []
    for skip in [None, *sorted(places)]:
        m = [r for r in minutes if r["place"] != skip]
        alerts = sum(int(r["rule"]) for r in m)
        labels = Counter(opinion([r["judge_1"], r["judge_2"]]) for r in judges if r["place"] != skip)
        hours = len(m)/60
        low, high = labels["negative"]/hours, (alerts-labels["positive"])/hours
        if skip is None:
            print(len(m), alerts, len(judges), labels["positive"], labels["negative"], labels["other"],
                  len(places), f"0..{alerts/hours:.5f}", f"{low:.5f}..{high:.5f}")
        else:
            bounds.append((low, high))
    print("omit a place low and high ranges", *(f"{min(x):.5f}..{max(x):.5f}" for x in zip(*bounds)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    may()
    data = candidates()
    confounding(data)
    matched(data, labels(data))
    alarm()
