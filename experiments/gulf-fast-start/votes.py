#!/usr/bin/env python3
"""Every vote in one line, to be looked up in the sound: recording, second, gaps, echo, way, what the eye said, and the whales that leave the surface around it.

    python3 votes.py > votes.csv
    python3 votes.py second > whole-votes.csv      the second round: every deep caller of the first question (1) and every vote by lot (2)
"""
import csv, datetime, pathlib, sys
import whale as w
from score import PLACES, delay, encounters, heard, key, load, votes

HERE = pathlib.Path(__file__).parent
table = lambda name: {r["call"]: r for r in csv.DictReader(open(HERE / name))}
W = csv.writer(sys.stdout, lineterminator="\n"); names = {}


def where(r):
    """Place, recording, second and time of a call, its gaps, and size and checksum of the file."""
    d = r["deployment"]; names.setdefault(d, {w.stamp(n): (n, b, m) for n, b, m in w.recordings(d)}); name, size, md5 = names[d][r["file"]]
    return [PLACES[d]["place"], PLACES[d]["depth_m"], name, f"{r['start']:.2f}", datetime.datetime.fromtimestamp(r["clock"], datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), r["gaps"], f"{r['first4']:.0f}", f"{r['clutter']:.1f}"], [size, md5]


def first():
    looks, ways, leaving = table("looks.csv"), table("ways.csv"), table("leaving.csv"); W.writerow("encounter kind place depth_m recording second utc gaps_ms first_four_ms clutter_db echo_ms echo_rise_db way ms_per_s echo_by_eye leaves_s leaves_s_by_eye bytes md5".split())
    for (e, kind), r in sorted(votes(encounters(load(HERE / "calls.csv")), {k: v["eye"] for k, v in looks.items()}).items()):
        k = key(r); way = ways.get(k, {}) if heard(r) else {}; a, b = where(r)
        W.writerow([e + 1, kind, *a, f"{delay(r):.1f}" if heard(r) else "", f"{r['rise']:.1f}" if heard(r) and r["rise"] is not None else "", way.get("way", "no echo"), way.get("speed", ""), looks[k]["echo"], leaving[k]["at"], leaving[k].get("eye", ""), *b])


def second():
    import second as q
    R = q.calls(); eye, saw = q.words(); ways = table("ways.csv") | table("whole-ways.csv"); W.writerow("question encounter kind place depth_m recording second utc gaps_ms first_four_ms clutter_db echo_ms way ms_per_s call_by_eye echo_by_eye bytes md5".split())
    for n, C in ((1, sorted(q.deep(R), key=lambda r: (r["encounter"], r["clock"]))), (2, [r for _, r in sorted(q.votes(R, eye).items())])):
        for r in C: a, b = where(r); W.writerow([n, r["encounter"] + 1, r["kind"], *a, "" if r["way"] == "no echo" else f"{delay(r):.1f}", r["way"], ways.get(key(r), {}).get("speed", "") if r["way"] != "no echo" else "", eye[key(r)], saw.get(key(r), "") if n == 2 else "", *b])


if __name__ == "__main__": second() if sys.argv[1:] == ["second"] else first()
