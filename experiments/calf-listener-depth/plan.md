# Plan · After a companion coda, does the tagged calf move towards the caller's depth?

@a-sido with Auto · 27 December 2026 · **exploratory** (12 May 2016 has been used before) · committed before any listener depth change of this study was computed.

## One sentence

The closest results are [#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229), which found no extra approach of the leftover third tags on three spent Dominica trio dates, and [T-1816](../../theories/failed/heard-codas-next-move.md), which found that other whales' codas did not improve a generic 60 s movement forecast on 13 dates. This study asks the remaining public synchronized Dominica pair: on 12 May 2016, after a Focal coda on `sw16_133a`, does `sw16_133b` move towards `133a`'s depth in the next 60 s, beyond the same signed change in the 60 s before the coda. The pair shares [encounters](../../tools/encounters.csv) with T-1452 and other 12 May studies. The observation that would separate a listener response from a shared dive is extra metres the calf itself moves towards the adult's depth after the coda.

This is not a cutoff change of #4057, #4219 or #4229. Those pairs stay closed. The frozen matched depth-gap rule is not reused: `133b` has empty `Focal`, so a quiet Focal control cannot be read.

## Why this pair, and why not the frozen rule

Public files give no unused Dominica date with two S19A Focal tables, continuous S06 depth and a published pair clock.

- #4057 scored 119a/b, 078a/c, 090a/b and 091a/b. #4219 scored 106a/b, 114a/b and 100a/b. #4229 scored the leftover third tags on 2, 19 and 31 March 2015.
- `sw16_115a/b` have S06 depth. S19A lists no rows for 115a, [pair-span clocks](../pair-span/clocks.csv) give 115b no offset, and 115b was on the whale for 2,908 s. Without a pair clock this pair cannot be scored.
- May 2018 `sw18_140a/b` has coda sheets and click-time depths, not continuous S06 records. [T-1710](../../theories/failed/calling-together.md) already recorded that those click depths have none above 92 m.
- Norway and S429C pairs carry hunting clicks, not S19A Focal social-coda labels.
- [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) has not delivered a new synchronized encounter.

`133a/b` is the last public Dominica pair with a Focal table on one tag, continuous depth on both, and a sound clock. The date is spent. One date cannot confirm a listener response.

## Stage and check

Stage 4, Listener. A timing or movement excess on one spent date cannot pass “found”, “held”, “transferred” or “settled”. The progress bar stays where it is. This study can at most put an exploratory pattern on record for this pair, show that the pair cannot tell, or show that the extra approach is absent here.

## What was already seen

I have not computed `133b`'s depth change after a `133a` Focal coda. I have not opened the outcome windows of this plan. I have read tag inventories, wear times, the published clock, known faults and earlier results that used this date for other outcomes. [T-1452](../../theories/failed/last-minute-new-pair.md) found no joint departure. [T-1816](../../theories/failed/heard-codas-next-move.md) left `133b` out of the maintainer check. [T-1079](../../theories/failed/same-call.md) dropped `133b` because it has no wearer label.

## Data

- **S19A** retagged table of Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1`–`ICI40`. Terms unclear: link only, counts only. S19A writes `sw133a` and `sw133b`. S06 files are `sw16_133a` and `sw16_133b`.
- **S06** records of Jacobs and colleagues ([SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), v2, CC BY 4.0. `sw16_133aprh10.mat` SHA-256 `06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261`. `sw16_133bprh13.mat` SHA-256 `83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3`. Only `p` and `fs` are used. Records are opened with [tools/s06.py](../../tools/s06.py) default repairs (`faults,end,compass`). Compass does not enter. Depth faults and tag-off cuts do. Read `fs` from each file. `133b` is 12.5 Hz.
- **Wear times** from [experiments/behaviour-labels/deployments.csv](../behaviour-labels/deployments.csv), SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`. `133a` on whale from 0 to 22,222 s. `133b` from 2,343 to 16,260 s. A second is on the whale if it is ≥ `on_whale_s` and < `off_whale_s`. The repaired S06 record must also still cover that second after the tag-off cut.
- **Known faults** ([tools/known_faults.py](../../tools/known_faults.py)), and what this plan does:
  - S06 false first-second depths: repaired by `s06.py`. `133b` starts false for 4.6 s. Later `133b` bursts at 70.5–73.9 s, 8,405.0 s and 20,459.7–20,463.1 s are repaired the same way.
  - S06 tag-off tails: records end at the `s06.py` cut (`133a` 22,280 s, `133b` 16,260 s). Wear times still apply.
  - `133b` magnetometer: unused. Heading is not used.
  - `133b` `Focal` empty in all 157 rows. Do not treat `133b` as silent or as a caller. Known-fault text says the other fields mark those rows as codas of other whales. That does not identify `133a`.
  - S19A surface listing: both whales must be ≥ 5.0 m. A gap in a table is not treated as silence.
  - Focal as a loudness-like label: caller identity is the wearer's Focal coda on `133a`, then the double-credit drop below. Agreement with Focal does not prove hearing.
  - Shared clicks entered in two coda rows: the double-credit rule uses the same-call match of [unanswered_turn.py](../unanswered_turn.py), plus a 2 s start window.
  - Hebrew month names: the day is 12 May 2016 from the tag names and the deployments, not from parsing `Date`.
  - S01 `133a` times are 7,446.3355 s late. This plan uses S19A `TsTo` only.

## Caller, listener and clock

A date is one encounter. This study has one date, one caller and one listener.

| Date | Caller | Listener | Why |
| --- | --- | --- | --- |
| 2016-05-12 | sw16_133a | sw16_133b | `133a` has 31 Focal rows. `133b` has depth and a clock. Photographs name `133b` a calf tagged 16 s after the tag went on ([T-2858](../../theories/current/tag-names.md)). |

`133b` is not a caller: its `Focal` field is empty.

Clock, copied from [hear-who-clocks.tsv](../hear-who-clocks.tsv) ALL row for `sw133a`/`sw133b`, and from [T-1405](../../theories/failed/last-minute.md): `t_133a = t_133b + 109.238`. Mapped listener time is therefore `t_133b = t_133a − 109.238`. The published offsets run from 109.2366 to 109.3769. The run does not re-estimate this offset.

Clock check, after the primary score and not used to choose the verdict: repeat eligibility and the scored-cue count with the mapping moved by −0.2 s and +0.2 s. The primary score keeps 109.238.

## Coda rows

A listed coda needs `nClicks` ≥ 2 and every used ICI > 0. Start `s` = `TsTo`. End `e` = `s + Duration` if `Duration` is finite and > 0, else `s + sum(ICI1 … ICI_{nClicks−1})`. Focal caller: `Focal` equals `1`, `1.0`, `"1"` or `"1.0"`. Intervals for matching: `ICI1` … `ICI_{nClicks−1}`. ICI reads stop at 40. A longer coda still uses those first 40 intervals.

## Unit

One wearer Focal coda on `133a`, one listener `133b`. The date is the cluster. Nearby codas are not independent trials.

## Eligibility, in order, counts reported at each step

1. Wearer Focal coda on `133a` that passes the coda rule.
2. **Double credit:** drop if `133b` has a row with the same click count, all compared intervals within 2 ms, starting within 2 s of the mapped start on `133b`. The match does not require `Focal` on `133b`, because that field is empty. A dropped row may be the same call heard on the other tag.
3. Mapped start and mapped end lie on the listener clock, inside `[0, last repaired listener sample]`. Caller end is the prediction time on the caller clock. Listener prediction time `t_L` = mapped caller end.
4. Caller and listener on the whale at prediction time, and both repaired records cover `[t − 90, t + 60]` on their own clocks.
5. Depth finite at every integer second `k` with `t − 30 ≤ k ≤ t + 60` on both tags. Depth at time t is `p[round(t × fs)]` of the repaired record, using that file's `fs`.
6. Both whales ≥ 5.0 m at prediction time.
7. **Room:** absolute depth gap at prediction time ≥ 10.0 m. Cues with a smaller gap are counted and not scored.

A cue that passes steps 1–7 is scored. There is no matched-control floor. A missing annotation is not silence. This test does not require the listener to be silent.

## Outcome

Caller's depth at prediction time is `d_C`. Listener depth `d_L(u)` at listener time u.

Primary outcome, listener metres towards the caller's depth at prediction time:

`towards = sign(d_C − d_L(t_L)) × (d_L(t_L + 60) − d_L(t_L))`

Positive means the listener moved towards the depth the caller occupied when the coda ended. The caller's later motion does not enter `towards`. If `d_C = d_L` the cue is already excluded by the 10 m gap.

Placebo: the same formula on the 60 s before prediction time, `sign(d_C − d_L(t_L − 60)) × (d_L(t_L) − d_L(t_L − 60))`. The caller's depth for the placebo is still the caller's depth at prediction time.

Cue excess = cue `towards` − placebo `towards`.

## Score, null, floor

Primary statistic: mean of cue excess on the scored cues of this date.

Null: 999 circular shifts of the caller's Focal coda times inside the overlap interval, seed `20261227`. Each shift keeps the number of caller Focal codas and the two depth records, and moves only the coda times. The same eligibility and score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is ≥ the observed statistic) / 1000.

Overlap on the listener clock: latest of the two wear starts and the two record starts, earliest of the two wear ends and the two record ends, after mapping the caller window onto the listener clock. The circular shift is drawn on the caller clock over that same overlap mapped back. Only wearer Focal rows of the caller whose start lies inside that caller-clock overlap are moved. Start and Duration move together. One NumPy Generator seeded `20261227` draws one shift uniform in `[0, overlap length)`.

If no cue is scored, the primary statistic and the shift p are undefined and the verdict is inconclusive. A shift that scores no cue is counted as not ≥ the observed statistic. The output reports how many such shifts occurred.

Support floor, required before any “found” or failed-response reading: at least 20 scored cues. If the floor is missed, the verdict is **inconclusive**.

If the floor is met:

- **exploratory support** is not available: one spent date cannot support a listener claim. A positive excess with p ≤ 0.05 is recorded as an exploratory pattern on this pair only, and the verdict stays **inconclusive** for the general question.
- **failed** if the primary statistic ≤ 0.
- otherwise **inconclusive**.

A 5 m extra approach is the smallest change this plan treats as worth a claim, copied from #4057 and #4229. A date-mean excess below +5.0 m cannot support a claim even if it is positive.

## What could this study detect?

One spent date cannot confirm a listener response. The smallest one-sided sign probability on one date is 1/2. A 5 m extra approach, if present on every scored cue, could still appear as a date-mean excess, but one date cannot hold a general claim. What this study can resolve is whether this last public pair has scoreable deep, separated windows at all, and whether the extra approach is absent on this pair. If the floor is missed I will stop at inconclusive and will not relax the gap or the depth gate on this same encounter. I will not reopen the #4057, #4219 or #4229 pairs.

## What would count against a listener response

- Extra approach after the coda is no larger than in the 60 s before it.
- Shifted coda times produce an equal or larger statistic.
- The excess sits on a few nearby cues.

Shared dive remains possible even if the planned excess appears: own prior motion does not measure prey or an untagged whale. The calf and the adult were photographed going down together. A clock bound of 0.2 s is small beside a 60 s outcome, but a cue near a depth change could still move. `133b`'s own calling is unknown, so a “companion” coda may be a call `133b` also heard or made.

## Commands, after this plan is committed

Inputs live outside the repository. `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and `$D/S06/`.

```sh
python3 -I experiments/calf-listener-depth/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/calf-listener-depth/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-cue count, the date mean, the primary statistic, the shift p and the verdict.

## What this cannot show

That the calf heard the coda. That Focal names the animal. That `133b` was silent. A word or a translation. A causal effect of the sound. Independence from earlier uses of 12 May 2016. A confirmation or rescue of #4057, #4219 or #4229. A result for any other pair.
