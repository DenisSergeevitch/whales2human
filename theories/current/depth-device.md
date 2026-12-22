# T-863 · Can a second tag preserve a forecast of the same whale's depth?

[@weals-theater · #863](https://github.com/DenisSergeevitch/whales2human/pull/863)
· [plan before scoring](https://github.com/weals-theater/whales2human/blob/d0adc78915b7fac9de230ca60f76117a3fc3d1c2/experiments/depth-device-plan.md)
· [replay](../../experiments/README.md#two-devices-and-one-depth-forecast)

**Inconclusive.** We first needed a useful forecast with the original
instrument. Adding its latest completed feeding flag reduced error by just
0.015 m in one direction and increased it by 0.215 m in the other.
There was too little gain to ask reliably how much a second device preserved.

## A control before interpreting a second recording

The [3S field report](../../SOURCES.md#s164f-double-deployments)
documents two instruments on one sperm whale on each of 5 and 7 September
2019. [#164](../failed/two-tags.md) found matching feeding flags on 248
and staggered minutes on 250. [#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
compared crossings of a depth threshold. Here we keep one depth record
fixed while substituting one acoustic measurement. This differs from
[#739](https://github.com/DenisSergeevitch/whales2human/pull/739),
which changed the animal supplying the cue.

Use the [Wensveen et al. minute table](../../SOURCES.md#s160w-norway-2019-paired-tags).
BUZZ_pres records whether a feeding buzz started in the minute. A zero
can include ongoing sound. At the start of a minute on B predict its
signed change in depth over the next 60 seconds, positive down. Use
only completed flags. No arrival time or external caller is known.
The already measured motion can include responses to the feeding event.
The annotations are assumed available at bin close for this retrospective
check. Neither a causal effect nor a social response is being tested.

The baseline uses depth, the last three signed changes and three older
B flags. The second ridge fit adds B's most recent completed flag and
its interactions with recent motion. With coefficients fixed, replace
only that flag with A's latest completed one. Its bin must have ended
less than 60 s ago. Keep the preceding A bin available for a guard.
For comparison use B's one-minute-older flag or mix the two B forecasts
in proportion to how much of each minute overlaps A's bin. This cannot
reconstruct exact starts, as [#742](https://github.com/DenisSergeevitch/whales2human/pull/742)
also cautions.

## Where the prediction stopped

Train on 5,310 rows from four earlier records (241a/b, 244a, 245a).
From 5,508 rows the first four and final one per tag lose 20, and
178 lack a valid four-flag history. No missing depth windows remain.
Fit neither model on 248 or 250. All these deployments were previously
studied. Only **one** double deployment has staggered clocks.

| A cue → B depth | B rows | Lost at B edges | Invalid B history | A coverage loss | Scored | Different flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 248a → b | 1,466 | 5 | 3 | 901 | 557 | 0 |
| 248b → a | 612 | 5 | 52 | 0 | 555 | 0 |
| 250a → b | 1,155 | 5 | 0 | 7 | 1,143 | 199 |
| 250b → a | 1,154 | 5 | 5 | 2 | 1,142 | 133 |

All retained A flags were binary. Including the auxiliary devices
requires the full table. Devices 248a and 250b contribute zero rows
to either published study mask. These are deliberately included only
for measurement. Neither a second device nor a minute is a second whale.

Mean absolute error in metres on identical B rows, lower is better.

| A → B | No change | Repeat last change | Base | Own flag | Other device | Older | Time mix |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 248a → b | 49.395 | 22.262 | 22.668 | 22.645 | 22.645 | 22.822 | 22.645 |
| 248b → a | 49.975 | 22.837 | 23.053 | 23.027 | 23.027 | 23.239 | 23.027 |
| 250a → b | 45.186 | **22.061** | 22.516 | 22.501 | 22.702 | 22.480 | 22.399 |
| 250b → a | 45.212 | 22.476 | 22.403 | 22.619 | 22.524 | **22.326** | 22.397 |

The aligned 248 flags gave identical forecasts. On 250 the latest
A minute ended 35.2 or 24.8 seconds earlier, respectively. Both tests
had the required 100 rows and 20 disagreements, but neither own forecast
saved the required 0.25 m over the base or beat repeating the last change.
Thus we do not declare that the second device lost a transferable effect.

On disagreements alone, substituting A changed error from 32.127 to
33.285 m and from 33.772 to 32.957 m. The largest costs relative to
own were 30.627 m at B position 10917 using 9770, and 31.284 m at
9772 using 10916 (one-based table positions before sorting). In the
latter case the whale moved 32.701 m deeper. The own prediction was
47.420 m and the substitute 78.704 m.

## Would timing or coverage change this?

Gains below are base error minus substituted error. Dropping each
consecutive two-hour block in turn gives ten omissions in each direction.
These are influence ranges on one animal.

| Test on 250 | a → b | b → a |
| --- | ---: | ---: |
| All scored minutes | −0.187 | −0.121 |
| Omit one block | −0.248 to −0.064 | −0.153 to −0.045 |
| A clock shifted by either ±1 s | −0.187 | −0.121 |
| Extra minute of delay on both newest flags | +0.066 | +0.291 |
| Keep B in either published mask | No rows | −0.130 (1,110) |
| Every fifth B tick | +0.380 (229) | −0.309 (228) |

The extra delay keeps the original rows and older covariates fixed.
It reverses both substituted gains, but the delayed own gains were
only +0.035 and +0.077 m. The alternative timing cannot rescue the primary
test. On 248, shifting A forward by one second makes the latest matching
bin unavailable and produces 154 flag disagreements in each direction.
That is a sensitivity to the decision boundary, without evidence of clock
error.

Two post-score checks clarify coverage. A separate calculation initially
redid the coverage join at the delayed boundary. This gives 1,144 and
1,141 rows and gains +0.065 and +0.291. Carrying A's final flag indefinitely
instead of stopping at missing coverage adds seven rows on 250a → b and
901 on 248a → b, creating 238 disagreements on the latter. Neither reverse
direction gains rows. The replay includes both diagnostics. During checking
we also corrected the displayed age of delayed flags by 60 s. This changed
no prediction.

OpenAI Codex implemented the test. An independent augmented least-squares
calculation using QR and SVD agreed on all 3,397 primary row selections,
flags, outcomes and seven predictions to printed precision. Both readers
used rdata. An informative follow-up needs exact start times shared across
independently annotated devices and a useful within-device benchmark on
new deployments before attributing any difference to a receiver.
