# The 2% budget holds on pooled one-step panels

[Plan](id-daycontrol-plan.md) · [Code](id_daycontrol.py) · [Counts, precision and coverage by date](id-daycontrol.csv)

On every eligible static two-track query, apply the opposite site's
[training-only gate](id-daygate-plan.md) to the same Weight fit.
The calibrated cutoff is stricter on BLE and looser on SAV. An issue
is any assigned track. A false issue here means assigning a track
when the supplied reference is outside the list.

| Static sample | Queries | Hits / issued at .95 | Hits / issued calibrated | Coverage .95 → calibrated | False issues .95 → calibrated |
|---|---:|---:|---:|---:|---:|
| BLE | 3,956 | 2,375 / 2,379 | 1,874 / 1,875 | 60.1% → 47.4% | 1 → 0 of 194 |
| SAV | 2,660 | 647 / 648 | 1,542 / 1,546 | 24.4% → 58.1% | 1 → 1 of 133 |
| Original pooled | 6,616 | 3,022 / 3,027 | 3,416 / 3,421 | 45.8% → 51.7% | 2 → 1 of 327 |
| Extra BLE | 10,939 | 4,099 / 4,128 | 3,002 / 3,013 | 37.7% → 27.5% | 3 → 2 of 192 |

**No panel exceeds 2% here.** Two individual dates do under calibration,
17 April 2019 (1/36, [flagged SAV day](id-bandcopy-adeondays.md))
and 26 January 2020 (2/85). Overlapping histories and scarce absences
limit inference. The extra BLE gate gives up 1,097 hits for one fewer
false issue on absent targets.

All 2,292 block starts matched a static row by file and target index,
including the reference and both decisions. At step one, original hits
rose from 387/387 issued to 427/428 and extra BLE hits fell from 529/534
to 397/399. Neither rule issued on any of the 45 original or 35 extra
unseeded starts. Thus the later false issues in the [feedback replay](id-daygate-plan.md)
cannot be attributed to the very first decision on an absent target.
These starts are a subset of the static rows. Later targets differ in
eligibility, selection and history, so a change in rates cannot identify
feedback as its cause. All references remain offline inferred tracks.

## Replay

After [day gate](id_daygate.py) writes both private logs, use the same
[pinned #1584 helper](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id_many.py)
and input directories. The script verifies the helper and [query caches](id-bandcopy-adeondays-cache.csv),
refits only the original full training-site models and reads thresholds
at full precision from the sorted calibration logs. Blank ratios have
zero denominators.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB experiments/id_daycontrol.py ../research-id-many/experiments ../inputs
```
