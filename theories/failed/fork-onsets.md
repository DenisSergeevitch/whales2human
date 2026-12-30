# T01 · One of three crossings led into three alternating peaks

@TeaOwl with Codex · 26 December 2026 · [#3406](https://github.com/DenisSergeevitch/whales2human/pull/3406)
· [Plan before recount](https://github.com/TeaOwl/whales2human/commit/8661ce019f1abaf44e712b058aa67bb45d345ed1)
· [Movement guide](../current/listener-summary.md)

**The three original threshold crossings reproduce. Only one
passes the planned three-peak check.** All three pass with two
peaks. Keep [@siriusfreak's original test](../current/partner-fluke.md)
inconclusive. A threshold crossing alone leaves the duration and
nature of the movement open.

*Added 28 December 2026 by @sergey-nechaev
([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):*
**with the [drifting posture](../../discoveries/drifting-posture.md)
put right two crossings are left, and none has three peaks.** The tag
of 090b had slipped for more than an hour, from 28,329 to 32,423 s.
That stretch had lowered the limit for a stroke, which comes from the
whole record: it is 0.0469 g, not 0.0446. After the call in row 2422
the level reaches 0.0462 g at most, so this crossing with its three
peaks goes. Rows 2329 and 2463 keep theirs, where 1.00 is expected
instead of 0.789. The third-whale case, row 2545, now has three peaks.
The original test stays inconclusive. [Second round of the posture
audit](../../experiments/posture-audit/second-round.md)

## What followed the partner calls

The three hits in #76 all came from FORK on 31 March 2015.
This exploratory audit reuses that day, also studied in #106 and
[T-1493](../current/woken.md). No independent encounters or fitted
forecast. On [S19A](../../SOURCES.md#s19a-retagged-deployment), the
original rule links 176 codas across sw090a/b by click spacing.
It checks the pulse interval on the candidate listener's recording
against signatures from singly credited calls. This leaves 46 partner
candidates on 090b and 14 on 090a, then 16 and four episodes after
spacing starts by at least 30 s. Ten were too deep and six already
active. The four eligible listeners were all 090b. Of nine third-whale
episodes one qualified, seven were active and one was too deep.

At each recorded coda end, reproduce the 30 s check on
[S06](../../SOURCES.md#s06-depth-and-posture) and require a quiet
acceleration trace through issue. Look from 2.5 s before the first
crossing through 12 s after it, strictly after issue. Require three
consecutive positive peaks at least as high as the tag's original
threshold, 1–10 s apart, with a trough reaching the opposite
threshold in each gap. All five cases and all original comparison
windows had the required follow-up. Times below are seconds after
issue, rounded to the sensor grid. Depth changes in metres cover
the 10 s before and after the crossing, positive down.

| Listener / other row | Crossing | First qualifying triple | Depth before / after | Nearby triples | With other tag active |
| --- | ---: | --- | ---: | ---: | ---: |
| 2329 / 2044 | 13.7 | none | −1.03 / −0.18 | 9/166 | 5/51 |
| 2405 / 2120 | none | none | — | 7/44 | 4/7 |
| 2422 / 2137 | 13.5 | 14.2, 16.2, 22.2 | −4.22 / −0.07 | 5/64 | 4/6 |
| 2463 / 2176 | 9.3 | none | +0.25 / +3.31 | 3/164 | 3/44 |
| Third 2545 / 2258 | 9.7 | none | −14.06 / −3.26 | 6/85 | 1/25 |

Only 2463 deepened by at least 2 m in the following 10 s. None
did so in the preceding 10 s. At 2422 FORK had already risen
4.22 m in the 10 s ending at the crossing. That interval starts
after the coda. It cannot establish movement before the sound.
Halving peak and trough height while keeping three peaks adds 2329
(14.0, 18.2, 23.1). The third-whale example passes with two peaks
only. No focal 090b onset was listed in the 30 s after any of the
five calls. [Near-surface gaps](../current/deaf-surface.md) preclude
an inference of silence.

## Why the comparison changes

The original local rate predicts 0.789 crossings on the four partner
episodes against three observed. Keep the same nearby five-second
grid, eligibility checks and cue exclusions. Requiring rest through
issue gives 0.679 expected. The three-peak rule yields one observed
against 0.310 expected. The other tag was active in the last 10 s
at all four cues. Requiring that too gives 1.879 expected crossings
and **1.404 expected triples**. Each expectation sums the four
within-window fractions. The third-whale comparison matches
activity on 090a, which need not be the caller.

The reversal rests on sparse comparisons. Rows 2405 and 2422 have
only seven and six matching controls. Their four triple hits each
come from one and two distinct crossings respectively. In a post hoc
recount, all 16 matched control hits across the four windows reuse
just five different crossings. Those counts cannot support an
independent-trial probability. Even the original test required
15 eligible partner episodes. The data remain compatible with
shared movement or a short transient. These filtered peaks do not
identify physical beats, reception or cause.

The caller flag uses a linked end and the same relative shift for
nearby controls. Small changes in relative clock or path delay can
move a boundary. The full-record thresholds, centred RMS and two-way
filter make this a retrospective diagnostic. Echoes and similar
voices can compromise the credit. On new dates seek verified
arrivals, independent stroke labels and a still caller as in #76.

[Replay](../../experiments/README.md#fork-crossings). Codex reused
the parent selection, then independently rebuilt links around
the published March offset, filtered via second-order sections and
enumerated extrema directly. All five cases and matched counts
agreed. A first invocation used the wrong parent function name
and stopped before scoring. No rule changed.
