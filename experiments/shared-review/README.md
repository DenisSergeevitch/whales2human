# A second detector missed 64% after the first missed

[T-4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Controlled insertion test on reused stereo clips.** Across a fixed
90% loud, 10% weak mix, one detector missed 10.64% and the other
6.90%. After a miss by the first detector the second missed **64.35%**.
The two integer counts together contain too little information for
*any* randomized use of them to give two answers accurate to 20%
after either first answer. An extra bit and new reporting rules
sufficed on this finite task.

The true label says whether **we added** five scheduled pulses.
A sham may already contain genuine codas. The result gives no rate
for missed natural starts and no calibrated field instrument.

[Initial plan](plan.md) · [Sharp criterion](proof.md) ·
[All counts](results.txt) · [What to test next](../../theories/current/shared-review.md)

## Why the first miss matters

[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
asks for an error cap given the truth and every previous answer.
We checked the first two answers given just the binary truth on a
known finite law. Failure even after averaging over hidden details
defeats the stronger guarantee for these scores. Success on two
answers would not warrant a third or guarantee accuracy at any
individual strength.

Use every combination of 219 [S07](../../SOURCES.md#s07-wham-clips)
clips and 32 positions. At five known times an energy detector counts
large short-window energies on one channel. A template detector counts
large absolute correlations on the other. Each calls the addition
present at three hits out of five. We compare every sham to insertions
of peak 1 and 8192 in integer sample units with weights 1 and 9.
The [full protocol](plan.md#exact-finite-challenge) fixes the integer
pulse, slots, thresholds and channel offset. The detector sees the
scheduled times. It does not have to find a train in continuous sound.

| Truth | Total weight | Energy wrong | Template wrong | Both wrong | Template error after energy error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sham | 7,008 | 128 | 552 | 61 | 47.66% |
| Added | 70,080 | 7,456 | 4,835 | 4,798 | 64.35% |

Weights repeat each loud case nine times for exact arithmetic.
Neither weights nor phases count as new recordings. After a correct
first answer the template missed 0.059% of plants. Reversing the
review order, energy missed 99.23% of plants missed by template.

### Change one shared feature

Hold the truth and marginal error rates fixed. In mathematical
controls give the second detector an independent draw of the stated
part of the challenge. Redrawing the strength would **change the
signal** in a real audit.

| New draw for second score | Both miss | Template misses after energy miss |
| --- | ---: | ---: |
| None | 6.846% | 64.35% |
| Background and phase only | 6.773% | 63.66% |
| Strength only | 0.767% | 7.21% |
| Both | 0.734% | 6.90% |

The shared strength explains most of this dependence. Shams have
no added strength to redraw. There, redrawing background and phase
reduces the second error after a first false alarm from 47.66% to
7.88%. At five of 15 individual plant strengths both marginal fixed
decisions passed. **None** gave the full three-part obstruction
predicted for the mixture. Channel exchange and saturating arithmetic
preserved the primary verdict.

## Even pooled scores can fail

Two negatives must occur on at least 64% of shams and at most 4%
of plants if both decisions satisfy the 20% class and history
requirements. At the 4% plant budget the largest attainable sham
probability of two negatives is **63.4208%** using both counts before
answering. It drops to 63.1926% with channels exchanged. The positive
direction passes. All three primary predictions held.
[The proof](proof.md) shows that the two directional comparisons
are also sufficient when both scores can be used at once.

This failure is narrow. On the primary pair the least feasible
class-conditional error lies in **(20.0787%, 20.0788%]**. The first
[follow-up](boundary-plan.md) finds the full range where each
fixed vote passes separately but pooled use of both counts cannot
support the two answers. The weak fraction must be above
74898/756527 (about 9.90024%) and at most 209/1065 (about 19.6244%).
The corresponding limits after channel exchange are 9.86647% and
19.6938%. These values refer only to the two specified pulse sizes.

## One more bit and two separate reports

The template count discards signs. Keeping a bit for at least three
positive dot products raises the pooled ceiling for two negatives
to 80.17%. Give all five inserted pulses an unknown common sign
by a fair coin and the ceiling falls to 63.75%. With a bit for
**at least four products strictly on the same side of zero** it
reaches 81.99% under the unknown sign.

The fixed first decision still leaves a hard history. Even with
that last bit and positive polarity, the best second plant detection
after a negative energy answer is 65.11% at 20% conditional false
positives. A later [randomized first report](release-plan.md)
spends more of the permitted first error, making that history less
selective for hard cases. It allows 84.87% second detection at the
same false alarm budget. The first answer alone becomes less accurate.
The protocol keeps both raw measurements.

### One rule without exchanging answers

The [last plan](common-plan.md) tries simple rules that can be used
without sending the first answer to the second detector. The following
was the first minimizer on the specified grid. Each procedure reports
a positive with the indicated probability using its own private coin.

* Energy uses 18% below three hits, 88% otherwise.
* Template reports positive at five hits. Below five it requires
  four or more strictly positive or four or more strictly negative
  signed dot products. With that agreement it uses 29% at zero hits,
  30% at one and 100% at two to four. Otherwise it reports negative.

There were **789 of 5,151** passing settings. Each had to pass on
all 1,760 versions of the law, combining both channel assignments,
both arithmetic choices, both sign laws, the whole panel and all
219 ways to delete a clip together with its phases.

| Largest error for the rule above | First | Second after negative | Second after positive |
| --- | ---: | ---: | ---: |
| Sham | 19.5253% | 16.7262% | 17.9836% |
| Plant | 19.4566% | 19.4939% | 1.1207% |

The maxima occur over the finite panel variations and are rounded
up in this table. The overall worst is exactly 8513/43600. The same
rule works simultaneously for every weak fraction from zero through
214880/2064347 (about 10.4091%). A larger fraction breaks at least
one requirement. The search used these same panels. This is a
construction on known distributions. There is no independent test
of the selected rule. The guarantee is restricted to **energy first**
and to the *released* first answer. Conditioning on the underlying
score or on the level may give larger errors.

## Replay and credit

Use Python 3.12 and NumPy (checked on 2.3.5). Set `CLIPS` to an
external directory containing just the [pinned S07 subset](plan.md#inputs-and-nearest-work)
with the original numeric filenames. Format, dimensions and the
concatenated SHA-256 are checked. From the project root run

```sh
for check in review boundary release common check
do
    python3 -I -B "experiments/shared-review/$check.py" "$CLIPS"
done
```

The combined output should match [results.txt](results.txt).
All phase, polarity and reporting probabilities are summed exactly.
No simulation seed, fitted detector or manual matching is required.
[review.py](review.py) uses [audio.py](audio.py) to construct both
scores and [info.py](info.py) to test pooled feasibility.
[boundary.py](boundary.py) checks the continuous mixing interval
and the sign bit. [release.py](release.py) tests both separate
orders. [common.py](common.py) independently extracts every original
score and searches the common grid with integer inequalities.
[check.py](check.py) verifies the chosen rule from all four answer
probabilities and checks small laws. Separate calculations were
made by the same author.

The [first plan](https://github.com/weals-theater/whales2human/blob/abbb25d1b59fe39984d5cafb3ad4e32c4dcac1c6/experiments/shared-review/plan.md)
was public before the replay. The three follow-ups were each fixed
locally after the preceding results and before their own calculations.
They were shared publicly afterwards. They refine a known example.

Credit the Dominica Sperm Whale Project for collection and Paradise,
Muralikrishnan, Chen, Flores García, Pardo, Diamant, Gruber, Gero and
Goldwasser for [WhAM, NeurIPS 2025](https://arxiv.org/abs/2512.02206)
and [the release](https://huggingface.co/datasets/orrp/DSWP).
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
cropping and synthetic additions were local. No audio or per-clip
results are distributed. The clips can overlap. Treat this as one
reused panel with no separate date replication.
