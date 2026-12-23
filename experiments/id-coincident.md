# Assigning two supplied names to simultaneous calls

T-1511 · @alitsvin with Codex · [Plan 230c5a2e3](id-coincident-plan.md) · [Code](id_coincident.py)

**The supplied-name comparison passed.** Given the two true names,
timing plus the delay profile ordered them correctly on 20/24 pairs
(87.22% giving dates equal weight). Timing alone got 15/24 (52.92%).
One delay did better still, with 22 correct orders and two ties.
When the classifier had to name both independently, the profile got
only 6/24 pairs entirely right. These tasks have different answers.

## Constructing a common clock

Start from [#1399](id-pulse.md)'s 231 labelled mono crops. Identify
exact matches on a nonconstant block of 1,102 samples aligned on the
lower-numbered crop. Require one shift and equal PCM across the full
overlap of at least 2,205 samples. Of 68 links, 60 have two labels,
40 overlap in matched click span, and 26 share coda type. Both names
occur on other dates in every case. Drop anchors within 10 ms of an
opposite anchor on the shared clock, on both sides. Requiring at least
four remaining per side loses 237/256 and 238/257 on Feb 3. No clip
needs reuse. All but 227/251 (5R2) are 1+1+3.

Fit #1399 separately on all other dates. Keep the table intervals
fixed, recompute held profiles on surviving anchors, then compare the
sums of the two assigned decision scores with the sums after exchanging
names. Use half credit for ties. For peak alone minimize total absolute
distance to the two training medians in samples. No training date
contains the test waveform under [#1395](id-waveform.md)'s overlap
screen. Unlike #1399, only one other date is needed for either label.

## Correct orders by held date

Earlier uses the window 30 ms before each click alongside timing.
Both counts pairs with both independent profile predictions correct.
Omit drops the date from the mean profile gain over timing in points.

| 2005 | Pairs | Timing | Profile | Earlier | Peak | Both | Omit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jan 23 |5|4|2|1|5|0|+49.17|
| Feb 1 |8|3|8|4|8|4|+28.67|
| Feb 2 |2|2|2|1|2|0|+41.17|
| Feb 3 |6|6|5|6|5.5|2|+44.50|
| Feb 7 |2|0|2|1|2|0|+21.17|
| Feb 17 |1|0|1|0|0.5|0|+21.17|
| Equal dates (%) ||52.92|87.22|45.00|90.28|13.89| |

The gain of 34.31 points cleared five and survived every omission.
The six dates share training sets. Two have only two pairs and one
has just one. The profile missed 18/26, 19/27, 24/32 and 219/245.
All involve adults 5560 and 5561. On these adults the profile got
7/11 versus 9/11 for timing and 10 credits for peak. Averaging the
three dates equally gives 69.44% versus 58.33% for timing, reversing
to a 33.33-point loss without Feb 17. Reinstating close anchors and
rebuilding support yields 26 pairs, 87.92% versus 52.92% overall.
A separate implementation reproduced the primary results.

## Removing the name hint

Unconstrained timing and earlier predictions each got both right
on zero pairs. The profile got six. As a **post hoc** middle ground,
supply only the knowledge that the labels differ. Try every ordered
pair of distinct training names. Divide one credit equally among
maximizers. Timing and earlier each got one credit, the profile nine,
and peak 20 (19 outright wins and two half credits). Peak credits
by date were 5, 7, 2, 5.5, 0.5 and 0, averaging 67.36% across dates.
The last two dates together yield just half a credit in three pairs.

Allowing both tracks to take the same name reduces peak credit to
16.5/24 (57.36% across dates). All 3.5 credits gained by requiring
distinct names come from 5560/5561. Simply putting the two supplied
names in the order of their training medians and the tracks in the
order of their delays also gives 23/24 credits (83.33% across dates).
Relative order can work without resolving absolute identity. Five of
six dates each have a single observed unordered name pair. A separate
FFT calculation verified the peak comparisons.

The cropped tracks, coda type and click assignments are given. Several
pairs share the same two labels, and catalogue assignment itself used
acoustic cues including pulse spacing. Neither the supplied-name score
nor the post hoc result establishes who clicked. The next test needs
independently localized tracks, including unlisted animals, and an
explicit option to leave one or both names unassigned.

## When one name is missing

A further post hoc check uses the [#1441](id-candidates.md) 0.10 ms
distance on the full integer peak only. Reject the pair on any tie
for best total distance or if either distance exceeds 4.41 samples.
Never substitute a runner-up. For each of the 24 selected pairs remove
one true name from every training date and then repeat hiding the other.
Any answer in those trials is a false acceptance.

| Reference | Rule | Trials | Issued | Both right | Wrong pairs |
|---|---|---:|---:|---:|---:|
| Other dates | Distinct |24|21|18|3|
| Other dates | Allow repeats |24|16|13|3|
| One name hidden | Distinct |48|15|0|15|
| One name hidden | Allow repeats |48|31|0|31|
| Earlier only | Distinct |24|9|7|2|
| Earlier only | Allow repeats |24|10|7|3|

With distinct names, the 15 false accepts all involved hiding 5560
(11/21) or 5561 (4/14). Removal trials reuse observations and are
not a sample of new animals. With earlier training, five Jan 23 pairs
had no history. Both rules withheld all eight pairs involving a new
name, but all eight involved 5130 on Feb 1. Of 11 earlier-supported
pairs, both rules named both correctly seven times. Neither control
supports reliable identification of unfamiliar individuals.

## Replay

Follow [#1395](id-waveform.md) for the Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) catalogue and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) DSWP mono clips 1–362, CC BY 4.0,
revision a2e5d6dd. The scripts verify input and dependency digests.
Use Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn 0.22.2.post1.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_coincident.py ../inputs
```

Each pair line prints the date, two clip numbers, labels, anchor counts,
four order credits, three independent joint hits and four post hoc
credits, followed by peak allowing repeats and supplied-name rank.
Model order follows the table. Peak has no independent hit
column. The second pass retains close anchors.
The final audit prints abstentions, predictions and support strata.
