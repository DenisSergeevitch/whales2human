# Does one whale's quick return predict another's?

@ormeilu · 2026-12-20 · exploratory · follows [T02](../theories/current/shared-rhythm.md)
and [F01](../theories/failed/rapid-invitation.md). Here a return is a whole
feeding buzz, a rapid series of clicks. A and B wear separate tags.
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95) studied
buzz presence in minute bins. [#101](https://github.com/DenisSergeevitch/whales2human/pull/101),
[#119](https://github.com/DenisSergeevitch/whales2human/pull/119),
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121) and
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123) studied
features during a pursuit. Same deployments, new forecast at its end.
I saw those reports, the source documentation, header and first 196a row,
no aligned gaps. No fresh biological replication.

## Clock and eligibility

Read only the btab CSV from Isojunno & Miller (2018), [Data Sheet 1](https://doi.org/10.3389/fevo.2018.00200),
SHA-256 of ZIP 2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5.
Use all timed, positive-duration audited rows on these tags, in start
order. Keep unclassified marks. Ignore state, IBI and pause fields.
Add sfromtot then duration to UTC attachment, round to milliseconds.

- Develop on 18 July 2005, sw05_199a/b/c at 13:05:47, 14:43:15,
  16:57:12 ([Teloni et al. Table 1](https://doi.org/10.1016/j.jembe.2007.10.010)).
- Reserve 1 and 5 July 2017 together, sw17_182a/b at 17:00:35 and
  17:17:16, sw17_186a/b at 17:03:51 and 23:08:53
  ([Lam et al. Tables 3.7–8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Keep both directions and midnight crossings together. Require all
  inputs and scored next start in the same interval between experiments.
  Use UTC 17:36–22:18, 22:58:01–00:54, 01:34:01–03:28, 04:08:19–05:39
  for 182 and 23:40–04:12, 04:52:01–08:32, 09:12:01–10:33 for 186,
  end exclusive. Use the full 2005 group. Require no inferred silence.

At the marked end t of each B buzz predict seconds to B's next marked
start, capped at 600. Only score positive follow-up evidence. Count
unobserved, overlapping or out-of-period next starts separately.
For B and A require an immediately previous buzz with end-to-start
gap in (0,600] seconds. Take the latest other-tag end 30–600 seconds
**before B's current start**, breaking ties by tag name. No backfill on
failure. Require both buzzes on each side inside the period, finite
current mean depths and vertical speeds. One forecast per B end.
This retrospective forecast assumes known boundaries and movement
summaries. The buffer allows uncertain propagation and clocks but cannot
show arrival. B may already be pursuing prey. Shared prey, depth and dive
phase could drive both clocks.

## Scoring and failure

Transform seconds with log(1 + seconds). Fit once on 2005 complete cases.
History H is ridge with unpenalized intercept, column population SD
scaling (constant to zero), penalty 10 on summed squared errors.
Use B's last transformed gap, log duration, depth, depth squared and
vertical speed. Context C adds A's log duration, depth, vertical speed,
absolute depth difference and log(1 + age of A end at B start).
Forecast F = C + 0.1 × (A's transformed gap − B's transformed gap).
A quicker return should shorten B's wait relative to C. Clip each final
prediction to [0, log(601)]. No new fitting on 2017.

Primary score is mean squared log error per recipient then equal
recipient weight per date. Require at least 20 scored per day and five
per recipient or call coverage inconclusive. Require F to beat C by
at least 2% and beat H on **each** reserved day. Demand positive C−F
after deleting the most reused A buzz and in the subset where B's
previous buzz ended before A's current start (prior pace predates cue).
Rotate A's gap across distinct used A buzzes in time order within tag,
retaining reuse, all combinations of offsets including zero. Require
at most 5% as good as actual by date. This is a timing diagnostic,
not independent trials. Also compare the opposite sign and ±10 s shifts
of A's clock. Failure of the main error target with coverage retires
the rule here. A gain dependent on alignment assumptions or failing
other guards remains inconclusive.

Run python3 -I experiments/search_time.py feed1.zip --details, then add
--test once after freezing code. Print source keys, observed gaps,
forecasts, misses, exclusions, date and deletion checks. Independently
rebuild the joins and scores. Preserve failed attempts and used dates.
