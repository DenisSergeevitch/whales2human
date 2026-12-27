"""T-3326. Which of the original 24 cases have two measured arrival times on both instruments?"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import recount
import score
from return_score import recording
from return_wave import raw_times, recurrence
from returns import HZ, RELAX, alternatives, echoes, load_rays, pace, ratio


def run(folder, flac):
    for path, sha in zip(
        (HERE.parent / "adeon/lander.py", audio.T / "recorders.csv", audio.T / "moved.csv"),
        re.findall(r"[a-f0-9]{64}", (HERE / "audio-plan.md").read_text()),
        strict=True,
    ):
        audio.check(path, sha)
    sys.path.insert(0, str(HERE.parent / "adeon"))
    import lander

    score.verify(folder)
    cases = recount.checked(folder)
    tables = [score.load(folder, s) for s in score.IDS]
    views = [load_rays(folder, s, {key[1 + 2 * j] for key, _ in cases}) for j, s in enumerate(score.IDS)]
    target = {}
    positions = []
    print(
        "case W   Wgap   Rgap     ratio flip    Wpace Rspan  WrawGap WrawP   returns repeats   W alternatives   R hits"
    )
    for n, (key, (rzero, pair, _)) in enumerate(cases, 1):
        names = key[1], key[3]
        wi = int(key[4] == "384")
        unit = (384, 705)[wi]
        name = names[wi]
        start = tables[0][0][names[0]][0] + int(key[2]) * 60
        wzero = (start - tables[wi][0][name][0]) * HZ
        tracks, _ = score.minute(tables[wi][1][name], wzero)
        ids = list(map(int, key[5].split("/")))[::2]
        triples = []
        for m, i in zip(pair, ids, strict=True):
            triple = tuple(z.t + wzero for z in tracks[i][m.i - 1 : m.i + 2])
            if triple[1] != m.witness + wzero:
                raise ValueError("wrong track")
            triples.append(triple)
        (a, p), (b, q) = sorted(zip(triples, pair), key=lambda ab: ab[0][1])
        x = b[1] - a[1]
        f = flac / f"AMAR{key[4]}.{names[1 - wi]}.flac"
        if f not in target:
            pins = {s.split()[1]: s.split()[0] for s in (HERE / "audio.sha256").read_text().splitlines()}
            audio.check(f, pins[f.name])
            target[f] = audio.picks(f, lander)[2]
        t, angle = target[f]
        hits = []
        details = []
        sizes = []
        for m in (p, q):
            mask = (abs(t - rzero - m.centre) <= 32) & (abs(score.angle(angle, m.bearing)) <= 60)
            details.append("/".join(map(str, t[mask])) or "-")
            sizes.append(str(int(mask.sum())))
            hits.append(int(t[mask][0]) if mask.sum() == 1 else None)
        y = None if None in hits else hits[1] - hits[0]
        if y is not None or any(int(v) > 1 for v in sizes):
            positions.append((n, a[1], b[1], *details))
        if y == 0:
            raise ValueError("same peak")
        span = ratio(p.flanks[1] - p.flanks[0], q.flanks[1] - q.flanks[0], 16, 1415 / 1385)
        signal = recording(flac, name, unit)
        observed = raw_times(signal, a + b)
        check = echoes(views[wi][name], (868, 900)[wi], False)
        extra = sum(check(t[1]) is not None for t in (a, b))
        repeats = recurrence(signal, a[1], b[1])[4]
        measured = (
            f"{y:6}        {int(ratio(x, abs(y)))}    {int(y < -32)}" if y is not None else "     -        -    -"
        )
        rw = (
            f"{observed[4] - observed[1]:7}     {int(pace(observed[:3], observed[3:]))}"
            if observed
            else "      -     -"
        )
        alt = "".join(
            str(int(alternatives(views[wi][name], a, b, c) or alternatives(views[wi][name], b, a, c))) for c in RELAX
        )
        print(
            f"{n:4} {unit} {x:6} {measured}        {int(pace(a, b))}     {int(span)}  {rw}         {extra}      {repeats}              {alt}      {'/'.join(sizes)}"
        )

    print("Unique pairs and ambiguous peaks, file samples: case W-A W-B R-A R-B")
    for row in positions:
        print(*row)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
