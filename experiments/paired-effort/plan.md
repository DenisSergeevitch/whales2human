# Plan: after a tagged companion’s coda, does a silent listener swim harder even when the companion does not?

Written on 2026-12-23 before any S06 `Aw` effort window on these pairs was joined to a companion coda for this question. Composer, for @a-sido. **Exploratory.** All four dates below are already spent or used as development in this project.

## Closest result, shared encounters, distinguishing observation

Closest result: [T-1493](../../theories/current/woken.md) found that a silent listener’s effort rose by 6 rank points after another whale broke a 10 s silence (p = .20). That page’s own next step is a tag on the caller, to see whether both whales start to move together. [T-1821](../../theories/current/before-answer.md) compared earlier depth tracks before a marked reply and was inconclusive. [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437) asked a 30 m descent after a companion Focal coda and found one eligible silent-listener moment. Shared encounters: Dominica S06 pressure and acceleration, and S19A coda rows, on 2014-04-29, 2015-03-19, 2015-03-31 and 2015-04-01. The observation that separates the remaining explanations is a rise of the **listener’s** T-1493 effort rank after a **Focal coda on the companion’s own tag**, while the listener stays silent, **restricted to starts where the companion’s own effort rank is at or below zero**. If both tags rise together, shared movement is enough. If the listener still rises when the companion does not, shared movement is not enough.

This plan does not change only a cutoff of T-1493, T-1821 or #2437. T-1493 scored Focal 0 rows on one tag and had no caller tag. T-1821 scored 3 m depth crossings, not effort. #2437 scored a 30 m descent after five minutes of listed silence at 2–10 m.

