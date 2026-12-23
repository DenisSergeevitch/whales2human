# Plan: does a tagged companion’s coda, while the listener has been silent, predict the listener’s next dive?

Written on 2026-12-23 before any S19A coda on these pairs was joined to an S06 depth outcome for this question. Composer, for @a-sido. **Exploratory.** All four dates below are already spent or used as development in this project.

## Closest result, shared encounters, distinguishing observation

Closest results: [T-1577](../../theories/current/next-move.md) found that a coda in the last minute forecast that a whale would not start a deep dive, but another whale’s coda while the wearer had been silent for five minutes was not shown (p = .17 to .31); [T-1593](../../theories/failed/next-move-again.md) found only 2 such silent-listener moments on nine other tags. Shared encounters: Dominica S06 pressure and S19A coda rows on 2014-04-29, 2015-03-19, 2015-03-31 and 2015-04-01, the same deployments already scored by T-1577 and many earlier listener pages. The observation that separates the remaining explanations is a descent to 30 m within 60 s after a **Focal coda on the companion’s own tag**, while the listener’s tag is 2–10 m and has listed no Focal coda for 300 s, against matched silent moments of the same listener without that companion coda.

T-1577 pooled “another whale” from Focal 0 rows and companion Focal 1 rows, scored rests before a dive below 200 m, and did not require the listener tag to be deep enough for the coda table to list calls ([T-1487](../../theories/current/deaf-surface.md)). [T-514](../../theories/current/surface-chorus.md) asked remaining surface time after a Focal 0 coda and could not contrast cue with no-cue (186 of 193 anchors had the cue). [T-1655](../../theories/failed/buzz-next-move.md) asked feeding buzzes, not codas. This plan does not change only a cutoff of those tests.

## Two explanations

1. **Listener.** After a companion’s own coda, a silent listener that is still near the surface is less likely to reach 30 m in the next minute than at otherwise alike silent moments.
2. **Shared bout and dive cycle.** Codas mark a socializing bout in which neither whale is about to dive. Once the listener’s depth, recent descent and time since last at 10 m or deeper are matched, the companion’s coda adds nothing. A tag shallower than 2 m lists few calls, so an apparent silence there is not evidence.

A stay that appears only while the listener is shallower than 2 m, or only for the listener’s own coda, favours the second explanation or a coverage artefact.

## Data already examined

