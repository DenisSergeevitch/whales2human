# NEW · Does another whale wait for a coda to finish, or join in?

Owner to be filled from the contributor's GitHub handle · plan written 2026-12-20 before any timing relation between roles was computed · agent: Claude Code (Claude Opus 5.5)

## Question

While whale A is in the middle of a coda, is whale B **less** likely to start its own coda than chance (turn-taking: B listens and waits for the end), **more** likely (chorusing: B joins in, as Schulz et al. 2008 described for overlapping and matched codas), or neither? This asks what A's clicks predict about B's next move at the timescale of a single coda, and it differs from the [100 open PRs](https://github.com/DenisSergeevitch/whales2human/pulls) that forecast B's next start, tempo, form or movement. None measures B's start rate *inside* A's coda against a null.

- **Acoustic distinction:** A is clicking (between its first and last click) versus A is silent.
- **Prediction time:** A's first click arrives at the tag. Horizon: A's own coda duration.
- **Caller / recipient:** two different `Whale` roles in the same `REC` of [S01](../SOURCES.md#s01-dominica-dialogues). Roles are local, retrospective and can pool animals. Reception at the tag does not prove hearing.
- **Behavior:** B's coda onset (`TsTo`).
- **Unit of comparison:** counts pooled within a recording date. Seven development dates; six later dates kept for one confirmation run.
- **Expected direction (my prior):** a deficit, i.e. turn-taking. Weakly held. Already seen: PR #35 reports 714 of 1,683 next turns start before the previous coda ends, and PR #4 reports trains interleave far more than chance (50.8% vs 14.6%). Neither compares starts inside a coda with a null.
- **Strongest rivals:** (1) annotation masking: a quiet coda overlapping a loud one is harder to mark, which makes a deficit without any whale behavior; (2) echoes or duplicate marks of A's own coda labelled as B, which make an excess; (3) shared activity bouts, handled by the within-recording null.

## Data and eligibility

- `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf…5da2`, unchanged. Coda span = `TsTo` to `TsTo + ` sum of positive ICIs (checked against `Duration`).
- Dates from the tag prefix (`swYY` inferred as in `listener.py`: 1xx = 2014, 0xx = 2015). Development: 2014-04-16, 04-24, 04-29, 2015-03-02, 03-19, 03-26, 03-31. Later (confirmation only): the six 2015 dates from 04-01.
- **One view per date:** the tag (e.g. `sw090a` vs `sw090b`) with the most annotated codas on that date, chosen from counts alone. The runner-up is an alternate-view sensitivity run, never pooled.
- **Likely copies:** drop a B coda if an A coda in the same `REC` starts within 1 s of it, has the same click count and all shared ICIs within 2 ms. Applied before scoring and before nulls.
- Ordered pairs (A, B) of distinct roles in the same `REC`, each with ≥ 1 coda.

## Score

For each A coda with onset `a0`, end `a1`, length `d = a1 − a0`, count B onsets in three windows: PRE `[a0 − d, a0)`, IN `(a0, a1)`, POST `[a1, a1 + d)`. `O` = observed count summed over pairs. `E` = mean count under the null.

**Null:** rotate all of B's codas (onsets with their spans) together by a uniform random shift around the `REC` span (earliest onset to latest end over all roles), wrapping at the end. Preserves both whales' rhythms and the session; breaks their alignment. 1,000 draws, `random.Random(0)`, one shift per (REC, B role) per draw, shared across that B's pairs. Two-sided p = (1 + draws with |T − E| ≥ |O − E|)/1,001, where T is the pooled draw total.

## Decision (development dates)

- **Turn-taking candidate:** pooled `O_in/E_in ≤ 0.80`, p ≤ 0.01, ratio < 1 on ≥ 5 of the dates with `E_in ≥ 5`, and pooled POST ratio > IN ratio.
- **Chorus candidate:** pooled `O_in/E_in ≥ 1.25`, p ≤ 0.01, ratio > 1 on ≥ 5 of the dates with `E_in ≥ 5`.
- Otherwise **no reliable departure** from independent rhythms.

**Confirmation:** run the frozen code once on the six later dates. A candidate is confirmed only if the pooled ratio is beyond 0.90 (or 1.10) in the same direction, p ≤ 0.05, and the same direction holds on ≥ 4 of the dates with `E_in ≥ 5`. Those dates were used by F04 and other PRs for other questions; this statistic has not been computed on them. They are not new encounters.

## Challenges (reported whatever the outcome)

1. **Masking (H2).** Split pairs into wearer-involved (A or B is role 1) and non-wearer (both ≥ 2). Masking by the loud wearer predicts the deficit mostly in wearer-involved pairs. If non-wearer pairs alone show `O_in/E_in ≤ 0.80` with p ≤ 0.05, wearer masking cannot be the whole explanation. Masking between two quiet voices remains possible and is not excluded by this table.
2. **End-locking (H3).** For each A coda whose first later B onset falls within 6 s of `a0` with no other A onset before it, regress latency `b0 − a0` on `d`. Compare the OLS slope with the same slope under the rotation null (mean, 2.5–97.5%). A slope ≥ 0.5 above the null band means B's start tracks the end of A's coda.
3. **Alternate views** on multi-tag dates and **date deletion** (pooled ratio with each development date removed).
4. Counts at every level: dates, RECs, pairs, A codas, B codas, copies dropped.

No threshold, window or null will be changed after scoring. Any later variant is labelled post hoc.

```sh
python3 -I experiments/overlap.py "$D/S01/sperm-whale-dialogues.csv"
```
