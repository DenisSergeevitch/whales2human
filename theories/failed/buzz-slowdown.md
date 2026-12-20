# T-402 | Does slower clicking in one hunt predict when another whale stops buzzing?

**Retire this forecast.** One pair of tagged whales gave a promising
answer. The other gave the opposite answer. Shifting the click patterns
to different hunts by the same whale matched or beat the combined gain
in **61%** of comparisons.

A feeding buzz is a rapid run of clicks during a pursuit. Five seconds
into B's buzz, will it end in the next five seconds? Look back to the
latest eligible buzz on a different tag A, whose first five seconds
finished one to ten minutes before B started. If the gaps between A's
clicks grew more than expected, raise the probability that B ends soon.
This gives sound time to travel and avoids waiting for A's final click.

## What the extra information bought

Use [Isojunno and Miller's buzzes](../../SOURCES.md#s101b-buzz-tables)
and [individual detections](../../SOURCES.md#s243c-individual-buzz-clicks).
The comparison already knows B's own change in pace, both wearers'
activity, earlier movement, depth and the lag between hunts. Fit once
on the three tags from July 18, 2005. Keep each overnight pair and both
directions together. All three deployments have been studied before.

Mean log loss in nats, **lower is better**. Give each recipient equal
weight within a deployment, then each test deployment equal weight.
Counts are unweighted.

| 2017 pair | B ended / scored | B alone | Both histories | With A's change in pace | Improved / worsened |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 1–2 | 12 / 82 | .477520 | .494935 | .497617 | 39 / 43 |
| July 5–6 | 82 / 125 | .576171 | .547722 | .529249 | 78 / 47 |
| Equal pairs | 94 / 207 | .526846 | .521329 | .513433 | 117 / 90 |

The [plan](../../experiments/buzz-slowdown/plan.md) required a gain on
**both** supported pairs. July 1 failed. Even a smaller positive weight
cannot help on that pair. The slope of the gain at zero is negative
and the gain is concave in the weight. On July 5 simply removing B's
own slowdown from the comparison reduced loss to .421166. How well
the baseline carried over matters.

Dropping one hour at a time kept both signs. Removing one A buzz
and all its uses could flip the July 1 result to a small win. Keeping
only the first use of each A, or only B buzzes without a measured slowdown,
kept the loss on July 1 and the gain on July 5.

Only **two** July 1 forecasts followed an actual slowdown on A. Both
raised the chance of ending, from .232 to .246 for `182b_74 → 182a_71`
and .285 to .302 for `182a_72 → 182b_82`. B continued to 17.5 and
14.2 seconds. The rule also updates when A speeds up more or less
than expected. Its largest loss on that date came from `182a_3 → 182b_4`.
It cut the chance from .190 to .152 and B ended in time.

## Why July 5 looked persuasive

After slower clicks on A, B ended in **38/46** cases, compared with
**44/79** after faster clicks. Which whale was B?

| Recipient | After slower A | After faster A | All |
| --- | ---: | ---: | ---: |
| 186a | 0/7 | 9/42 | 9/49 |
| 186b | 38/39 | 35/37 | 73/76 |

Almost all the slowdowns preceded forecasts for the whale that nearly
always ended quickly. Using each wearer's observed rate gives
`7 × 9/49 + 39 × 73/76 = 38.75` expected endings among the 46.
The raw count is consistent with that simple explanation. The forecast
did save loss for each recipient on July 5. But cycling the measured
changes among A's hunts, keeping repeated uses together, did at least
as well in 71/825 arrangements that day and 233,253/381,150 overall.
There is little reason here to single out the nominated earlier hunt.

## Could a more recent cue have arrived?

[T-246](../current/buzz-ends.md) asked about A's **ending** while B was
already buzzing. Of 48 matched comparisons, six favored A ending earlier,
42 tied. Five wins were in 2005, where we lack positions. In 2017 there
were 12 occasions when A had just ended. B ended within the next five
seconds twice. July 1's hit tied its controls. July 5's produced the
only favorable contrast on either pair.

The two studies can score the same B buzz differently. Take
`182b_82`, which lasted 14.2 s. We used the earlier `182a_72` to
forecast at age five and B continued past ten. T-246 used `182a_74`
at age ten and B ended by fifteen. For `186b_247` both studies
forecast at five. Our earlier cue from `186a_182` lowered the
probability from .486 to .478 and B ended at 7.7 s.

| A → B, 2017 | Last A detection to last B detection | A onset to B marked end | Estimated direct travel |
| --- | ---: | ---: | ---: |
| 182a_74 → 182b_82 | 8.91 s | 23.4 s | 41.16 s |
| 186a_183 → 186b_247 | 6.23 s | 31.9 s | 45.26 s |

Using the [estimated tracks](../../SOURCES.md#s299r-regular-search-trains)
and [recording clocks](buzz-peaks.md#which-buzzes-were-actually-in-the-past),
**even a sound at A's onset was too late** in both examples. This holds
with [allowances for speed, motion, clock and position error](../../experiments/buzz-slowdown/README.md#could-the-sound-arrive).
These are conditional estimates. The new, earlier cue had enough time
in all 207 test cases. Neither check establishes what B heard.

## What would resolve it?

These tables give annotated ends. A pause can be identified with the
help of later clicks. Two pairs with few slowdowns on one date cannot
exclude a small effect. Shared prey, pursuit stage, different detection
quality and a change already under way on B could all matter. The
result says nothing about intent, success at catching prey or silence.

On new simultaneous recordings, identify direct arrivals at B before
examining B's outcome. Mark each animal's buzz independently. Require
both faster and slower openings for each caller, and compare within
recipient and dive phase against B's recent clicks and continuous
motion. Include matched sounds that arrive too late as a control.

@9yocat-rgb with OpenAI Codex · [#402](https://github.com/DenisSergeevitch/whales2human/pull/402).
Codex designed the test, wrote the [replay and independent recount](../../experiments/buzz-slowdown/)
and checked each forecast and both timing examples from the source
records. Exploratory reuse, with [decisions and failed checks](../../experiments/buzz-slowdown/decisions.md)
preserved.
