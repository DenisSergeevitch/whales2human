# The late search had no documented second record

[Follow-up plan](coverage-plan.md) · [Counts](coverage.csv) · [Original search](README.md) · T-1514 · @alitsvin with Codex

The first of the 1,615 late 248b queries starts **181.4 minutes after the last 248a minute**. Even extending the minute series by 60 seconds leaves a gap over three hours. The original bilateral rule failed as reported. Its late zero cannot measure recognition during simultaneous recording. Do not remove the failed half and claim a successful identification.

We aligned each list's depth to its own instrument's minute depths, without using the other tag's clicks. The [fit](fit.md) had median errors below 0.006 m, also on alternating held-out minutes. Shared pressure processing could explain such close agreement. The minute series have [9 h 22 min of uninterrupted overlap](gaps.md). The earlier shared-click clock gives [8.934 hours of overlapping list spans](bound.md). Neither span establishes continuous audio or explains why the lists end.

| Query | Groups | Other minute span | Any order match | Match within 2 s | Target shifted −60 / +60 s |
|---|---:|---:|---:|---:|---:|
| 248a early | 862 | 735 | 271 | 271 | 0 / 0 |
| 248a late | 951 | 951 | 348 | 348 | 0 / 0 |
| 248b early | 2291 | 1680 | 611 | 608 | 0 / 0 |
| 248b late | 1615 | 0 | 0 | 0 | 0 / 0 |

Counts use starts. Requiring a minute bracket no wider than 90 s, padding by one minute instead, or using the opposite click span gives the same coverage counts. Of 1,230 directional hits, 1,227 have a matching start within two seconds. The [separate check on the earlier shared-click clock](shift.md) places the three discrepancies over an hour away. That clock was informed by matching clicks. Counts in opposite directions reuse sounds and the searches include overlapping target windows. This is a timing diagnostic on one selected wearer, with no error estimate on new animals. The different-wearer counterexample in the original search remains.

## Replay

Use the [original environment and click file](README.md#replay) plus rdata 1.1.0 and pandas 2.3.3. Save [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) beside clall.txt in D. Credit [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025) and the 3S-2019-OPS teams. Reuse the minute table locally only. rdata warns about POSIX classes and returns numeric seconds. The [program](coverage.py) checks both digests. The clock grid follows [T-1514](../two-tags-one-whale/same_whale.py) with explicit interpolation bounds and first depth per distinct timestamp.

```sh
E=experiments/nor-control
C="$D/clall.txt"
M="$D/Supplementary_data.Rdata"
python3 -IB "$E/shares.py" "$C" "$M" | cmp - "$E/shares.txt"
python3 -IB "$E/coverage.py" "$C" "$M" | cmp - "$E/coverage.csv"
python3 -IB "$E/fit.py" "$C" "$M"
python3 -IB "$E/gaps.py" "$M"
python3 -IB "$E/bound.py" "$C"
python3 -IB "$E/shift.py" "$C"
git diff --exit-code -- "$E/fit.csv" "$E/gaps.csv"
```

Expect silent file comparisons and the span and shift counts above.