Read before this plan: `AGENTS.md`, `LOG.md`, `SOURCES.md`, current and failed theory pages named above, open pull requests, and [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No S06 departure after a companion coda was scored for this question.

Also inspected, without scoring a listener outcome:

- Hawaii coda table `experiments/hawaii-codas.csv`: 2802 rows, 881 with likely ≥ 0.5, 32 encounter names. Used only as a coverage inventory. The table has when and direction, not a continuous listener movement record.
- Jankauskaite et al. 2026, [Zenodo 10.5281/zenodo.17282717](https://doi.org/10.5281/zenodo.17282717), supplementary table only. Physeter rows are single-boat or FAD recorders. Dual 48/192 kHz boat tows are the same animals at two sample rates. F_D07 is one hydrophone with visual sperm-whale group size 1. These deployments cannot name a listener or its next move. Audio was not scored.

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

S19A `Tag` values are matched after stripping a leading `sw` if needed so that `sw14_119a` and `119a` both map to the deployment. `Date` is not used for eligibility.

**Note of 2026-12-23, before scoring.** The downloaded S19A header uses `Tag` values `sw119a`, `sw119b`, `sw078a`, `sw078c`, `sw090a`, `sw090b`, `sw091a` and `sw091b`. Each of those eight names occurs on only one date in the table, so `sw119a` maps to deployment `sw14_119a`, and likewise for the other seven. No departure or depth outcome was read for this note.

**Note of 2026-12-23, before scoring.** The own-coda check cannot treat the cue itself as breaking silence, or no own-coda moment would qualify. For that check only, silence means no Focal or blank-Focal coda of the listener with end in `(t − 300, t)`. The future-cue check uses the same silent state rules at time `t`, with the cue defined as a non-disputed companion Focal coda ending in `(t, t + 60]`, and with controls that also have no companion Focal coda ending in `(t − 60, t + 60]`.

## Attachment and depth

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

Also stop 30 s before these [dive.py](../dive.py) release flags, when that cut is earlier than `off_whale_s`: sw078a 35600, sw090b 32485, sw119a 33470, sw119b 31620. For sw15_078c, discard every time after 16346 s, copied from [who-bends-first](../who-bends-first/who_bends_first.py): after that its clock is off by an unknown 9 to 17 s.

Depth is S06 `p` at the file’s `fs`. Keep a sample only when `fs` is 10. Depth in metres is `max(p, 0)`. Depth at time `t` is the sample at index `floor(t * 10)`, or abstain if that index is outside the record. A hole is a step between consecutive samples larger than 0.15 s. Hold the last finite depth across a hole of at most 2 s. If a hole longer than 2 s overlaps `[t − 300, t + 60]`, abstain.

## Calls

A coda is an S19A row with `nClicks` ≥ 3, finite `TsTo`, and finite `ICI1` … `ICI(nClicks−1)`. Its end is `TsTo + sum(ICI1 … ICI(nClicks−1))`. `Duration` is not used.

`Focal` is read after stripping spaces. Focal coda means `Focal` in {`1`, `1.0`}. Blank `Focal` is unknown, not silence.

Disputed credit: if a Focal coda on one tag has the same `nClicks`, every ICI within 2 ms, and a start within 1.0 s after the clock map of a Focal coda on the other tag, both rows are disputed. A disputed companion coda cannot be a cue. A disputed listener coda still blocks silence, because the listener may have called.

Prediction time `t` is the companion coda’s end, mapped onto the listener clock.

## Who qualifies

A **cue moment** on listener L with companion C requires all of the following.

1. The cue is a non-disputed Focal coda of C, `nClicks` ≥ 3.
2. Both tags are inside their on-whale cuts from `t − 300` through `t + 60`.
3. L’s depth at `t` is in `[2, 10]` m.
4. Every 1 s sample of L’s depth in `[t − 300, t]` is ≥ 2 m. This is the T-1487 coverage rule: silence is read only while the listener tag is deep enough for the table to list calls.
5. L has no Focal coda with end in `(t − 300, t]`, and no blank-Focal coda with end in that window.
6. L’s depth at `t` minus L’s depth at `t − 10` is `< 3` m. A listener already descending is abstained, not scored.
7. Depth exists through `t + 60`.
8. After a cue on L is accepted, later companion codas on the same listener within 60 s are ignored.

A **control candidate** is a time on the same listener and date, on a 10 s grid from the first eligible second to the last, that meets rules 2–7, has **no** non-disputed companion Focal coda ending in `(t − 60, t]`, and lies at least 120 s from every accepted cue on that listener.

Time since last deep is seconds from `t` back to the latest sample in the on-whale record with depth ≥ 10 m, or to the on-whale start if none, capped at 3600.

For each cue, take up to 5 control candidates with depth at `t` within 1.0 m and time since last deep within 60 s, preferring the nearest in time, then the earlier time. A cue with no such control is unmatched and leaves the primary contrast. Each control may serve more than one cue. Report unmatched cues.

## Outcome, score, baseline

Outcome: 1 if any 10 Hz sample of L in `(t, t + 60]` has depth ≥ 30 m, else 0.

Primary score, equal date weight:

`D = mean over dates of (control departure rate − cue departure rate)`

A date enters the mean only if it has at least one matched cue and at least one matched control. Positive `D` means the listener reached 30 m less often after the companion coda.

Movement baseline, reported and not decisive: on the same matched cues and controls, the share of moments already deeper by ≥ 1 m over the previous 10 s, and the departure rate among those already-moving moments versus the rest. The eligibility rule already removes descents of ≥ 3 m, so this baseline asks whether remaining slow descent explains the contrast.

## Chance, verdict, support

Chance: circularly shift each companion’s non-disputed Focal coda ends inside that companion’s on-whale cut by an offset drawn uniformly from 300 s to `(cut length − 300)` s. Use `numpy.random.Generator` with seed `20261223`. Draw 999 shifts. Rebuild cues and controls with the frozen rules. If a shift yields fewer than 20 matched cues or fewer than 3 scoring dates, set that shift’s `D` to 0. One-sided

`p = (1 + number of shifts with D_shift ≥ D_obs) / 1000`.

Support floor, all required: at least 20 matched cues, at least 3 dates in the primary mean, and at least 30 matched control uses.

- **Stay supported** only if support is met, `D ≥ 0.05`, `p ≤ 0.05`, `D > 0` after dropping the date with the most matched cues, and the cue departure rate is lower than the control rate on at least 3 dates.
- **Failed** if support is met and any of those conditions misses.
- **Inconclusive** if the support floor is missed. An inconclusive count is still reported. It does not confirm the listener explanation.

## Planned attempts to disprove a stay

These checks are reported whatever the primary verdict. They do not rescue a failed or inconclusive primary test, and they are not a second bite at a cutoff.

1. Future cue: rebuild the same contrast using companion Focal codas that end in `(t, t + 60]`. If the future cue’s `D` is at least as large as the past cue’s `D`, a shared bout is enough.
2. Own coda: the same silence, depth and matching rules, with the listener’s own Focal coda as the cue. If the own coda shows a stay and the companion coda does not, the result is not a listener.
3. Companion already down: repeat the primary contrast on the subset where C’s depth at the cue is `> 10` m, and on the subset where it is `≤ 10` m.
4. Drop the largest date, already part of the verdict.
5. Independent recount: a second program written from this plan, not copied from the scorer, must match matched-cue count, cue departures, control uses, control departures, and `D` to four decimal places. The recount uses the same seed.

## What this cannot show

A Focal flag is the annotator’s credit, not proof that the other whale heard the coda. Untagged whales can call. Four reused Dominica dates cannot confirm a biological pattern. Missing S19A rows are not silence except under the 2 m coverage rule, and even then only as listed silence. Travel time of a few milliseconds is ignored at the 60 s horizon; clock error of a few tenths of a second is likewise ignored. No translation, intent or word is inferred.
