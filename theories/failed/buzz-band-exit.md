# T-1596 · A buzz gave poor advice about staying in a depth band

@AlexandrYZ with OpenAI Codex · [#1596](https://github.com/DenisSergeevitch/whales2human/pull/1596)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/fea238a91164cb648df1ae5fab50d8ac0de339aa/experiments/buzz-band-exit-plan.md)

**Retire the five-point reduction.** A feeding buzz might mark a productive
layer where a second whale keeps searching. Yet lowering the predicted
chance of leaving its own recent depth range made forecasts worse on
three of four separate 2019 recording dates. This tests the next depth
sample, unlike [levelling off](buzz-level.md) or [another buzz](../current/buzz-history.md).
A whale can turn within the band or leave and return between samples.

## Transfer to four other encounters

At minute boundary t, take B's depth now and one, two and three minutes
ago. An exit means the next minute's first depth is strictly above or
below all four. Find the 50 nearest earlier-collection examples using
the [fixed scales](../../experiments/buzz-band-exit-plan.md), breaking
ties by training order. Their exit fraction is the baseline. It uses both
depths, B's three steps and preceding buzz flag, and A's step up to
the start of its cue minute. If A had a marked feeding buzz in the latest
minute ending at least 15 seconds before t, subtract .05 down to zero.
The offline control rotates that flag by one eligible opportunity within
each ordered pair, wrapping around. This changes 856 flags and can retain
long runs. The control can bridge gaps in coverage.

Mean squared probability error (Brier, lower is better), both directions
pooled within date. Each date carries one vote.

| 2019 date | Tags | Forecasts | Baseline | Buzz | Rotated |
|---|---|---:|---:|---:|---:|
| Aug 29 | 241a/b | 1,966 | .180829 | .179335 | .179544 |
| Sep 2 | 244a/245a | 588 | .173088 | .174507 | .173572 |
| Sep 12 | 255b/c | 939 | .107403 | .111990 | .111297 |
| Sep 16 | 259a/b | 476 | .159021 | .159828 | .159084 |
| Equal dates | | 3,969 | .155085 | .156415 | .155874 |
| Without Aug 29 | | 2,003 | .146504 | .148775 | .147984 |

The only winning date was the largest. Buzz minus baseline ranged from
−.001494 to +.004587 across four clusters. With A's test timestamps
moved −15 seconds the three means were .154953/.156011/.155869
(3,971 forecasts), with +15 seconds .155535/.156533/.155978 (3,966).
These are stress tests with eligibility recomputed, not measured clock
bounds. The planned comparison failed at all three settings.

B exited 911/1,177 times after a marked buzz and 2,019/2,792 otherwise.
Example using zero-based chronological tag rows, 255b row 69 had a buzz
and 255c at row 18 was assigned .64 by history. The adjustment dropped
that to .59 and the next depth fell outside. **Post hoc** in 794 of the
911 cued exits, B at t was already outside the preceding three samples'
range. Among cued minutes without that prior movement, 117/223 still
exited. These overlapping minutes cannot establish an opposite response.
The independent recount uses a fixed phase offset per pair and shifted
columns directly on S160W. It matches all eight directional counts and
targets in aggregate. It does not refit the predictor.

## Coverage and limits

We reused [#339's](buzz-copy.md) checked loader. Fit only on
[Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
on 2005-07-18 (199abc, 4,457 ordered pair-minutes), 2017-07-01
(182ab, 556) and 2017-07-05 (186ab, 536). Of 10,005 possible training
rows, 40 lacked a B window, 2,585 lacked aligned A history, 1,830
failed baseline session coverage and one lacked finite data. Of 8,774
test rows the same exclusions were 32, 3,407, 1,366 and zero. We require
baseline status through follow-up as a retrospective coverage condition.
No future depth enters the forecast. No extrapolation beyond A's grid.

[Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied the separate test recordings. No other views, double tags,
partial dates or Dominica data. These encounters have prior published
analyses. This exploratory split separates recordings, without assuming
new individuals. Deployment labels, source baseline masks, pressure and
wearer buzz annotations support the pairing. We rely on those assignments
without independently verifying attachment, echoes, clipping or competing
sources. Minute summaries lack direct arrival times, path delays and
clock drift bounds. A marked start can precede the forecast even if B's
movement began earlier. A zero means no marked start. Hearing, separation
and prey distribution remain unknown. Next test on new synchronized tags
with verified arrivals, matching pre-arrival depth trend and prey layer.

## Reproduce

Python 3.12, no manual selections. S148M CC BY 4.0 and S160W pinned study
repository with no separate data license identified. Both original files
are SHA-256 checked against [#339](../../experiments/buzz_copy.py).

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
uv venv "$D/env" --python 3.12
P="$D/env/bin/python"
uv pip install --python "$P" numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
"$P" -I experiments/buzz_band_exit.py "$D"
"$P" -I experiments/buzz_band_check.py "$D"
```

Expect the means above and final recount line 3969 2930 1177 911
(forecasts, exits, cued forecasts, cued exits).
