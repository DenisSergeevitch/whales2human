# Replaying the opening after a pause raised timing error by 54.5% and 54.8%

T-671 · [#671](https://github.com/DenisSergeevitch/whales2human/pull/671) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 91577cc](https://github.com/weals-theater/whales2human/commit/91577cca3e48227c4a3c42b5a37e22d87b1817c5) · [Replay](../../experiments/README.md#opening-ratio-after-a-pause) · [Independent code](../../experiments/restart_check.py)

**Retire exact replay.** In both Pacific archives the two gaps after
a long pause were better predicted as equal than as repeats of the
opening ratio. This compares timing in marked sequences. It says
nothing about hearing, intent or the behavior of another animal.

At click five let g1 through g4 be the four observed gaps in order.
Issue only if g4 exceeds 1.5 times the median of the first three.
If two further gaps are marked, score absolute error on ln(g6/g5).
Steady predicts zero, latest predicts ln(g3/g2) and replay predicts
ln(g2/g1). No fitting. Average within date, then equally over dates.

| Archive | Scored / issued | Dates | Steady | Latest | Replay | Dates replay beats / ties / loses to steady |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas) | 815 / 3,615 | 101 | .307233 | .396741 | .474674 | 27 / 1 / 73 |
| [Beguš S03](../../SOURCES.md#s03-galapagos-codas) | 60 / 198 | 15 | .255130 | .501208 | .394944 | 7 / 0 / 8 |

We excluded 36 invalid dates among 24,237 S02 rows. Another 7,546
lacked a full positive prefix, and 13,040 missed the pause criterion.
Among 687 S03 rows, 302 lacked a prefix and 187 missed the pause.
Date and coda keys were unique. The 2,800 and 138 missing targets
are unscored. Selecting marked continuations can favor particular
rhythms. We cannot resolve overlap, echoes or how boundaries were set.

## Can a few examples explain it?

The plan required a 5% gain in each archive. Steady won both simple
comparisons. Its advantage over replay was .167441 and .139813.
For better simple rival minus replay, 95% limits from 10,000 paired
date resamples were [−.243711, −.104449] and [−.323244, +.024364].
Omitting any date gave gains of −.174135 to −.141551 and −.180575
to −.079463. The better simple rival was reselected on each draw.
The smaller archive admits an advantage under resampling despite
its observed loss. Reuse of animals can make date uncertainty too low.

On S02 CSV line 19306, replay forecast −3.754 against +.140 observed.
The latest change predicted +.137. On line 9162 replay correctly
predicted a large increase, +1.154 against +1.716. On S03 line 577
replay predicted −3.171 against +.017. Extreme ratios can reflect
very short gaps. Line numbering counts the header as one.

Rounding gaps to milliseconds and reselecting calls left 809 and
60 targets. Steady still beat replay .299048 to .468538 and .255156
to .395489. Within each date, pair neighboring pre-pause medians,
discard pairs differing by more than 20% of the smaller median and
swap their predictions. On 656 calls over 68 S02 dates the actual
opening gave .470453 vs .469674 swapped. On 50 calls over eight S03
dates it gave .332634 vs .283863. This is a retrospective comparison
on matched continuations. It cannot assign the caller.

[Earlier work](syntax.md) adjusted the next gap and
[#654](https://github.com/DenisSergeevitch/whales2human/pull/654)
recovered a hidden fourth click. This test uses a known fourth gap
and two later marks. These dates had already been examined.
The independent calculation rebuilt every prediction and matched
partner from the original tables using integer units. No rule was
revised. A further test needs new recordings with short gaps, echoes
and the post-pause continuation marked independently.
