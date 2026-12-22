# What happened to the 0.05 ms rule on a different date?

[T-534](https://github.com/DenisSergeevitch/whales2human/pull/534) ·
@weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/switch-transfer-plan.md)
· [Replay](../../experiments/README.md#switch-transfer)

**No switches survived the full timing check.** Two tags together
flagged none of six annotated repeats. Always predicting a repeat
does just as well. Neither sensitivity nor the advantage over one
tag can be estimated from those cases. The two apparent successes
in a smaller search depend on which recordings we check for matches.

## What transferred?

In [#497](https://github.com/DenisSergeevitch/whales2human/pull/497),
after [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/497#pullrequestreview-6437218924),
a [threshold sweep](https://github.com/weals-theater/whales2human/blob/2c952ac4199fb21373bd65ec67a0afbce7a99161/experiments/switch-flag-grid.tsv)
found that 0.05 ms beat either tag on the only primary date containing
both outcomes. The rule flags two rises or two falls in the spacing
between pulses **inside clicks**. Each change must strictly exceed
0.05 ms in magnitude. A single tag tests magnitude alone. Compare
at the end of the second coda. We kept the original 0.10 ms comparison.

The three dates below were outside that sweep. Other studies used
these recordings. On May 20, 2018 two tags recorded the same codas.
The [S04](../../SOURCES.md#s04-may-recordings) sheets give one IPI per
coda, with no guarantee it equals the original median of click IPIs.
A switch (SS) means both tags changed their local Focal flag.
Neither changing gives RR. The tag wearers may both get credit, or
several whales may share a nonfocal code. The
[detector study](https://doi.org/10.1038/s41598-025-97009-z)
uses pulse similarity when grouping clicks. We do not know that
these assignments are independent of IPI. No positions validate
a speaker change, audibility to a listener or a behavioral response.

## Two tags on May 20

We searched all 21 sheets from that date before reading the credits
for scoring. They contain 675 views with 3,986 click marks. Missing
Focal on 243 rows did not remove potential timing competitors. Apply
the [#202 matcher](../failed/sensor-shape.md) to equal lengths of at
least four clicks. Twenty-five candidates agree within 2 ms on every
inter-click gap. Remove the six candidates sharing a row. All 19
unique matches (98 click positions) pass the other-links clock check.
Shifting by a second either way leaves none.

Of 13 transitions consecutive on both complete sheets, six exceed
eight seconds between starts. None of the other seven overlaps.
One has conflicting labels (a16/b21 rows 18/14 → 19/15). The six
remaining transitions use nine matched codas with 40 clicks. **Both
wearers get credit on every one.** Requiring one credit per coda
leaves nothing. Here and below a16 means sw140a_Coda_16, and header
rows count as line 1.

| Files | RR | Joint 0.05 | A 0.05 | B 0.05 | Joint 0.10 | Count change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a15/b19 | 2 | 0 | 2 | 0 | 0 | 0 |
| a16/b21 | 4 | 0 | 4 | 1 | 0 | 1 |

Excluding competing marks within 2 ms or IPIs below 2 ms drops no
scored pairs. Omitting either file pair leaves zero joint flags. At 15/12 → 16/11 in
a16/b21, A changed by −0.07 ms and B by +0.06. Both crossed the
cutoff in opposite directions.

### Can the waveform resolve it?

On seven 60 kHz recordings, 835 of 987 marks passed a local peak
check. Two correlation maxima hit the search boundary and 145 more
fell below 0.15. The remaining 688 marks give at least three usable
lags in 127 of 177 views. This exploratory lag estimator can pick an
echo or a different pulse. Even though it gives zero joint flags on
the same six RR, **A alone falls from six sheet flags to zero**.
At a16/b21 rows 17/13 → 18/14, B changes by exactly −3 samples
(−0.05 ms), so there is no flag. Removing calls with clipped windows
leaves two RR, both unflagged. This agreement cannot calibrate IPI.

### Where the missing switches went

After seeing the empty class we [specified two coverage checks](../../experiments/switch-transfer-coverage.md).
Keep them separate. The extra waveform comparisons here are post hoc.

- **Search only the seven #202 sheets.** This restores 22 links,
  2 SS and 7 RR within eight seconds after one label disagreement.
  The joint rule flags **2/2 and 0/7** at 0.05 ms versus 1/2 and 0/7
  at 0.10. A gives 2/2 and 6/7, B 2/2 and 2/7, count 2/2 and 1/7.
  The switches in a16/b21 are 19/15 → 20/16 (+0.11, +0.08 ms) and
  22/18 → 21/17 (−0.12, −0.12). However a16 rows 20, 21 and 24
  also match b38 row 7, b27 row 58 and b7 row 21 by gaps. These
  other files each have only one candidate, insufficient for a
  clock check. Global uniqueness rejects the alternatives **and**
  the supported links before clock filtering. It does not tell us
  which was right. On audio the first SS gives opposite lag changes
  (+5, −1 samples), and the second lacks a median. Both involve clipping. [#389](https://github.com/DenisSergeevitch/whales2human/pull/389)
  considered level and arrival differences in these same examples.
- **Look only beyond eight seconds in the full search.** Two SS after
  32.26 and 40.84 s on A move between no credits and double credits.
  Neither triggers the sheet rule. Neither of two RR triggers it
  either. The other two disagree on the labels. Both SS trigger the
  waveform rule at 0.05 ms but involve clipping. These long pauses
  may span bouts.

## Two other dates with one available tag each

These test only the single-view component. Use the same timing limits,
change of binary Focal and absolute IPI change. Each cell gives flags
on changes, flags on repeats and J (hit rate minus false-positive rate).
Always repeat has J = 0.

| Recording | 0.05 ms | 0.10 ms | Click-count change |
| --- | --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a, 12 Apr 2016 | 9/17, 33/53, −.093 | 6/17, 26/53, −.138 | 12/17, 24/53, .253 |
| S04 sw143a, 23 May 2018 | 39/61, 23/60, .256 | 31/61, 14/60, .275 | 43/61, 18/60, .405 |

On sw103a take the median of at least three usable click IPIs.
Of 134 rows (659 clicks), 13 transitions cross recording boundaries,
15 exceed eight seconds, 28 overlap and seven lack medians. The 70
scored transitions share 106 codas. Adjacency depends on the table.
A later check against [S81A](../../SOURCES.md#s81a-april-annotations)
finds a one-click entry on AllCodas line 3116 between the starts on
S19A lines 3100 and 3101. Removing that transition without bridging
gives 8/16 and 33/53 at 0.05 ms.

On sw143a, nine sheets hold 172 codas (953 clicks). Of 163 within-file
neighbors, 17 exceed eight seconds and 25 overlap. The 121 scored
transitions share 163 codas. Leaving out each contributing recording
gives J at 0.05 ms from −.147 to .033 on sw103a and .224 to .297 on
sw143a. Shared codas preclude an independent-trial interpretation.

## Old dates for context only

Remove March 31, 2015 from **all** scored pairs in #497. These dates
already entered the sweep. Joint at 0.05 flags 11/21 changes and 3/71
repeats versus 7/21 and 0/71 at 0.10. On April 29, 2014 just one
switch contributes J .940 for joint at 0.05. On April 1, 2015 J is
.500. March 19 has two repeats only. Equal weight on the two mixed
dates gives .720 for joint versus .758 and .900 on single tags, .650
at joint 0.10 and .417 for count. The original ordering does not hold.

**Next test.** Get two new mixed dates with continuous, synchronized
recordings, per-click measurements and independent source tracks
blind to pulse spacing. Freeze how to resolve competing matches
before looking at credits. This sample cannot establish transfer.
