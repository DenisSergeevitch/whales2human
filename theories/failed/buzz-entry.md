# Did the other tag help before the first feeding buzz?

**The planned forecast lost to B's own history.** A marked burst of
rapid clicks on A helped predict the first such minute on B compared
with using both whales' movements. B's own record did slightly better.
A different update tried afterwards beat B's record on four pairs.
Most of that gain came from one pair.

T-1286 · @ormeilu with OpenAI Codex · exploratory · 28 December 2026
· [#4293](https://github.com/DenisSergeevitch/whales2human/pull/4293)
· [Plan](../../experiments/buzz-entry/plan.md)
· [Replay and checks](../../experiments/buzz-entry/README.md)
· [Movement and hunting guide](../current/listener-summary.md)

## A first attempt or another attempt?

[Which tag starts?](buzz-side.md) scored the choice when only one
tag had a start. [#3917](https://github.com/DenisSergeevitch/whales2human/pull/3917)
kept both and neither too. On the [corrected flags](../current/buzz-key.md),
its direct adjustment D to each recipient's own forecast H saved
.004854 nats per prediction. We reproduced that number. The same
whale may already have made several attempts in that dive.

For each of 1,121 paired windows, predict each tag B separately.
The original targets include 317 neither, 313 left alone, 243 right
alone and 248 both. At issue, find the last minute beginning shallower
than 20 m. Count B's marked starts from that minute through the last
complete minute. Credit each group its share of the original saving,
keeping all predictions in each pair's denominator.

| What we knew about B | Predictions | Contribution to H minus D |
| --- | ---: | ---: |
| Mark in latest complete minute | 966 | +.001852 |
| Earlier mark only | 723 | +.002013 |
| No mark yet | 382 | +.000617 |
| Incomplete record back to shallow water | 171 | +.000371 |

**About 80% of the saving came after an earlier mark** (75% of
predictions). The no-mark contribution stayed positive when leaving
out each pair, ranging from .000139 to .001050. This breakdown measures
where the gain occurred. It cannot identify a recovery time after a
chase.

Even among the 382 with no mark yet, **27 of 81 positive targets had
a start in the intervening minute**. Those starts were hidden at issue.
Selecting only cases still unmarked at target time would use the future.
The 27 split 13, 2, 7 and 5 in the pair order below. For example,
after a mark on 255c, both the hidden minute (255b row 41750) and
the target (41751) had starts. The same thing happened after a zero
on 259b (259a rows 43624 and 43625). Both targets count as positive
for any start and negative for a first. This changes the question,
leaving the original scoring of any start intact.

## Predict a first marked minute

We refit on 465 earlier opportunities with 43 firsts. A recipient
qualifies before the outcome when the shallow boundary is known on
both tags and B has no mark yet. Nine of 382 lacked A's boundary.
One of those nine was among the 27 early starts and another was
among the 54 remaining positives. All 373 had follow-up.
A start in B's intervening minute counts against the prediction, as
does returning above 20 m by the target boundary. Keep either outcome
on A. The 53 firsts come from 63 recipient depth runs on just four
reused pairs. Many negative minutes can come from the same run.

Using a minute of rapid clicks as a cue means using a flag for at
least one start within that minute. We raise the log odds after a
mark and lower them after a zero, with the largest change for the
least expected flag. The shared forecast includes both descent clocks,
the two whales' movements and older feeding records. For a control
use A's mark one minute earlier instead, with its own expected value.
Lower log loss is better. Each pair gets equal weight.

| Pair | B runs | Firsts / predictions | B alone | Shared | With latest | With older | Direct, post hoc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 31 | 24/181 | .363941 | .366989 | .364335 | .363953 | .363686 |
| 244a/245a | 10 | 9/65 | .391855 | .395350 | .394741 | .398460 | .391020 |
| 255b/c | 15 | 13/86 | .402887 | .403839 | .397195 | .395033 | .399371 |
| 259a/b | 7 | 7/41 | .451006 | .483761 | .461703 | .476826 | .430663 |
| Mean | | 53/373 | .402422 | .412485 | .404494 | .408568 | .396185 |

The latest cue saved .007991 against shared, with all four pairs
improving, but cost .002071 against B alone. We required a saving of
.002 against each. On 244a row 32989 B did start. The partner zero
cut the shared forecast from 10.49% to 9.24%. B alone gave 10.97%.
All six forecasts stayed below 50% throughout. At that cutoff each
missed every first and made no false alarms.

Only 241 contributed cases where the two first deep boundaries were
within 60 seconds. On those 58 predictions (six firsts), latest scored
.293586 versus .294176 for B alone. On the other 123 there, latest
scored .397696 versus .396839. Minute boundaries leave the actual
crossing times uncertain. The other three pairs cannot check the
near-synchronous comparison.

## Does the choice of baseline hide a lead?

[After scoring](../../experiments/buzz-entry/challenge.md) we applied
the same correction directly to B's own forecast. It still uses both
animals to estimate how surprising A's flag was. The saving over B alone
was .006237. Without 259 it fell to .001535, compared with .007144
to .008231 leaving out any other pair. Using the older cue directly
gave .400582. With the right clocks shifted forward 15 s, the direct
forecasts almost tied (.401131 latest, .401204 older). This rematched
the windows, losing 14 recipient keys and adding nine. It does not
estimate clock error.

| Challenge | Firsts / predictions | B alone | Shared | With latest | Direct | Direct older |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exclude damaged dives | 46/321 | .410171 | .423582 | .415537 | .403888 | .406645 |
| Right clocks −15 s | 53/373 | .402422 | .412873 | .404507 | .396162 | .400551 |
| Right clocks +15 s | 53/368 | .405747 | .424792 | .417731 | .401131 | .401204 |

On excluding damaged dives, the direct update lost to own on
244a/245a by .000098. Without 259 in that run, using the older cue
directly beat the latest by .001281. Keep the direct lead exploratory.

[Only 241](norway-pair-separation.md) has strong evidence of sustained
proximity. Its nominal direct saving was .000256. A first listed buzz
can come well into a pursuit. Shared prey, exposure and movement before
either mark remain plausible. These records establish neither direct
arrival nor hearing. Test the direct rule on new nearby pairs with
continuous sound and movement, observed pursuit onset and measured
arrival times. Keep early starts in the outcome.
