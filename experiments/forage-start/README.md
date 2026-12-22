# Replay the search-to-buzz forecast

[Plan](plan.md) · [Verdict](../../theories/failed/forage-start.md).
Run from the root with uv, CPython 3.12.8 and two original files outside
the checkout. No manual assignments. The parser warns about POSIXct
and returns Unix seconds, checked against elapsed time and the four
recording origins. Both SHA-256 values are checked in score.py.

```sh
D=$(mktemp -d)
uv venv "$D/env" --python 3.12.8
uv pip install --python "$D/env/bin/python" numpy==2.3.5 scipy==1.16.3 rdata==1.1.0 pandas==2.3.3 xarray==2026.12.0
curl -fsSL https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv -o "$D/trains"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/minutes"
"$D/env/bin/python" -I experiments/forage-start/score.py "$D" --rows > "$D/log"
grep -v '^row' "$D/log"
"$D/env/bin/python" -I experiments/forage-start/check.py "$D"
```

Expect mean gains −.00281709, −.00299200 and −.00151864 in order.
Each row lists B tag, seconds from deployment-day UTC midnight, target,
cue, stale cue, baseline/recent/stale probabilities and their squared
errors. The check scans source intervals with decimal arithmetic for
all scored rows and recomputes gains from rounded baseline probabilities.
It checks neither omitted rows nor model fitting. Fresh downloads gave
byte-identical logs locally.

## Credit and use

[S299R](../../SOURCES.md#s299r-regular-search-trains) follows [#360](https://github.com/DenisSergeevitch/whales2human/pull/360)
and [#292](https://github.com/DenisSergeevitch/whales2human/pull/292).
Saana Isojunno and colleagues, [Sperm whales exhibit variation in echolocation tactics with depth and sea state but not naval sonar exposures](https://doi.org/10.1111/mms.12890)
(2021 online). Credit 3S field crews for tags and the authors for
reviewing trains and assigning labels. Use only 2017 paired RC and BUZZ
intervals from [MaskingIndicators](https://github.com/Saana-I/MaskingIndicators/tree/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a).
Separate CSV terms unclear. No source material redistributed.

[Isojunno and colleagues, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(2020, CC BY 4.0) supply minute coverage, clocks, pressure, pitch,
fluke rate and acoustic history for the same four devices. Use
[S101C](../../SOURCES.md#s101c-clock-comparison) recording origins and
[Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times) deployment
bounds as in #360. The latter report is © TNO 2018. Reanalysis and
errors belong to @Oyshoboy with Codex.
