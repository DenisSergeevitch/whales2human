"""A control for when.py: the same test for dolphins that have a monthly map by the same makers and clicks in the same table. control-plan.md says what is counted

    python3 control.py months FOLDER                 clicks by month -> control-*-months.csv. FOLDER: the tables of doi.org/10.6076/D1WS32, a copy at zenodo.org/records/10017459
    python3 control.py maps RISSO COMMON             the maps -> control-*-maps.csv. The Rasters folders of the two species, seamap.env.duke.edu/models/Duke/EC. Needs rasterio
    python3 control.py score                         the count of the plan
    python3 control.py seasons                       looked at after it: season by season, heard and on the map
    python3 control.py made                          made-up animals whose answer is known

months, score and seasons with the word mended behind them: without the days for which the table has no data, see when.py

Needs numpy and pandas"""

import pathlib
import sys

import numpy as np

import when

# name -> tables of clicks, map. The first is the control, the others stand beside it
ANIMALS = {"Risso's dolphin, click Gg1": (("RissoGg1",), "risso"), "Risso's dolphin, Gg1 or Gg2": (("RissoGg1", "RissoGg2"), "risso"), "common dolphin": (("ShortBeakedCommonDolphin",), "common")}
CLICKS, LEAST = 50, 1 / 500  # clicks in a piece of five minutes that make it one with dolphins, mean of the monthly shares from which on a place counts
CONTROL = next(iter(ANIMALS))


def file(animal, what):
    return f"control-{ANIMALS[animal][1]}-maps.csv" if what == "maps" else f"control-{'-'.join(ANIMALS[animal][0]).lower()}-months"


def months(folder):
    for animal, (tables, _) in ANIMALS.items():
        when.months(*(pathlib.Path(folder) / f"{t}_5minBin.csv" for t in tables), clicks=CLICKS, name=file(animal, "months"))


def maps(risso, common):
    when.maps(risso, "control-risso-maps.csv")
    when.maps(common, "control-common-maps.csv")


def load(animal, **how):
    heard, density, region = when.load(**how, tables=(file(animal, "months"), file(animal, "maps")))
    return keep(heard), density, region


def keep(heard):
    """The places where the animal is heard often enough"""
    return {p: y for p, y in heard.items() if np.mean(list(y.values())) >= LEAST}


def answer(heard, density, region):
    """The rule of control-plan.md, and its number"""
    t = when.timing(heard, density, region)
    t = t[t.chart.notna()]
    if t.region.nunique() < 2:
        return "INCONCLUSIVE, fewer than two regions", np.nan
    a = when.even(t).chart
    if a < 0.3:
        return "THRESHOLD NOT REACHED", a
    return "PASS" if all(when.even(t[t.region != r]).chart > 0 for r in t.region.unique()) else "DEPENDS ON A REGION", a


def show(animal, heard, density, region):
    t = when.timing(heard, density, region)
    if t.empty:
        return print(f"{animal.upper()}: heard too little at every place")
    said, _ = answer(heard, density, region)
    print(when.line(f"{animal.upper()}, {len(heard)} places", when.even(t)) + f"   {t.chart.notna().sum()} of {len(t)} years have a rank correlation: {said}")
    for r, x in t.groupby("region", sort=False):
        v = when.even(x)
        print(when.line(f"   {r}, " + ", ".join(f"{p} {np.mean(list(heard[p].values())):.1%}" for p in dict.fromkeys(x.place)), v))
    size = when.pd.DataFrame([(region[p], *when.size(y, density[p])) for p, y in heard.items()]).groupby(0).mean().mean()
    turned = [when.even(when.timing(heard, {p: np.roll(d, s) for p, d in density.items()}, region)).chart for s in range(12)]
    print(f"   strongest season by the other years: heard {size[1]:.2f}, map {size[3]:.2f}. Weakest: heard {size[2]:.2f}, map {size[4]:.2f}. The map later by 0 to 11 months: " + " ".join(f"{x:+.2f}" for x in turned) + f", the true calendar is number {1 + sum(x > turned[0] for x in turned)}")


