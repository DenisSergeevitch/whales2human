"""After the score, 2026-12-25: the planned rules of plan.md under two corrections that were open pull requests at that time.

    python3 -I after.py FOLDER

FOLDER holds two tables, each under its path in the repository of its pull request:
    experiments/lander-moved/tables/first-minutes.csv   of #2968 at commit f6763417: depths of 2018-2019 after the lander AMAR384 leaned
    experiments/whale-minutes/days.csv                  of #2986 at commit 244d303a: days whose clicks are most likely not from sperm whales

Both are read from outside the repository and checked by SHA-256. Rules, constants and seeds are those of updown_pace.py, which is
imported and not changed. Writes after.json. Nothing here has a vote on the verdict of the plan."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))          # with -I the folder of the script is not searched
import updown_pace as U  # noqa: E402

NAME = "corrected/first-minutes.csv"
PINS = {"experiments/lander-moved/tables/first-minutes.csv": "20f5547635dd91d52107ed0f779ec599284be777d1c057ffdaaac05463ca97d8",
        "experiments/whale-minutes/days.csv": "9cc276e27f70f18844a8f371503b96fb1a8743ef239b1168907f5d2c1e200df2"}


def rows(folder, name):
    raw = (Path(folder) / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        sys.exit(f"{name} in the folder is not the pinned version")
    head, *body = raw.decode().strip("\n").split("\n")
    return [dict(zip(head.split(","), b.split(","))) for b in body]


def equal_days(model):
    """How many days of equal weight the days of a model are worth: 1 / sum of squared shares (the rule of T-2716)."""
    return 1 / sum(v * v for v in model.leverage())


def added(T):
    """For the planned tracks, what results.json does not hold: equal days, and both other seasons without AMAR384 with an interval."""
    cols = U.columns(T)
    R = dict(equal_days=equal_days(U.Model(T, cols)),
             equal_days_by_season={s: equal_days(U.Model([t for t in T if t["season"] == s], cols)) for s in sorted({t["season"] for t in T})})
    m = U.Model([t for t in T if t["recorder"] != "AMAR384"], cols)
    R["without_AMAR384"] = dict(delta=m.fit(), tracks=len(m.T), equal_days=equal_days(m), **U.interval(m))
    return R


def look(T):
    """The planned score and its planned companions for one set of tracks."""
    cols = U.columns(T)
    main = U.Model(T, cols)
    delta = main.fit()
    R = dict(tracks=len(T), station_days=len(main.clusters), kinds={k: sum(t["kind"] == k for t in T) for k in ("down", "up", "level")},
             primary=dict(delta=delta, equal_days=equal_days(main), **U.interval(main)))
    rng, g = U.Rng(U.SEED_DECOY), main.reader()
    hits = sum(abs(sum(a * b for a, b in zip(g, U.rotate(main, rng)))) >= abs(delta) for _ in range(U.DECOYS))
    R["decoy_p"] = (1 + hits) / (1 + U.DECOYS)
    lev = main.leverage()
    heavy = sorted(range(len(lev)), key=lambda d: (-lev[d], main.clusters[d]))[:2]
    light = U.Model([t for t in T if t["day"] not in {main.clusters[d] for d in heavy}], cols)
    R["without_heaviest"] = dict(days=[main.clusters[d] for d in heavy], delta=light.fit(), **U.interval(light))
    R["seasons"] = {}
    for s in sorted({t["season"] for t in T}):
        m = U.Model([t for t in T if t["season"] == s], cols)
        R["seasons"][s] = dict(delta=m.fit(), tracks=len(m.T), equal_days=equal_days(m), **U.interval(m))
    R["zones"] = {}
    for z in ("upper", "lower"):
        m = U.Model(T, U.columns(T, zones=z))
        R["zones"][z] = dict(delta=m.fit(), up=sum(t["kind"] == "up" and (t["band"] >= U.ZONE) == (z == "lower") for t in T), **U.interval(m))
    sign = lambda v: (v > 0) - (v < 0)
    robust = R["decoy_p"] < 0.025 and sign(R["without_heaviest"]["delta"]) == sign(delta) and sum(sign(v["delta"]) == sign(delta) for v in R["seasons"].values()) >= 2
    q = R["primary"]
    R["verdict"] = "CONFIRMED" if not (q["lo"] <= 0 <= q["hi"]) and robust else "REFUTED" if -U.KSTAR < q["lo"] and q["hi"] < U.KSTAR else "INCONCLUSIVE"
    return R


def main(folder):
    U.verify()
    first = rows(folder, "experiments/lander-moved/tables/first-minutes.csv")
    # #2986 names a recorder like BLE2018-384 and a day like 20181107. Our recorder is AMAR384 and our day ble20181107.
    kind = {(r["recorder"][-3:], r["day"]): r["kind"] for r in rows(folder, "experiments/whale-minutes/days.csv") if r["recorder"].startswith("BLE")}
    mark = lambda t: kind.get((t["recorder"][-3:], t["day"][3:]), "absent")
    planned = U.tracks()
    table = U.table
    U.table = lambda name: first if name == NAME else table(name)
    moved = U.tracks()
    U.table = table

    a = {(t["recording"], t["whale"]): t for t in planned if t["season"] == "2018-2019"}
    b = {(t["recording"], t["whale"]): t for t in moved if t["season"] == "2018-2019"}
    both = sorted(set(a) & set(b))
    gap = sorted(abs(a[k]["depth"] - b[k]["depth"]) for k in both)
    marks = {}
    for day, m in sorted({(t["day"], mark(t)) for t in planned}):
        marks[m or "cannot tell"] = marks.get(m or "cannot tell", 0) + 1
    other = [t for t in planned if mark(t) == "other"]
    R = dict(note="after the score, no vote", tables=PINS, planned=added(planned), with_2968=look(moved),
             tracks_2018_2019=dict(planned=len(a), with_2968=len(b), in_both=len(both), same_kind=sum(a[k]["kind"] == b[k]["kind"] for k in both),
                                   same_band=sum(a[k]["band"] == b[k]["band"] for k in both), median_change_of_depth_m=gap[len(gap) // 2]),
             days_by_2986=marks, tracks_on_other_days={k: sum(t["kind"] == k for t in other) for k in ("down", "up", "level")},
             without_other_days=look([t for t in planned if mark(t) != "other"]),
             with_2968_without_other_days=look([t for t in moved if mark(t) != "other"]))
    (HERE / "after.json").write_text(json.dumps(R, indent=1, sort_keys=True) + "\n")

    q = R["tracks_2018_2019"]
    print("AFTER THE SCORE, NO VOTE")
    S = R["planned"]
    v = S["without_AMAR384"]
    print(f"planned tables, added: the days are worth {S['equal_days']:.1f} equal days (" + ", ".join(f"{s} {e:.1f}" for s, e in S["equal_days_by_season"].items()) + ")")
    print(f"  without AMAR384: {v['delta']:+.4f} ({v['lo']:+.4f} to {v['hi']:+.4f}), {v['tracks']} tracks, worth {v['equal_days']:.1f} equal days")
    print(f"#2968: tracks of 2018-2019: {q['planned']} planned, {q['with_2968']} with its depths, {q['in_both']} in both; of these {q['same_kind']} keep down, up or level and "
          f"{q['same_band']} keep their 50 m band; depth changes by {q['median_change_of_depth_m']:.1f} m in the middle")
    k = R["tracks_on_other_days"]
    print("#2986: our station-days by its mark: " + ", ".join(f"{m} {n}" for m, n in sorted(R["days_by_2986"].items())) + f"; on days marked other: down {k['down']}, up {k['up']}, level {k['level']}")
    for name, key in (("with the depths of #2968", "with_2968"), ("without the days #2986 marks other", "without_other_days"), ("both", "with_2968_without_other_days")):
        S = R[key]
        p, k = S["primary"], S["kinds"]
        print(f"{name}: {S['tracks']} tracks (down {k['down']}, up {k['up']}, level {k['level']}) on {S['station_days']} station-days, worth {p['equal_days']:.1f} equal days")
        print(f"  up less down: {p['delta']:+.4f} ({p['lo']:+.4f} to {p['hi']:+.4f}); decoy p {S['decoy_p']:.4f}; by the rule of the plan {S['verdict']}")
        w = S["without_heaviest"]
        print(f"  without {' and '.join(w['days'])}: {w['delta']:+.4f} ({w['lo']:+.4f} to {w['hi']:+.4f})")
        for s, v in S["seasons"].items():
            print(f"  {s}: {v['delta']:+.4f} ({v['lo']:+.4f} to {v['hi']:+.4f}), {v['tracks']} tracks, worth {v['equal_days']:.1f} equal days")
        for z, v in S["zones"].items():
            print(f"  {'above 600 m' if z == 'upper' else '600 m and deeper'}: {v['delta']:+.4f} ({v['lo']:+.4f} to {v['hi']:+.4f}), {v['up']} tracks going up")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
