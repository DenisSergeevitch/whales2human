# Can pace reconnect two tracks better than loudness?

29 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

Imagine that the direction labels are hidden on the later of two minutes.
Match the faster track to the faster one two minutes later. I expect this
to recover more labels than matching the louder to the louder. Pace could
stay distinctive despite a change of aspect. The rival is persistent
received level from stable paths and range while the two tracks share pace.

[Own pace](../../discoveries/own-pace.md) compared successive recordings
in the Northeast Channel. We share no encounters with that study, but
reuse deployments from [shared pace](../../discoveries/shared-pace.md).
A win **within the same two minutes and pair**, where both tracks share
background and time of day, would distinguish the two matching rules.
This is a retrospective audit of information in a table. It can tell us
whether to prefer pace when direction is withheld. No progress check,
animal identification or listener response is at stake.

## Two independent recording panels

Use the [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks,
based on @abarsegov's methods, from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Credit University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Verify [input hashes](inputs.sha256) before use. Include all listed
recordings by UTC start, endpoints inclusive.

| Panel | Recorders | UTC dates |
| --- | --- | --- |
| Blake Escarpment | BLE2017-501 | 2017-11-29 through 2018-06-10 |
| Four other sites | HAT2018-381, WIL2018-379, SAV2018-505, JAX2018-494 | 2018-06-12 through 2018-11-04 |

No fitting, no pooled verdict. Distinct sites, seasons and instruments.
No shared files with [#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580)
(Blake from November 6 and Northeast from 2022) or
[#2099](https://github.com/DenisSergeevitch/whales2human/pull/2099)
(AMAR705). Inspected published work, code, schemas, file coverage, day
labels and counts of multi-track recordings only. Public data already
tracked and studied, outside the launch and private batches. No new
recording claim. Group all sites by UTC date of file start, including
any file crossing midnight. Never bridge recordings. Reject undated
input. Mark both panels used even if support fails. Animals may recur.

## Exact comparison

1. Follow [known faults](../../tools/known-faults.md) and the table guide.
   Use corrected bearings including the inverted Blake array and leaning
   Wilmington array. None of the listed dead stretches. Ignore depth,
   speed and heading. Drop days marked other, keep unknown (8 kHz limits
   species assignment), require recording fit ≥70%, exclude whole files
   with any slow bout to limit masking. In whales require steady ≥60 and
   0.5 ≤ uneven <10. Missing required numbers fail their screen.
2. Within a file take all unordered surviving track pairs. For each minute
   m listed for both, require both rows also at m+1 and m+2. Require at
   least 12 clicks and a bearing in each of the six rows and ≥20° circular
   bearing separation at all three times. Require interval and loud in
   all four endpoint rows. Keep overlaps. Minute zero starts at file
   onset. One 8 kHz array clock, no offsets or propagation adjustments.
3. After the file is processed, use only the two endpoint **ranks** per
   cue to match. Score 1 if the sign of A minus B stays the same, 0 if
   reversed, ½ on any tie, using published precision. Use median steady
   interval (smaller is faster) and median level above background in dB.
   Count both decisions once per pair-window, including all misses.
   Swapping later labels gives the exact complementary score, random
   assignment averages ½. For context also match by the smaller sum of
   circular bearing distances over both links, splitting ties. Geometry
   helps define the labels and is unavailable to the two rules.
4. Average windows inside each UTC date then dates equally per panel.
   Primary gain is pace minus level. Resample whole ISO start weeks
   with replacement, drawing as many as observed, retaining all their
   dates with multiplicity. For each panel separately use Python
   random.Random(2986), choice over sorted weeks, 10,000 draws. Report
   sorted gains at zero-based 249 and 9749. Show leave-one-week-out
   range and separate counts by date. Intervals describe sampled weeks,
   with limited precision when weeks are few.
5. Require ≥5 scored weeks and ≥20 windows in each panel. Prefer pace
   only if both gains are ≥5 percentage points (one extra correct match
   in twenty), both lower limits exceed zero, pace beats ½ in each
   and every week deletion leaves positive gain. Retire that advantage
   if a supported panel's upper limit falls below five points. Otherwise
   unresolved. Check ≥40° separation and independently both whole-track
   levels ≥20 dB ([selection concern](https://github.com/DenisSergeevitch/whales2human/pull/4270)).
   A nonpositive or absent gain in either check blocks promotion.

The [tracker](../whale-minutes/listen.py) links by direction but requires
steady clicks, so it can select for regular and audible tracks. Its echo
screen cannot guarantee direct paths. No independent check of clipping,
overlapping sources or switches. No sender, recipient, hearing or causal
order assigned. For that we would need independent positions or tags.

Run `python3 -I experiments/track-ranks/score.py` from the root. Report
the funnel, correct, reversed and tied counts, dated scores and individual
misses. Check the decisions with a separate implementation before review.

## Additional checks fixed before scoring, 29 December

[T-4429](../../theories/current/own-other-adeon.md) needed pulse spacing
for candidate identities. Here the 8 kHz recordings lack this marker,
so the target is strictly the local direction label. Bearings are relative
to the array. The Hatteras tilt limits depth estimates, which we omit.
The concurrent [#5034](https://github.com/DenisSergeevitch/whales2human/pull/5034)
uses later deployments from November 14 onward.

Also report a descriptive check following [T-4270](../../tools/whale-minutes.md#would-a-fast-whale-still-be-found-with-half-of-its-clicks).
For every track with whole interval ≤0.66 s require at least one row in
halved.csv.gz with steady ≥60, 0.5 ≤ uneven <10 and interval 0.8–1.2 s
inclusive. Keep slower tracks. Apply this check alone to the primary
windows, with no vote. Missing comparisons never count as silence.
For the exclusion counts check endpoint completeness before separation.