def score():
    sperm, density, region = when.load()
    for animal in ANIMALS:
        data = load(animal)
        print("THE CONTROL" if animal == CONTROL else "BESIDE IT")
        show(animal, *data)
        if animal == CONTROL:
            for name, how in (("the cell of the recorder alone", dict(radius="cell")), ("20 km", dict(radius="km20"))):
                print(f"   {name}: {answer(*load(animal, **how))[1]:+.2f}")
        show("sperm whales at the same places", {p: sperm[p] for p in data[0]}, density, region)
    print("ANSWER by the rule of control-plan.md:", *answer(*load(CONTROL)))


def seasons():
    print("LOOKED AT AFTER THE COUNT. Heard and (on the map within 10 km), as multiples of the mean of the year at the place. Places with one year or more")
    for animal in (CONTROL, "common dolphin"):
        heard, density, region = load(animal, least=1)
        wide = [load(animal, least=1, radius=r)[1] for r in ("km50", "km100")]
        print(animal)
        north = {}
        for p, ys in heard.items():
            h, d = {s: np.mean([when.ratios(a)[s] for a in ys.values()]) for s in when.SEASONS}, when.ratios(density[p])
            print(f"   {region[p]:<7}{p:<21}" + "  ".join(f"{s} {h[s]:.2f} ({d[s]:.2f})" for s in when.SEASONS) + "   spring year by year " + " ".join(f"{when.ratios(a)['spring']:.2f}" for a in ys.values())
                  + ", on the map within 50 and 100 km " + " ".join(f"{when.ratios(w[p])['spring']:.2f}" for w in wide))
            if region[p] == "north":
                north[p] = [when.ratios(a)["spring"] for a in ys.values()]
        print(f"   north: more than the mean heard in spring in {sum(x > 1 for v in north.values() for x in v)} of {sum(map(len, north.values()))} recorder-years, on the map at {sum(when.ratios(density[p])['spring'] > 1 for p in north)} of {len(north)} places")


def made():
    rng, x = np.random.default_rng(3), 2 * np.pi * np.arange(12) / 12
    region = dict(zip("abcdef", ("north", "north", "middle", "middle", "south", "south")))
    density = {p: 1 + 0.4 * np.cos(x - i) for i, p in enumerate(region)}
    year = lambda d, loud=1.0: {y: loud * np.maximum(d + rng.normal(0, 0.1, 12), 0) for y in range(2)}
    right, wrong = {p: year(d) for p, d in density.items()}, {p: year(np.roll(d, 6)) for p, d in density.items()}
    some = lambda *names: {p: right[p] for p in names}
    flat = {y: np.full(12, 0.5) for y in range(2)}
    against = {p: {y: next(v for v in (rng.permutation(density[p]) for _ in range(9999)) if -0.3 < when.rho(v, density[p]) < -0.1) for y in range(2)} for p in "cd"}
    for name, heard, said in (("all right", right, "PASS"), ("all wrong", wrong, "THRESHOLD NOT REACHED"), ("two regions", some("a", "b", "c", "d"), "PASS"), ("one region", some("a", "b"), "INCONCLUSIVE, fewer than two regions"), ("nobody heard", {}, "INCONCLUSIVE, fewer than two regions"),
                              ("two regions, one against", some("a", "b") | against, "DEPENDS ON A REGION"), ("one region wrong", right | {p: wrong[p] for p in "ab"}, "THRESHOLD NOT REACHED"), ("two regions, one flat", some("a", "b") | {"c": flat, "d": flat}, "INCONCLUSIVE, fewer than two regions"), ("one flat year", right | {"a": {0: right["a"][0], 1: flat[0]}}, "PASS")):
        got = answer(heard, density, region)
        print(f"   {name:<24} {got[0]} {got[1]:+.2f}")
        assert got[0] == said
    assert list(keep({"a": {0: np.full(12, 0.001)}, "b": {0: np.full(12, 0.003)}})) == ["b"]


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if "mended" in rest:
        rest.remove("mended")
        when.mended = "-mended"
    todo = {("months", 1): months, ("maps", 2): maps, ("score", 0): score, ("seasons", 0): seasons, ("made", 0): made}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
