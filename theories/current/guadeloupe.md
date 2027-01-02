# T02 · One received pulse can support two apparent rhythms

**No pair qualified off Guadeloupe.** At 13:50 UTC two histories
with median periods **658.5 and 524.75 ms** shared the very same
pulse and possible reflection. Across all 25 sampled minutes, every
pair close enough in time to make a forecast reused at least one mark.

@vezmenov used OpenAI Codex to select the new archive, plan and
implement this [shared rhythm](shared-rhythm.md) check, repeat the
measurements independently and write the records.
[Plan](../../experiments/guadeloupe-plan.md) e1e601e, detector ae5d7a4
and a055a8f, [replay](../../experiments/README.md#guadeloupe-echoes).

## What was being predicted

[Pacific avoidance](pacific-arrival.md) moved B's next arrival 10 ms
away from the next projected A pulse if the projections came within
10–100 ms. Repeat here at B's fourth pulse plus 60 ms, using only
earlier A within one A period. Compare B's own three-gap median, last
gap and the opposite move. A nearest half-cycle decoy gives the same
direction as the opposite move at these periods. Require at least
ten scored cases across three minutes, 1 ms saved against both own
forecasts, better than controls and robust to dropping any minute.
Masking or changes already under way could mimic avoidance.

Unlike the [Hawaiian array](hawaii-pace.md), here we have one
receiver. [Le Gall, Ponchart and Menut, S188G](../../SOURCES.md#s188g-guadeloupe-echoes)
report sperm whales in the area, other cetaceans and vessel trials.
These files have no per-click species or identity labels. One new
date, 9 March 2025, no fitting, one possible encounter, no claim of
an independent biological replication.

## A test of acoustic paths

Take every tenth minute of 241 in file order. Filter causally at
4–30 kHz. Keep quarter-millisecond energy peaks above a local
threshold from the previous whole second. Ignore the first second
and final 4 ms. In a flat-surface model the real and image receivers
are 80 m apart. Their distances to a source differ by at most 80 m,
or 53.33 ms at 1500 m/s. Test 12–54 ms, allowing a small margin
at the top and giving up short returns. On a 1.5 ms snippet require
the strongest absolute cosine within half a millisecond of a later
peak to be inverted, magnitude ≥.65 and amplitude ratio .07–1.

Of **20,807** peaks the screen tested 17,466 short and 13,854 long
peak pairs including the registration margin. Drop multiple proposed
reflections, shared reflections and earlier peaks themselves marked
as reflections, in that order. Apply these exclusions within each
condition separately. Controls flip the sign or place the window
beyond the nominal surface limit.

| Condition | Hits | Multiple / shared / earlier | Kept | Tight four | Regular two / three / four |
| --- | ---: | ---: | ---: | ---: | ---: |
| Inverted | 1,343 | 98 / 50 / 36 | 1,159 | 778 | 525 / 180 / 74 |
| Positive | 541 | 40 / 29 / 16 | 456 | 41 | 28 / 3 / 0 |
| Inverted 60–102 ms | 395 | 32 / 34 / 6 | 323 | 7 | 9 / 0 / 0 |

At each retained peak take the last four including it within 1 ms
of its delay. Require total delay range ≤1 ms. For regularity
all three gaps must be .35–1.5 s, each within 15% of their median.
Shorter histories are diagnostics. At 13:40, 13:50, 14:00, 14:30,
14:40, 14:50, 15:10, 15:20, 15:30, 15:40 and 15:50 the counts
were 4, 8, 8, 2, 7, 14, 7, 10, 1, 2 and 11. All other minutes
gave zero. Removing one minute leaves 60–74 regular windows and
still no pair. This range describes concentration within one date.

A regular series is easier to recover in the physical window.
This could reflect surface returns, other multipath, vessel signals
or repeated transients. At 14:50 the strongest unique match starts
at sample 3419296 with lag 4382 samples (17.117 ms). The filtered
cosine is −.96558. At the same alignment, mean-centered correlations
are −.95931 raw and −.96560 filtered. Neither coefficient identifies
the animal or establishes a path to another whale.

## Why the forecast stopped

The 74 histories require disjoint arrival marks and a second recent
history with lag ranges at least 4 ms apart before comparing phase.
Zero satisfied that condition. There are no measured errors, missing
targets or estimated effects on a second animal.

**Post hoc recount** (338e94b). These windows used just 190 distinct
starts. Fifty windows shared a mark with another window. Even ignoring
lag separation entirely, only 27 ordered pairs met the recency rule.
Of these, 23 reused three starts. All four others reused one. There
was no disjoint pair for which to estimate a maximum separation.

At 13:50 the histories ending at samples 14068832 and 14156256 have
different periods. Both contain sample 13881120, matched to a peak
at 13884640 with registered lag 3526 samples and cosine −.793. That
same mark enters **five** regular histories. One assignment per
reflection alone cannot protect a comparison of rhythms.

Adding two artificial sources with 19 and 39 ms delays in the
12:30 minute recovered **150/150** starts and lags and 19 scored
approaches. Neither control recovered any planted pair. This checks
an easy exact-copy case, with no assurance of sensitivity to real
signals. A second calculation using integer WAV samples, direct
filter coefficients, sliding normalized windows and explicit
neighborhood tests reproduced all 25 short-pair, inverted, retained
and regular counts. Next, measure simultaneous directions on an
array and test for genuinely disjoint histories before projecting
either rhythm. The unused 216 minutes share this date.

**Follow-up, 21 December 2026.** [Checking the other 216 files and all 240 cuts](guadeloupe-remaining.md) found six separated pairs in those files. All projected arrivals were too far apart for this forecast. Recutting the recording added no opportunity. The original counts above stand.
