# Three checks on the Fork examples

[T02 · #1312](https://github.com/DenisSergeevitch/whales2human/pull/1312)
· @dshvedov with OpenAI Codex · [Parent screen](../../theories/current/minimal-vowels.md)
· [Follow-up plan 027bb4577](plan.md)

These are exploratory checks of two selected pairs in one recording,
sw085a001_2121. The original cases, labels, overlap and some tolerance
counts were known. The [parent flow and dates](../../theories/current/minimal-vowels.md#audit-and-next-observation)
apply throughout. All 572 agreed calls come from seven previously used
Dominica dates. No new encounter, identity assignment or listening test.

## 1. Was the difference already present before another voice started?

**Yes, in the first marked click of 1683/1717.** The next nonwearer
series on the recorder began 364 ms after the first click of 1717 and
85.93 ms before its second. For 1683 the corresponding lead was
1,675.4 ms. Only position one precedes the competing series on both
sides. No earlier marked series was in progress there.

Use the same centered log power distance over 1 to below 10 kHz
as the [original check](../minimal_vowel_check.py), restricted to
positions passing the time guard. At a 20 ms margin the first-click
distance was **1.382**. Of five possible same-label controls in that
recording, three passed the same first-click guard.

| S19A rows | Labels | Distance |
| --- | --- | ---: |
| 1683 / 1701 | a/a | .948 |
| 1689 / 1701 | a/a | .355 |
| 1689 / 1712 | a/a | .571 |

The same cases and values survived 5, 50 and 100 ms margins. Removing
each control call in turn left maxima of .571 to .948, with fewer than
the planned three controls in each deletion. One control shares row
1683. These are dependent examples with no i/i control. A single
position cannot establish a recurring pattern.

This rules out a difference confined to clicks **after** the later
marked onset on this recorder. It cannot rule out an earlier missed
source, echo, channel distortion, processing windows or changes in beam
direction. A tag recording cannot establish sound arrival at a listener.
The labels already use the spectrum, so the distance comparison is
descriptive.

## 2. Does 1691/1721 resemble independently selected a and i references?

**The within-recording comparison ran out of i calls.** Removing the
four selected rows left 14 other agreed 1+1+3 series by Fork in this
recording. All were a, six without marked overlap. Neither probe had
a single comparison between a and i at similar time separations. The
same-side test, removal of overlapping references, omissions and all
14 rotations had zero support. For 1691 the closest spectral neighbor
was 1701 (a, .457). For 1721 it was 1733 (a, 1.044). This cannot
distinguish a local change in recording conditions from label structure.

### A different test after the local failure

[Plan d22a2c7a0](transfer-plan.md) froze a cross-date check before computing
these distances. Hold out each whole date and exclude the probe whale by
name. For each of the other dates containing both labels, average the first
three centered log spectra separately by label and position. Average these
templates across dates equally. Choose the closer template by RMS distance.
Only use agreed 1+1+3 calls. Require two training dates.

For Fork on March 26 the reference dates supplied 9 a and 2 i (119b),
111 and 91 (061b), and 37 and 41 (090a). **Both labels were recovered**
after omitting any one training date and when training only on calls
without marked overlap.

| Probe | Distance to a | Distance to i | Assigned |
| --- | ---: | ---: | --- |
| 1691 | 1.111 | 1.421 | a |
| 1721 | 1.565 | 1.104 | i |

The following check excludes all four selected calls from scoring.
Each cell counts calls. Balanced accuracy averages the two within-label
hit rates and needs examples from both classes.

| Held tag | a → a | a → i | i → a | i → i | Balanced accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 0 | 0 | 0 | 0 | No eligible calls |
| 114b | 16 | 2 | 0 | 0 | No i |
| 119b | 9 | 0 | 1 | 1 | 75.0% |
| 061b | 98 | 13 | 0 | 91 | 94.1% |
| 078a | 13 | 5 | 0 | 9 | 86.1% |
| 085a | 47 | 18 | 0 | 17 | 86.2% |
| 090a | 36 | 1 | 12 | 29 | 84.0% |

On 085a that is 64/82 correct. Always choosing a would get 65/82
correct but only 50% balanced accuracy. With isolated-only training,
balanced accuracy on 085a rose to 86.9% but fell on 090a to 74.3%.
The rule transfers an acoustic classification built from the same
spectra used for labeling. This check neither resolves local drift nor
shows a response to the call. Row 1691 still has marked overlap.

## 3. What changes when the limits change?

For every combination in the [grid](plan.md#3-where-does-widening-a-limit-add-informative-pairs)
recompute maximum matching separately at each step. No reuse within a
matching. Each cell below is an attainable maximum, possibly with
different members. “Follow” requires no marked overlap, valid follow-up
on both sides and matching history under the original next-role rule.
“Different” further requires different next roles.

| Change from 10 ms gap, 20 ms duration, 5 m, 15°, ≥10 s apart | All | No marked overlap | Follow | Different |
| --- | ---: | ---: | ---: | ---: |
| Original | 2 | 0 | 0 | 0 |
| Gap 0 or 5 ms | 0 | 0 | 0 | 0 |
| Gap 15 or 20 ms | 3 | 1 | 0 | 0 |
| Gap 30 ms | 6 | 3 | 0 | 0 |
| Duration 5 ms | 1 | 0 | 0 | 0 |
| Duration 10, 40 or 60 ms | 2 | 0 | 0 | 0 |
| Depth 1, 2 or 10 m | 2 | 0 | 0 | 0 |
| Pitch 5° or 10° | 2 | 0 | 0 | 0 |
| Pitch 30° | 4 | 1 | 0 | 0 |
| Minimum separation 30 or 60 s | 2 | 0 | 0 | 0 |
| Gap/duration 5/10 ms | 0 | 0 | 0 | 0 |
| Gap/duration 20/40 ms | 5 | 3 | 0 | 0 |
| Gap/duration 30/60 ms | 16 | 9 | 3 | 1 |
| Widest joint limits, 30/60 ms, 10 m, 30°, ≥10 s | 20 | 10 | 3 | 1 |

A 1 m depth limit leaves two pairs but excludes the original 1691/1721.
At 15 ms gap alone both original pairs remain eligible yet neither is
in the deterministic maximum matching. Matching order can change which
examples appear. The interpretation relies on maximum counts.

Of 1,440 settings, 992 allow a pair, 784 allow one without marked
overlap, 119 allow a follow-up and 72 allow a difference. All 72 use
**the same discordant comparison**, rows 1685/1721. Their largest gap
difference is 27.99 ms and duration difference 38.27 ms. Another role
comes next after a and the wearer after i, opposite the original
prediction. Recounting this comparison under many settings gives no
independent support. No setting permits the planned 23 discordances.

Only eight settings reach two disjoint pairs on each of at least three
dates. All require 30/60 ms timing, ≥10 s separation as the minimum and
5 or 10 m depth tolerance. None reaches that coverage after removing
marked overlap. At the widest limits, 12/20 pairs and 8/10 without
marked overlap come from March 31. Removing that day leaves eight and
two respectively. The three follow-up pairs span March 26 and 31.
All seven eligible follow-up edges touch at least one of rows 1721,
2022 and 2023, proving a maximum of three with three disjoint witnesses.
The grid describes these records. It supplies no reason to relax the
original rule.

## Replay

Follow the [parent setup](../minimal-vowel-replay.md). From the root run

```sh
python3 -I experiments/vowel-pairs/run.py "$D" "$D/grid.csv"
python3 -I experiments/vowel-pairs/check.py "$D"
```

Expect 1,440 data rows with counts by tag and maxima 20, 10, 3 and 1.
The original augmenting-path matcher checks each nonempty result against
linear assignment. The sweep checks monotonicity of counts. The second
script shares eligibility but rereads spectral bins, recomputes distances
and the 085a confusion counts using scalar arithmetic, and enumerates
the widest follow-up directly. No manual annotation.

Credit the Dominica Sperm Whale Project for collection, Assayag et al.
for [S19A](../../SOURCES.md#s19a-retagged-deployment), Beguš et al. for
[S58B](../../SOURCES.md#s58b-spectral-labels) and
[S182C](../../SOURCES.md#s182c-click-spectra), and Jacobs et al. for
[S06](../../SOURCES.md#s06-depth-and-posture). The next test needs both
labels from the same caller in the same context on multiple new dates,
separately measured arrivals and continuous recipient histories.
