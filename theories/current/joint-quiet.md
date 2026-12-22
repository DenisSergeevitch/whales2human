# Does the same coda precede two quieter pitch traces?

@eugeneasib with OpenAI Codex · [T02](shared-rhythm.md) · [Plan](../../experiments/joint-quiet-plan.md) · [Replay](../../experiments/README.md#joint-settling)

Both tags showed reduced pitch variation in **17 of 51** windows.
The predeclared rule cleared its threshold on reused data. A single
window supplied 25 percentage points of the 31.25-point gain.
This is a candidate for another test. We did not observe attention.

## What was measured

[Two listeners](two-listeners.md) looked for later vocal activity.
[#454](https://github.com/DenisSergeevitch/whales2human/pull/454) compared
a potential caller and a recipient. Here **both** marks are external.
We knew the counts before looking at pitch. The [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
inventory uses 3,933 marks. Match 5–40 clicks with positive intervals
within 2 ms on every gap. Unique in both directions and no competing
wearer pattern on either tag leaves 111. For 92, a prior match in the
same excerpts within 120 s supports a relative offset to 100 ms.
Take the earliest then wait at least 8 s on both tags. This drops 41.
No exclusion based on later voice, including early overlap. This uses
whole patterns retrospectively, so it cannot forecast at click one.

Join each local onset to [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
pitch at 10 Hz. Measure mean absolute successive change over 19 steps
within each 20-sample block. Both post values at [2,4) s must fall
strictly below 0.8 times their own [−2,0) values. Shift both windows
together for controls, which need not be silent. The −4 s check uses
[−6,−4) and [−2,0). Re-pairing uses the product of daily marginals.

| Date | Tags | n | Both | −12 s | +12 s | −4 s | Re-paired rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 8 | 3 | 1 | 3 | 1 | .1875 |
| 2015-03-19 | 078b/c | 2 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 090a/b | 40 | 13 | 7 | 9 | 8 | .2375 |
| 2015-04-01 | 091a/b | 1 | 1 | 0 | 0 | 0 | 1 |

All 51 passed trace checks. We assumed continued attachment within
[release bounds](../../experiments/turn_window.py), with a 30 s safety
buffer. We used local tag seconds, including the [April clock](coda-clock.md).
No absolute 078b/c alignment is required. No independent confirmation
of direct arrival, third caller or perception. Filtering, mounting,
already synchronized swimming, nearby calls and shared stimuli could
all affect these changes. Pitch is only one dimension of movement.

## How fragile is it?

With dates weighted equally, 42.50% vs 11.25% shifted, 8.125% before,
35.625% re-paired. Three gains positive, one tie. Omitting March 31
leaves +37.5 points. Across all omissions the range is +8.33 to +41.67.
Removing rows 2637/2728 on April 1 removes the whole date and puts
the gain below the planned 10 points. On March 19 neither window met
the rule. Shifting the two clocks independently by up to one sample
gives +29.375 to +31.25 points. This perturbation is not a clock bound.

After seeing this leverage we [specified a wider check](../../experiments/joint-quiet-controls.md).
One of 106 nearby shifts reached the equal-date cue rate, **24 of 106**
without April 1. Pooled, none reached 17/51 or 16/50 respectively.
All 51 were usable. These controls overlap and are descriptive. Two
implementations agreed on daily counts. There is no independent split
or calibrated significance test.

Seek repeated events on several new dates with verified source and
wearer clocks. Match on prior pitch trend, swimming phase and activity
before the call. Require the margin after removing any one date.
