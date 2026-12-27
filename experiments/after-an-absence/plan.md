# Can earlier pulse measurements identify a return after a long gap?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

**Primary · Dominica dive labels.** Extend [T-2547](../../theories/failed/photo-names.md)
and [T-2588](https://github.com/DenisSergeevitch/whales2human/pull/2588).
We know prior results, including weak separation with future references.
Use all 39 printed rows in experiments/photo-names/output.txt (lines
3–41, first five pipe fields). Use worksheet as a stratum, no genealogy
inferred. S120 pulse spacings and S1645B sightings, existing join only.
Collapse by sheet, photo ID and date to median spacing. Process dates
strictly forward. Gallery entries are medians of earlier daily medians
of each ID on that sheet, no current day and no look-ahead. Test
whether the nearest spacing recovers the photographed ID after ≥30
calendar days since its last observation. Require at least two prior
IDs including the true one. Compare with choosing the most recently
seen ID, fractional credit across ties for either method. Report pooled
and equal-date averages, shorter gaps, gaps ≥90 days, no gallery,
one candidate and previously unseen IDs separately.

Also return a name only if nearest distance ≤.050 ms and every rival
≥.100 ms away, with at least two candidates. Count correct, wrong and
abstentions including false names on newcomers. Evidence for long-gap
resolution needs ≥10 primary queries over ≥5 dates, equal-date score
≥.75 and ≥.15 above recency, positive gain dropping each date and
rebuilding the whole gallery. Report empty folds. Photographs are
dive labels, not verified acoustic emitters. Missing observations
are not evidence of continuous silence.

**Secondary · Hawaii dialog proxy.** Use [S08](../../SOURCES.md#s08-hawaiian-array)
on T-1539 and T-2686 tables used in [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934).
Zero-based table rows, integer stem seconds per minute. Within literal
encounter require full minute-table coverage of the preceding 300 s
and no other likely (≥.5) start in [−60,0) within .300 ms of the
query delay, including rows lacking pulse estimates. For query and
candidates require likely ≥.5, no double/echo/endfire, quality ≥1.2
and front/rear spacing within .100 ms. Compare the nearest pulse
spacing on [−300,−60) vs most recent start, later start then higher
index for ties. Do not select candidates on direction. Require ≥2
candidates. Count hits within .300 ms of query delay, include cases
where none match. Report by field, sensitivity at 30 and 120 s
instead of 60. Exploratory only. Earlier selection for short links
can remove long-gap cases. Local delay can change with ship motion.
No inference of individual identity from this proxy.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
