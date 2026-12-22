"""How sensitive is T-176 (alternating voices) to the non-focal table-IPI error profile?

Imports experiments/alternating_voices.py (merged on main) unchanged, links
the pinned 144 windows, and re-labels them (supported / discordant /
unresolved) after perturbing the coda IPI of S19A rows with Focal 0
(table -> plausible truth). Also reports the published labels and how many
of the linked windows contain a non-focal call at all.

Error model (post-review correction 2026-12-22): --model takes the JSON
written by audio_ipi_errors.py (measured sw061b profile: error probability
tied to the table value, measured ratios), with --ceiling for "every value
at or below the edge wrong". --model uniform is the pre-review model
(rate RATE on every non-focal value, half doubled, half divided by
U(0.64, 0.91)), kept only as an unrealistic worst case.

    python -I experiments/audio_ipi_bound_t176.py --s01 dialogues.csv --s19a retagged.csv --model "$Q/error-model.json" [--ceiling]
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", default=str(__import__("pathlib").Path(__file__).resolve().parent))
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--draws", type=int, default=500)
    ap.add_argument("--model", required=True, help="error-model JSON from audio_ipi_errors.py, or 'uniform'")
    ap.add_argument("--ceiling", action="store_true", help="every value at or below the edge is wrong")
    ap.add_argument("--rate", type=float, default=0.225, help="uniform model only: non-wearer error rate")
    a = ap.parse_args()
    sys.path.insert(0, a.code)
    from pathlib import Path
    import alternating_voices as av
    import audio_ipi_errors as ae
    model = ae.load_model(a.model, rate=a.rate, ceiling=a.ceiling)
    print(f"error model {model.describe()}")
    windows = av.selected(Path(a.s01))
    index = defaultdict(list)
    for _, r in av.rows(Path(a.s19a), av.S19A):
        index[r["REC"], D(r["TsTo"])].append(r)
    linked = []
    for w in windows:
        why, full, _ = av.link(w, index)
        if full is None:
            continue
        rws = [index[(w.rec, c.start)][0] for c in w.calls]
        linked.append((w, full, rws))
    lab0 = Counter(av.label(v) for _, v, _ in linked)
    nf = sum(any(r["Focal"] == "0.0" for r in rws) for _, _, rws in linked)
    print(f"linked windows {len(linked)}; published labels {dict(lab0)}; windows with a non-focal call {nf}")
    rng = random.Random(20261221)
    tally = defaultdict(list)
    table = {}
    for _, vals, rws in linked:
        for v, r in zip(vals, rws):
            table.setdefault(id(r), float(v))
    for _ in range(a.draws):
        fac = {}
        for _, _, rws in linked:
            for r in rws:
                k = id(r)
                if k in fac:
                    continue
                f = D(1)
                if r["Focal"] == "0.0":
                    q = model.draw(table[k], rng)
                    if q is not None:
                        f = D(1) / D(str(round(q, 4)))
                fac[k] = f
        pert = [tuple(v * fac[id(r)] for v, r in zip(vals, rws)) for _, vals, rws in linked]
        c = Counter(av.label(v) for v in pert)
        c.update(f"partition {av.partition(v)}" for v in pert)
        for k in ("supported", "discordant", "unresolved", "partition AABB", "partition ABBA"):
            tally[k].append(c[k])
    alt = [x + y for x, y in zip(tally["partition AABB"], tally["partition ABBA"])]
    print(f"  draws with an alternative partition in any window: {sum(x > 0 for x in alt)} of {a.draws} "
          f"(max {max(alt)} windows)")
    for k, v in tally.items():
        v.sort()
        print(f"  {k}: published {lab0[k]}, perturbed median {v[len(v) // 2]} "
              f"(2.5-97.5 % {v[int(.025 * len(v))]}-{v[int(.975 * len(v)) - 1]})")
    # null: if every window were truly role-consistent, how many would contain at least one wrong
    # non-focal view under the model (each probability tied to that view's table value)?
    def p_any(rws):
        q = 1.0
        for r in {id(r): r for r in rws}.values():
            if r["Focal"] == "0.0":
                q *= 1 - model.p(table[id(r)])
        return 1 - q
    exp = sum(p_any(rws) for _, _, rws in linked)
    print(f"  windows expected to contain >= 1 wrong non-focal value: {exp:.1f} of {len(linked)}")
    for lab in ("supported", "discordant", "unresolved"):
        g = [rws for _, v, rws in linked if av.label(v) == lab]
        nf_views = [r for rws in g for r in rws if r["Focal"] == "0.0"]
        e_wrong = sum(model.p(table[id(r)]) for r in nf_views)
        print(f"  {lab} windows: {len(g)}, non-focal views {len(nf_views)}, expected wrong {e_wrong:.1f}, "
              f"expected windows with >= 1 wrong {sum(p_any(rws) for rws in g):.1f}")


if __name__ == "__main__":
    main()
