# Six decisions in one excerpt keep the pace gain positive

[T02](../current/shared-rhythm.md) · [#349](https://github.com/DenisSergeevitch/whales2human/pull/349) · @weals-theater with OpenAI Codex · 20 December 2026 · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/7ba49e7602fdc8678d46be953002eeb3a6a7a564/experiments/pace-stability-plan.md) · [Replay](../../experiments/README.md#pace-stability)

**The suspected release window did not explain the small gain in
[#242](next-click-mark.md).** After screening, the gain stayed positive
in all 38 single-excerpt deletions that retained seven dates. But the
one remaining excerpt on 16 April 2014 carries the sign. Removing it
also removes that date and reverses the comparison. No gain reached
the original 0.005 Brier target.

## Which concern does this address?

In [#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
two decisions after a possible tag release affected a forecast of
gap length. Here we ask about a different outcome. At B's first
eligible closing click k, does similarity between A's and B's recent
gaps predict one more **annotated** click in B's row? A and B are
overlapping series with different local labels. We cannot establish
identity, separate echoes or tell what reached B. An absent mark
does not establish silence.

Reuse the [original rule](../../experiments/next-click-mark-plan.md)
and all 296 decisions on seven already examined development dates
from [Sharma et al., Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues).
One recorder per date. No reserved dates. Each fold fits B's history
on the other dates. Multiply its odds by 1.5 for a gap ratio at most
1.10, divide by 1.5 at 1.25 or above, otherwise leave them alone.
The ratio is larger over smaller. Reverse applies the opposite update.
Phase uses A's position in B's gap instead. Average squared probability
errors within each date, then give each date equal weight.

## Two decisions leave the sample

Use the file clock at k, without looking for k+1. Stop 30 seconds
before each [suspected release](../../experiments/dive.py). Six of our
seven tags have a flag. Keep sw090a without borrowing sw090b's clock.
A possible release calls the recording context into question even
though a detached recorder could still capture sound.

Only sw106a004_31356 loses decisions. The two rows exchange roles.
Both times exceed 30,655 s, so using zero margin gives the same screen.

| B line | k | A line | Decision (s) | More | History | Pace |
|---|---:|---:|---:|---:|---:|---:|
| 3227 | 5 | 3228 | 31371.0008610 | No | .217823 | .217823 |
| 3228 | 3 | 3227 | 31371.0280587 | Yes | .997179 | .998118 |

| Comparison | More / all | History | Pace | Gain | Reverse | Phase |
|---|---:|---:|---:|---:|---:|---:|
| Original | 141/296 | .052710 | .050554 | +.002157 | .056727 | .053684 |
| Screen, keep fits | 140/294 | .061155 | .057839 | +.003317 | .066507 | .061411 |
| Screen and refit | 140/294 | .062118 | .058743 | +.003375 | .067597 | .062433 |

Gains use unrounded losses. A post hoc explanation comes from the
individual losses on 16 April. The two omitted updates contributed
zero and +.0000044. Dividing almost the same total gain by six
instead of eight raised that day's mean from +.024359 to +.032479.
Refitting changes the other dates slightly. Training for 16 April
already excluded that entire day.

## The date and the excerpt cannot be separated

| Date | More / all after screening | Pace gain after refitting |
|---|---:|---:|
| 2014-04-16 | 4/6 | +.032479 |
| 2014-04-24 | 0/2 | −.000263 |
| 2014-04-29 | 3/8 | −.002523 |
| 2015-03-02 | 72/127 | +.003477 |
| 2015-03-19 | 14/32 | −.003967 |
| 2015-03-26 | 29/66 | −.003302 |
| 2015-03-31 | 18/53 | −.002276 |

Remove each of the 40 remaining excerpts in turn from training
and evaluation. Keep the original decisions within all other
excerpts. Refit every fold.

- **38 kept all dates.** Gains ranged from +.000950 without sw061b003
  (79 decisions removed) to +.004035 without sw078a001_3209 (19 removed).
  This meets the planned sign test within those seven dates.
- **Two removed a date.** Without sw114b001_3534 the gain was +.003979.
  Without sw106a002_9999 it was −.001624. Even in that influential
  excerpt, B lines 3157 and 3163 both continued. The pace rule helped
  on 3157 (.3614 to .4591) and hurt on 3163 (.1799 to .1276).
  Lines include the header.

These are overlapping sensitivity checks. They supply no independent
replication. The original forecast stays retired. To separate excerpt
effects from date effects, collect multiple independently delimited
excerpts on each new date with verified attachment and localized
sources. Two implementations using Newton and BFGS matched all 51
sets of counts and all 204 losses within 0.000000001.