[#2305](https://github.com/DenisSergeevitch/whales2human/pull/2305) asks whether later reply selection sorts earlier effort. That is a different T-1493 follow-up.

## Two explanations

1. **Listener.** After a companion’s own coda that breaks a silence, a listener that does not itself call swims harder over the next half minute, even on starts where the companion’s effort does not rise.
2. **Shared movement.** Nearby whales start to move together. The listener’s effort rise then tracks the companion’s effort in the same seconds. Restricting to starts where the companion’s effort rank is at or below zero removes the listener rise. A within-date shift of the companion’s coda times preserves any remaining association with bout timing.

A listener rise that appears only when the listener later calls, or only before the coda, favours preparation, clicks shaking the sensor, or a bout boundary rather than a response to the companion’s call.

## Data already examined

Read before this plan: `AGENTS.md`, `LOG.md`, `SOURCES.md`, the theory pages named above, open pull requests, and [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No S06 `Aw` effort after a companion coda was scored for this question.

Also inspected, without scoring effort:

- S19A header and `Tag`/`Focal` counts on the eight names below. Focal values on those rows are `0.0` or `1.0`. Dates on some rows are written with Hebrew month names; `Date` is not used.
- S06 file keys and shapes: each of the eight local `prh10.mat` files holds `p`, `Aw` and `fs` with `fs` 10. On `sw14_119a`, `Aw` has 413,790 rows. That inspection did not compute effort around any coda.
- T-1493’s published effort program, read only for the sampling rule copied below.

## Records and clocks

Inputs stay outside the checkout.

| Source | File | SHA-256 |
| --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S06](../../SOURCES.md#s06-depth-and-posture) v2 | `sw14_119aprh10.mat` | `1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48` |
| S06 | `sw14_119bprh10.mat` | `782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e` |
| S06 | `sw15_078aprh10.mat` | `d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c` |
| S06 | `sw15_078cprh10.mat` | `88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704` |
| S06 | `sw15_090aprh10.mat` | `3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371` |
| S06 | `sw15_090bprh10.mat` | `277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8` |
| S06 | `sw15_091aprh10.mat` | `f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e` |
| S06 | `sw15_091bprh10.mat` | `b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853` |

S06 files come from the [v2 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2). S19A comes from the [pinned retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). No separate S19A dataset licence is identified; link only, no rows published.

Pairs, each scored in both directions. Clock offsets are Y − X in tag seconds, copied from [T-244](../../theories/failed/vowel-move.md): a coda at time `t` on Y is at `t − offset` on X, and a coda at time `t` on X is at `t + offset` on Y.

| Date | X | Y | Offset Y − X (s) | Matches in T-244 |
| --- | --- | --- | ---: | ---: |
| 2014-04-29 | sw14_119a | sw14_119b | −1870.161 | 75 |
| 2015-03-19 | sw15_078a | sw15_078c | −2466.838 | 9 |
| 2015-03-31 | sw15_090a | sw15_090b | −1449.715 | 176 |
| 2015-04-01 | sw15_091a | sw15_091b | −2000.202 | 60 |

The 091 offset is the S19A `TsTo` offset of 2000.20 s, not the S429C click offset 2011.47 s. [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) states that `TsTo` fits the S06 movement on both 091 tags. This plan does **not** apply the 11.23 s S429C skip used by T-1577.

Left out, with the reason:

- sw15_078b, sw15_061b/c, sw14_106a/b, sw14_114a/b, sw15_100a/b: no T-244 clock with at least 5 matches.
- sw16_133a/b: later S19A studies leave sw133b out, and sw16_133b pressure is the `prh13` file.
- sw15_061c: T-1577 reports that S19A lists none of its codas, so its silence is unknown.
- T-1493’s other dates: those tags have no simultaneous companion tag with a T-244 clock.

S19A `Tag` values on these eight deployments are `sw119a`, `sw119b`, `sw078a`, `sw078c`, `sw090a`, `sw090b`, `sw091a` and `sw091b`. Each name occurs on only one date in the table, so `sw119a` maps to deployment `sw14_119a`, and likewise for the other seven.

## Attachment, depth and effort

On-whale intervals, in file seconds, from [`experiments/behaviour-labels/deployments.csv`](../behaviour-labels/deployments.csv):

| Tag | on_whale_s | off_whale_s |
| --- | ---: | ---: |
| sw14_119a | 697 | 33363 |
| sw14_119b | 0 | 31572 |
| sw15_078a | 0 | 35538 |
| sw15_078c | 0 | 36143 |
| sw15_090a | 0 | 36851 |
| sw15_090b | 0 | 32423 |
| sw15_091a | 0 | 31504 |
| sw15_091b | 5373 | 29500 |

Also stop 30 s before these [dive.py](../dive.py) release flags, when that cut is earlier than `off_whale_s`: sw078a 35600, sw090b 32485, sw119a 33470, sw119b 31620. For sw15_078c, discard every time after 16346 s, copied from [who-bends-first](../who-bends-first/who_bends_first.py): after that its clock is off by an unknown 9 to 17 s. On that tag, truncate `p` and `Aw` to samples with index `< int(16346 * fs)` before effort is built.

Depth and effort copy [T-1493 `score.py`](../woken/score.py) exactly, including its use of whale-frame acceleration `Aw`. Keep a file only when `fs` is 10. Let `n = int(len(p) / fs) - 1`. Build sample indexes `fine = min(round(i * fs / 5), len(p) - 1)` for `i = 0 … n*5`. Effort in second `s` is the mean of the five Euclidean lengths of successive `Aw[fine]` steps that fall in that second. That is the size of the change of body acceleration over 0.2 s, averaged over the second. Depth at integer second `s` is `p[fine[5*s]]`. A second is unusable for under-water coverage when that depth is `< 2` or the effort is not finite. Depth may be negative in the file; T-1493 compares the raw `p` sample with 2, and this plan does the same.

The T-1493 windows, copied with their origin: for a coda that starts at integer second `a` and ends at integer second `e = ceil(end)`, the **before** window is the 16 effort seconds `a−17` through `a−2`, and the **after** window is the 32 effort seconds `e+1` through `e+32`. Effort change is `ln(mean effort after) − ln(mean effort before)`. For a quiet moment the coda has zero length, so `e = a`. Both means must be finite and strictly positive.

Under water, copied from T-1493 `score.py`: second `t` is under water when every second from `t−17` through `t+33` is usable. A start requires under water at both `a` and `e`. The T-1493 plan words this as “tag at 2 m or deeper from 17 s before to 34 s after”.

## Calls

A listed coda is an S19A row on that tag with finite `TsTo` and finite `Duration`. Its start is `TsTo`. Its end is `TsTo + Duration`, copied from T-1493. `nClicks` is not required for a listed coda. Copied from T-1493, a listed coda that has already started and not yet ended inside `(start − 10, start]` breaks silence, even if it is still in progress.

`Focal` is read as text after stripping spaces. Focal coda means the first character is `1`, so `1` and `1.0` both count. Focal 0 means the first character is `0`. Blank `Focal` is unknown, not silence, and is not a Focal coda.

Disputed credit, copied from [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437) and the T-244 duplicate rule: if a Focal coda on one tag has the same `nClicks` ≥ 3, every ICI within 2 ms, and a start within 1.0 s after the clock map of a Focal coda on the other tag, both rows are disputed. A disputed companion coda cannot be a cue. A disputed listener Focal coda still blocks listener silence, because the listener may have called. A row that lacks those ICI fields cannot be matched by this rule and is not marked disputed by it.

Prediction time is the companion coda’s start, mapped onto the listener clock. Integer seconds for effort windows use `int(start)` and `ceil(end)`, as T-1493 does, after the clock map on the listener and on the companion’s own clock for the companion.

**Note of 2026-12-23, before scoring.** T-1493’s 10 s silence excludes the cue row itself. On this paired test the cue lives on the companion tag, and the listener table often lists the same coda. A listener listed coda with the same `nClicks` ≥ 3, every ICI within 2 ms, and a start within 1.0 s of the mapped companion start is treated as a copy of the cue and does not break the listener’s 10 s silence. It still does not count as a listener Focal call unless its Focal flag is 1. This inspection used S19A only. No effort outcome was scored. ICI copies within 1 s of a companion Focal coda, both directions: 29 April 45/59 and 53/54, 19 March 5/70 and 3/22, 31 March 72/142 and 22/40, 1 April 33/56 and 31/54.

## Who qualifies

A **start** on listener L with companion C requires all of the following.

1. The cue is a non-disputed Focal coda of C.
2. Both tags are inside their on-whale cuts from 17 s before the mapped start through 34 s after the mapped end, each on its own clock.
3. On C, the cue meets T-1493’s start checks on C’s clock, except that Focal is 1 rather than 0: no other listed coda of C has start `≤ a` and end `> a − 10`; `a ≥ 30`; `e ≤ n − 40`; silence-so-far at `a` is at least 10 s; and C is under water at `a` and at `e`.
4. On L, no listed coda overlaps `(start − 10, start)` on L’s clock. This is T-1493’s 10 s silence, applied to the listener table.
5. L has no Focal coda with start in `(start − 10, end + 34)` on L’s clock. Blank-Focal rows on L with start in that window also block, because the listener may have called. This is T-1493’s silent-listener rule, with unknown credit treated as a possible own call.
6. L is under water at the mapped `a` and mapped `e`.
7. Effort windows exist and both means are positive on L and on C.
8. L has at least 15 quiet moments, defined below.
9. C has at least 15 quiet moments, defined on C’s own tag by the same rule.
10. After a start on L is accepted, later companion Focal codas on the same listener within 60 s are ignored. Starts are considered in time order of the companion start.

Silence-so-far at second `t` is `t` minus the latest listed coda end on that tag whose `ceil(end)` is `≤ t`, copied from T-1493 `score.py`. If no such end exists, the start cannot meet the 10 s rule.

A **quiet moment** on a tag is an integer second of that tag, from 300 s before the start through 300 s after, and more than 40 s away, that is under water, has silence-so-far at least 10 s, has no listed coda covering that second (`ceil(start) ≤ t < ceil(end)`), and has no Focal coda of that tag with start from 10 s before through 34 s after. Depth at the quiet second must lie within 100 m of depth at the start. Silence-so-far must lie within a factor of two of the start’s silence-so-far. Copied from T-1493 `around` and `usable`, with the 2 m rule applied as under-water coverage rather than as proof of biological silence. Quiet moments must also lie inside that tag’s on-whale cut.

Quiet moments of L are used only for L’s rank, around L’s mapped start. Quiet moments of C are used only for C’s rank, around C’s own start. A start that lacks 15 quiet moments on either tag is abstained.

## Outcome, score, baseline

For each scored start, L’s rank is T-1493’s midrank of L’s effort change among L’s quiet-moment effort changes, minus one half:

`(count of quiet changes < start change + count of quiet changes ≤ start change) / 2 / n_quiet − 0.5`

C’s rank is the same quantity on C. Positive rank means effort rose relative to quiet moments of that tag.

Primary scores, equal start weight unless noted:

- `R_L`: mean of L’s ranks over scored starts.
- `R_C`: mean of C’s ranks over the same starts.
- `R_quiet`: mean of L’s ranks over starts whose companion rank is ≤ 0.

`R_quiet` is the decisive listener score. The listener’s own before-window effort is already inside the effort change. The companion’s concurrent rank is the shared-movement baseline.

Movement baseline, reported and not decisive: L’s depth change from the mapped start to 10 s later, and C’s depth change over the same 10 s on C’s clock.

## Chance, verdict, support

Chance for `R_L` and for `R_quiet`: T-1493’s quiet-moment null. For each start, draw one of its quiet-moment ranks at random, 10,000 times, with `numpy.random.Generator` seed `20261223`. Two-sided

`p = (1 + number of draws with |mean drawn rank| ≥ |observed mean|) / 10001`.

A second chance comparison circularly shifts each companion’s non-disputed Focal coda starts inside that companion’s on-whale cut by an offset drawn uniformly from 300 s to `(cut length − 300)` s. Draw 999 shifts with the same seed. Rebuild starts with the frozen rules. If a shift yields fewer starts than the support floor, or an empty restricted set, set that shift’s `R_quiet` to 0. One-sided shift

`p_shift = (1 + number of shifts with R_quiet_shift ≥ R_quiet_obs) / 1000`.

Support floor, all required: at least 12 scored starts, at least 3 dates with at least one scored start, and at least 8 starts with companion rank ≤ 0.

- **Listener supported** only if support is met, `R_quiet ≥ 0.05`, two-sided quiet-moment `p ≤ 0.05` for `R_quiet`, `p_shift ≤ 0.05`, `R_quiet > 0` after dropping the date with the most scored starts, and `R_quiet > 0` on at least 3 dates.
- **Shared movement** if support is met, `R_L ≥ 0.05`, and `R_quiet < 0.05` or the restricted set misses its own quiet-moment `p`.
- **Failed** if support is met and `R_L < 0.05`.
- **Inconclusive** if the support floor is missed. An inconclusive count is still reported.

## Planned attempts to disprove a listener rise

These checks are reported whatever the primary verdict. They do not rescue a failed or inconclusive primary test, and they are not a second bite at a cutoff.

1. Before-window: compute L’s effort change using the 16 s that end 17 s before the start as “after” and the preceding 16 s as “before”. If that pre-coda rise is at least as large as `R_L`, the later rise is not timed to the coda.
2. Future cue: rebuild the same contrast using companion Focal codas whose mapped start falls in `(t, t + 20]` of a silent under-water listener second `t`. If the future cue’s `R_quiet` is at least as large as the past cue’s `R_quiet`, bout timing is enough.
3. Own coda: the same silence, under-water and quiet-moment rules, with the listener’s own non-disputed Focal coda as the cue. The own coda itself does not break its own 10 s silence. If the own coda shows a larger `R_L` than the companion coda, a listener-only reading is not supported.
4. Drop the largest date, already part of the verdict.
5. Independent recount: a second program written from this plan, not copied from the scorer, must match scored-start count, restricted-start count, `R_L`, `R_C` and `R_quiet` to three decimal places. The recount uses the same seed.

## What this cannot show

A Focal flag is the annotator’s credit, not proof that the other whale heard the coda. Untagged whales can call. Four reused Dominica dates cannot confirm a biological pattern. Missing S19A rows are not silence except under the 2 m coverage rule, and even then only as listed silence. Travel time of a few milliseconds is ignored at the half-minute horizon; clock error of a few tenths of a second is likewise ignored. Effort can rise because clicks shake the sensor. No translation, intent or word is inferred.
