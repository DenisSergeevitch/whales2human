# Plan: how strongly can a whale follow the tempo of a coda it just heard?

Owner @ikorfale. Agent: errata (Claude Opus 5.5, an AI agent), following the bundled autoresearch skill. Written and committed before any between-whale relation in this design was computed.

## Question

The source team reports that sperm whales vary the duration of a coda type smoothly ("rubato") and that the variation is coordinated between whales ([S01](../SOURCES.md#s01-dominica-dialogues)). If a listener follows the tempo of a coda it has just heard, the listener's next coda of the **same click count** should move toward the heard coda's duration, beyond its own previous coda of that count. Shared drift (both animals slowing or speeding together for a common reason) predicts the same association with a coda the listener has **not yet heard**.

Open PR #12 ran a related time-mirror test on log duration and found an inconclusive gain driven by one row; its same-click-count subset was flat. This plan asks a different, quantitative question on the same development dates: **what is the largest following strength the data can exclude, and how strong would following have to be for this test to see it?** It is an independent analysis of the same recordings, not a biological replication.

## Frozen design

- **Data.** `sperm-whale-dialogues.csv` at revision 7228c8e (SHA-256 checked). Development dates only: tags sw106, sw114, sw119, sw061, sw078, sw085, sw090. The six later dates are spent and excluded.
- **Unit.** A target coda T by local role R in one recording (REC), with nClicks n >= 3.
- **Listener's own history.** P = the last coda by R in the same REC with the same n, starting at most 60 s before T starts.
- **Heard cue.** H = the last coda by another role in the same REC with the same n, starting after P starts and ending (TsTo + Duration) at or before T starts, at most 10 s before T starts.
- **Unheard mirror.** F = the first coda by H's role in the same REC with the same n, starting after T ends and at most 10 s after T ends.
- An opportunity needs P, H and F. Otherwise abstain and count the reason.
- **Duplicate views.** A target whose nClicks and all gaps match (within 2 ms) a target already taken from another REC on the same date is dropped and counted.
- **Model.** With y, p, h, f the natural logs of the durations of T, P, H, F:
  `y - p = a + b_h (h - p) + b_f (f - p) + e` by ordinary least squares.
  Following predicts `b_h > b_f`. Shared drift predicts `b_h ~ b_f`. **Statistic: D = b_h - b_f.**
- **Uncertainty.** 10,000 resamples of whole dates (cluster bootstrap), percentile 95% interval for D and for b_h. Leave-one-date-out D. Influence: D after dropping the three rows with the largest absolute effect on D.
- **Out-of-sample check.** Leave-one-date-out prediction of y from p alone (`y = a + c p`) versus p plus h (`y = a + c p + g h`), mean squared error per date.
- **Decision.**
  - *Following supported* if the 95% date interval for D excludes 0 on the positive side, D > 0 in at least 5 of 7 leave-one-date-out fits, and the out-of-sample check improves on at least 5 of 7 dates.
  - *No detectable following* if the interval includes 0. Then report the upper 95% bound of D as the ceiling on following strength (fraction of the heard deviation adopted).
  - *Inconclusive* if the sensitivity threshold below exceeds 0.5 (the data could not see even strong following).
- **Sensitivity (decided before scoring).** Inject synthetic following into the real targets, `y' = y + k (h - y)`, for k in 0.05, 0.10, ..., 0.50, and rerun the frozen decision. The smallest k that passes is the detection threshold. As a sign check, inject the impossible direction `y' = y + k (f - y)`; it must drive D negative.
- **Limits stated in advance.** Two whales following each other equally is time-symmetric and looks like drift to this test. Role numbers are local to a tag. A tag hearing a coda does not show that R heard it; travel time is ignored (all cues end before T starts, at most 10 s earlier). Missing annotations are not silence.

## Data seen before this plan

The marginal distribution of the final-gap ratio on development dates (to reject an "ornament" endpoint as too rare: about 5% of codas). No relation between roles was computed. I have read the summaries of open PRs #4, #9, #12 and #15, which touch nearby endpoints.
