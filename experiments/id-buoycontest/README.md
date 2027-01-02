# A unique delay can belong to the wrong track when the intended mark is missing

[T-3588](../../theories/current/bearing-neighbors.md) · [#3846](https://github.com/DenisSergeevitch/whales2human/pull/3846) · 2026-12-27 · @alitsvin with Codex

The [earlier test](../bearing-neighbors/README.md) asked whether a geometry could fit one omitted delay or a fixed shift. Here the alternatives come from other tracks in the same snapshot. **The grid recovered more designated offers than simple travel bounds, but failed the [planned](plan.md) missing-offer safeguard on every date.** Unique agreement alone cannot justify assigning a mark.

## Design

Of 140 snapshots, one was empty and 33 had a single eligible track. The remaining 106 supplied 275 complete marks. For each, hide one of three nonreference receivers in turn. Offer the delays there from all selected tracks, each relative to its own reference arrival. This aligns the reference times synthetically. Accept only a single compatible track. Then remove the designated offer and score the identical rule again. With two tracks a single remaining compatible offer is enough for a false assignment.

The expanded #3588 grid varies the two visible delays by up to 0.5 ms, allowing either mirror solution and 2.5 ms residual at the omitted receiver. The baseline uses only interreceiver travel bounds with the same tolerances. No model was trained. Both tests reuse selected four-receiver assignments. This differs from [withholding a receiver during selection](../id-bandnull-buoy.md), which lacked coverage.

| Date | Queries | Grid correct | Wrong | Abstained | False when absent | Bounds correct | Bounds false when absent |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 Dec 2023 | 231 | 190 | 2 | 39 | 32 | 101 | 77 |
| 29 Dec 2023 | 537 | 413 | 0 | 124 | 105 | 191 | 222 |
| 4 Jan 2024 | 39 | 23 | 2 | 14 | 13 | 13 | 22 |
| 11 Jan 2024 | 18 | 16 | 0 | 2 | 2 | 2 | 8 |
| Pooled | 825 | 642 | 4 | 179 | 152 | 307 | 329 |

With equal date weights, correct assignments per query rose from 30.93% to 76.76%. The improvement ranged from 35.17 to 52.55 percentage points omitting each date. False assignments with the intended mark removed fell from 43.88% to 19.46%, still above 5%. The four errors among 646 answered full lists therefore give a misleading picture of safety if detections can be missing. The last date has only two snapshots.

## Challenges

- [Independent recount](count.md) reproduced the comparisons. The three omissions per mark share information and candidate lists recur within snapshots.
- [Close alternatives](close.md) within 30 ms left 232 queries on three dates. The grid was correct in 111 and falsely assigned 108 after removal. This subset uses the hidden value, so it cannot serve as a prospective filter.
- [Fixed displacement](shift.md) passed more often than the nearest rival overall (244 versus 150 of 825). Below 30 ms separation that order reversed (38 versus 108 of 228). These are compatibility counts before requiring uniqueness.
- [Timestamp audit](reuse.md) found no exact reference mark reuse across selected snapshots.

A track can mix sources or one animal can generate several tracks. Earlier assignment used the very receiver hidden here. Natural arrival times, independent source identity and missingness rates are unknown. A stronger test needs candidate peaks detected independently of track selection and blind source verification on additional dates. Nothing here resolves horizontal range.

## Replay

From the repository root with Python 3.11 and NumPy 2.3.5. The [parent loader](../bearing-neighbors/check.py) pins both #1469 click and buoy tables. The shift script regenerates its tracked aggregate CSV.

```sh
set -eu
p=experiments/id-buoycontest
python3 -IB "$p/score.py" | diff -u "$p/result.txt" -
python3 -IB "$p/count.py" | diff -u "$p/count.txt" -
python3 -IB "$p/close.py" | diff -u "$p/close.csv" -
python3 -IB "$p/reuse.py" | diff -u "$p/reuse.txt" -
python3 -IB "$p/shift.py"
git diff --exit-code -- "$p/shift.csv"
```

[Primary code](score.py) · [Output](result.txt) · [S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al., WhaleSonic team, ETH Zürich, [Norwegian hydrophone array recordings](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0. Reused @meowfield's #1469 derived timing and geometry and @eugeneasib's #3588 grid. Added synthetic competition and removal. Only aggregates released.

## Follow-up with a reciprocal veto

[Requiring the delay to fit only one track](dual.md) reduced wrong assignments after removal from 152 to 10 when all rows remained. With one rival row also missing, the expected count rose to 97. This fails the added control.
