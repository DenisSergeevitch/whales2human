# Plan · Does the wearer turn in the second before a heard coda?

Follow-up to [T-79](../theories/failed/coda-lead-lag.md) ([#79](https://github.com/DenisSergeevitch/whales2human/pull/79)). Owner @HiGal, agent Claude Code (Claude Opus 5.5). Written and committed before any coda on the test date was compared with movement.

## The lead being tested

After T-79 was scored, its 0.5 s lag profile showed more move onsets in the second before a heard coda than the within-bout shift predicted: **56 vs 27.41 in [−1, 0) s** on the seven development dates. Almost all of it came from 2015-03-02 and 2015-03-31, and the six later dates showed nothing. That pattern was found by looking, so those 13 dates cannot confirm it.

Read literally, it says the listener starts turning just before another whale calls, so the turn could predict the coda. Three simpler readings fit the same counts:

- **Detector look-ahead.** A T-79 onset at time t means the body turned at least 20° during [t, t + 1 s]. The onset time is therefore earlier than the turn itself. A turn that begins just *after* a coda can be counted as an onset just before it.
- **Own codas labelled as heard.** If the wearer moves while calling, a mislabelled own coda produces the same pattern.
- **Chance on two dates.** Two of seven development dates produced the excess.

## Timing check, done before this plan, on movement only

For every T-79 onset on the 20 development and later tags (7,909 onsets), I found the first 0.1 s step within its look-ahead second at which the turn itself reached 20°/s (**turn time**). No coda times were used. The turn time comes 0.0 to 0.9 s after the onset time: median 0.3 s, quartiles 0.1 and 0.4 s, 90th percentile 0.5 s. So onsets in [−1, 0) s correspond to turns reaching speed between −1.0 and +0.9 s. The onset timing alone cannot place a turn before the coda. Command: `pre_coda_second.py --calibrate`.

## Test data

- **Untouched date.** 2016-05-12, tags sw133a and sw133b, the only S01 date that neither T-79 nor its exploratory profiles used. Movement from [S06](../SOURCES.md#s06-depth-and-posture) `sw16_133aprh10.mat` and `sw16_133bprh13.mat`, with SHA-256 checked against the Mendeley v2 listing. Codas from [S01](../SOURCES.md#s01-dominica-dialogues) at 7228c8e.
- **Correction to the T-79 plan.** The T-79 plan said sw133a had no S06 file. That is wrong: `sw16_133aprh10.mat` is in the listing and matches its checksum. T-79 should have scored sw133a with the later dates. Its verdict cannot change, because a direction could transfer only if it passed on development dates, and neither did. I will rerun the T-79 later stage with sw133a **after** scoring this test and report both versions.
- **Roles.** Heard codas are S01 rows whose `Whale` is not 1. sw133a has 31 own codas and 21 heard. On sw133b, S01 gives one role-1 row, a single click with zero duration that S14 omits, and 157 codas from roles 2 and 3. S14 leaves `Focal` blank on sw133b. The sw133b wearer's own codas could therefore sit among its roles 2 or 3. That would inflate a pass, not a failure, so I report sw133a alone beside the pooled result.
- **Unit.** One date, one encounter, two listeners. Codas recorded on both tags count once per listener. Anchors within a date are not independent encounters. The p-value is a within-date test.

## Definitions, fixed now

- **Moves.** T-79 onsets, unchanged: 2 s running median, ω over the next 1 s, 20°/s after at least 3 s below it, at least 2 m deep. Turn times as defined above.
- **Anchors.** Heard coda onsets (`TsTo`) with every sample in [c − 4, c + 4] s submerged and valid. This is the eligibility of the exploratory profile that found the lead.
- **Count.** Move onsets with time minus anchor in [−1, 0) s. Also reported: [0, 1) s.
- **Null.** The T-79 within-bout shift: offsets from −60 to +60 s on a 0.5 s grid, kept only when the shifted anchor stays inside the anchor's own coda bout and its [x − 4, x + 4] window is submerged. The expected count is the mean over valid offsets. The p-value is one-sided, from 100,000 draws of one valid offset per anchor (seed 79): p = (1 + draws with a total at least the observed) / (1 + 100,000).

## Decision rules

1. **Replication (primary).** Heard codas pooled over sw133a and sw133b, onset times. The lead **replicates** if the observed count in [−1, 0) exceeds the expectation with p ≤ 0.05. Otherwise it **does not replicate** on untouched data.
2. **Lead.** Only if rule 1 passes: the same count using turn times. The turn **starts before the coda** if that count exceeds its expectation with p ≤ 0.05. If rule 1 passes and rule 2 fails, the result is a turn at about the same moment as the coda, not a lead.
3. **Discovery check, not confirmation.** On the seven development dates, recount with turn times. If [−1, 0) no longer has p ≤ 0.05, the "before" description failed on its own data. I already know a uniform +0.5 s shift removed most of it, so this is a sensitivity analysis.

Reported, never deciding: sw133a alone, own codas, [0, 1) s, by-date excess, and the same tables for the later dates.

## Power

Development dates had 27.41 expected onsets in [−1, 0) across roughly 1,750 anchors, or 0.016 per anchor. The test date has 178 heard codas, roughly 150 to 178 eligible, so about 2.4 to 2.8 onsets are expected by chance. Under a Poisson approximation, a doubling of the rate, as on the development dates, is detected with probability 0.34 to 0.40. A tripling is detected with probability 0.71 to 0.76. **A failure would therefore be weak evidence against a doubling.** A pass on 2016-05-12 alone would still be one encounter.

## Data examined before this plan

Coda counts by role and tag on 2016-05-12 (above), the sw133b role-1 row, file checksums, and the movement-only timing check. No movement around 2016-05-12 codas, and no movement summary from sw133a or sw133b.

## Commands

```
D=/path/to/inputs   # S01/, S06/ as in experiments/README.md#lead-and-lag
python -I experiments/s06_extract.py "$D/S06" sw16_133aprh10.mat sw16_133bprh13.mat
python -I experiments/pre_coda_second.py "$D" --calibrate
python -I experiments/pre_coda_second.py "$D" --stage untouched
python -I experiments/pre_coda_second.py "$D" --stage dev
python -I experiments/pre_coda_second.py "$D" --stage later
```

## Changes after this commit

**Scored once after commit 9096871.** The untouched date gave 5 onsets in [−1, 0) s against 4.67 expected, p = 0.50: **does not replicate**. Rule 2 was not reached. The discovery check (rule 3) survived: 56 vs 27.56 by turn time. Results and interpretation are in [T-79](../theories/failed/coda-lead-lag.md#follow-up--the-second-before-a-heard-coda).

What differed from the plan:

- No sw133a heard coda was eligible, so "sw133a alone" is empty, and the test rests on sw133b. Its expected count was 4.67 for 127 anchors, or 0.037 per anchor. That is more than twice the development rate the power section assumed, so the actual power for a doubling was about 0.61, not 0.34–0.40.
- I added sw133a to the T-79 later stage in [lead_lag.py](lead_lag.py), which corrects the T-79 plan. This scorer keeps the untouched tags out of its own `later` stage, so the stages stay disjoint.
- **Clock of sw133a.** The second analyst found that S01's sw133a times run 7,446.34 s later than S14's and than its REC names, on all 52 codas. On S01's times every sw133a heard coda falls at the surface. On S14's times, `--sw133a-s14` makes 20 of the 21 heard codas eligible, and the pooled count becomes 7 vs 5.73, p = 0.35. The decision is the same.
- **Independent recount.** A separate agent rebuilt the counts from this plan and the T-79 plan without reading the scripts. It matched the untouched, development, `--fresh 5` and calibration numbers. It noted that `round(12.5)` gives a 12-sample look-ahead on sw133b's 12.5 Hz file. With 13 samples the untouched count is 4 vs 5.01.
- Added after scoring, exploratory only: `--profile` (0.25 s profile by turn time), `--clear S` (drop codas with a coda of the other role within S s) and `--fresh S` (keep codas with no coda in the previous S s). They suggested the coda-rhythm reading. That reading has not been tested.
