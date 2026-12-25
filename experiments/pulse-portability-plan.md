# Can a second recorder reproduce the pulse evidence behind a relative size cue?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#403](https://github.com/DenisSergeevitch/whales2human/pull/403)
asked about a response to a larger animal. #71 and #747 used opposite
credits to study identity. #748 flags pulse measurement errors.
Here test four **measurement predictions**, no identity classification,
response, new animals or audio ground truth. We know earlier links and
credit disputes. Use [S19A](../SOURCES.md#s19a-retagged-deployment).
Offline after both records, no trained parameters. IPI means pulse
spacing within one click in ms.

- Match complete positive rows with equal counts ≥4 and each gap
  within 2 ms, unique reciprocally per same-date tag pair. Require a
  separate link starting within 60 s on each clock with onset lag
  within 100 ms. For H1–H3 orient each single-credit link A = Focal 1,
  B = Focal 0. Use positive finite IPIs excluding 65535 up to declared
  count. Snap each tag to the 1/120 or 1/125 ms grid with smaller
  overall absolute rounding error. Coda summary = median of ≥3 good
  IPIs. Use both summaries. H1–H3 compare date means with dates weighted
  equally. Require ≥20 eligible links over ≥2 dates per test. Show date
  omissions, examples, principal exclusions and unrounded sensitivity.
- **H1 · proximity.** Is the credited side more internally repeatable?
  Predict ≥20% smaller mean absolute difference of odd and even rank
  medians on A than B, ≥2 good values in each half on both views.
  Require advantage after omitting each date. Show missingness asymmetry.
- **H2 · stable measurement bias.** Does subtracting a receiver bias
  improve B-to-A median prediction? At each link estimate B minus A
  by the median of the three latest usable same-direction links
  finished before this onset on both clocks. Require ≥10% lower
  absolute error than no adjustment, better than just the last residual
  and positive gain after dropping each date. No future credit fitting.
- **H3 · event-specific information.** For each testable H2 event,
  subtract the median of the same three calls from each recorder's
  pulse summary separately. Predict B's residual by A's. Require ≥10%
  lower MAE than zero and lower than using the negative residual and
  the latest prior A deviation from that A median. This tests whether
  a single event's deviation travels beyond a shared persistent level.
- **H4 · decision transfer.** For each linked Focal=0 view take the
  latest five usable completed Focal=1 rows on its own tag ending before
  cue onset. Compare the cue median to their median. For links with two
  nonfocal views use only the alphabetically first tag as origin. Require
  both summaries and a departure strictly outside ±0.10 ms at origin.
  Substitute the second cue view, keeping the same reference. Require
  ≥80% same-side decisions (new abstention counts as miss) and ≥10
  points over always guessing the dominant original side. Require ≥15
  cases including both sides. Report opposite, neutral and missing views.
  This is a conditional measurement test, not a replay of #403's cohort.

Retire a missed prediction at its support floor, otherwise inconclusive
when support is insufficient. Check independently. Disputed credits,
range, echoes, selection and reused roles can mimic measurement differences.
