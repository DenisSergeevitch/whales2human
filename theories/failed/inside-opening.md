# W03 · Could the second voice still change its next click?

**Moving halfway toward the other voice's opening failed.** On seven
dates it missed by 20.31 ms on average, against 16.37 ms for repeating
the recipient's previous gap. On three later dates it saved 1.78 ms.
Removing one pair reversed that gain. And in one striking example the
proposed cue came **20.24 ms too late** to interrupt the previous beat.

[Plan](../../experiments/inside-opening-plan.md) · [Further tests](../../experiments/inside-opening-checks.md) · [Replay and exclusions](../../experiments/README.md#inside-the-opening) · @Waland2 with OpenAI Codex · [#233](https://github.com/DenisSergeevitch/whales2human/pull/233)

This exploratory analysis reuses recordings. A and B are local voice
labels, one assigned to the wearer of a recording tag. The other label
may pool several whales. We compare arrival times on one recorder.

## A clock that had already run out

[W03](../../discoveries/paired-starts.md) asks if B could wait for A's
second click **to start**. Suppose B starts independently. Could A's
second click still arrive in time to make B delay its own second click?

On 26 March 2015, [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
rows 1916–18 give this timeline, in milliseconds from B's start.

| A starts | B starts | B due if repeating | A clicks again | B actually clicks again |
| ---: | ---: | ---: | ---: | ---: |
| −139.0000 | 0 | 95.2547 | 115.4916 | 262.8359 |

A's opening took 254.4916 ms. Subtract the 139 ms head start to get
115.4916. By then B had already gone 20.2369 ms past its preceding
first gap. A direct sound travelling via B to the recorder cannot beat
the direct route from A. With stable paths, even an instantaneous
reaction to A2 could not explain **missing that particular beat**.
The cue could still influence the rest of the wait.

| Known change | Time left to previous first gap at A2 | To longest of four prior gaps | To actual B2 |
| --- | ---: | ---: | ---: |
| S01 1784/1785 | +72.25 | +83.28 | +205.72 |
| S01 1917/1918 | **−20.24** | +6.39 | +147.34 |
| [May audio](#reconstructing-may), difference peaks | +61.25 | +61.25 | +201.33 |

Positive numbers allow time for extra travel and reaction. They do not
show either occurred. An assumed ±2 ms per mark permits ±8 ms on the
old-beat comparison. Swapping the two preceding role histories leaves
−14.08 ms at 1917/1918. But a different grouping matters.
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) puts
row 1916 at click six of row 1883, matching within 0.005 ms. Using
that entire row's opening of 108.5397 ms leaves −6.95 ms, inside the
error allowance. Using the longest of four prior gaps also removes the
clear contradiction. The whale need not have been on either schedule.

## The forecast beyond these examples

A1 and A2 are the first and second clicks of the earlier call.
Require **A1, B1, A2** in that order, with B2 still pending.
Predict B's first gap, conditional on a marked second click within one
second. Repeat B's previous opening, average both previous openings
(shared), or replace A's old opening in that average with the new one
(update). Floor all three at the time already elapsed since B1.
The recorded start is given. No prediction of entry, silence or identity.

| Date and view | Pairs | Repeat, ms | Shared, ms | Update, ms |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 3 | 6.14 | 60.54 | 15.43 |
| 2014-04-24 · 114b | 2 | 7.65 | 16.96 | 19.96 |
| 2014-04-29 · 119b | 1 | 1.21 | 13.17 | 14.32 |
| 2015-03-02 · 061b | 79 | 21.08 | 27.59 | 22.62 |
| 2015-03-19 · 078a | 8 | 23.59 | 24.66 | 18.10 |
| 2015-03-26 · 085a | 33 | 36.38 | 37.44 | 32.23 |
| 2015-03-31 · 090a | 15 | 18.52 | 19.64 | 19.53 |
| **Development, equal dates** | **141** | **16.37** | **28.57** | **20.31** |
| 2016-04-12 · 103a | 9 | 12.33 | 15.93 | 14.10 |
| 2018-05-20 · 140b | 14 | 22.04 | 22.75 | 16.06 |
| 2018-05-23 · 143a | 2 | 26.79 | 18.99 | 25.68 |
| **Transfer, equal dates** | **25** | **20.39** | **19.22** | **18.61** |

The [frozen rule](https://github.com/Waland2/whales2human/commit/6c746dfaf4513b60a013aa0d698a9565f051a567)
needed to save 5 ms against both alternatives on each sample. Both
cleared the count floors. Against repeat it improved 64, tied one and
worsened 76 in development, then improved 13 and worsened 12.
Omitting one date gave savings of −5.52 to −2.42 ms and −0.33 to
+3.55 ms. Pooling pairs gives −0.15 and +2.80 ms. Giving each date
equal weight makes the two May 23 pairs particularly influential.
Removing one transfer case at a time gives −4.48 to +8.03 ms saved.
Both extremes come from that date.

**A large miss.** At rows 1681/1682, A's 348.55 ms pulled B's forecast
from 240.81 to 294.68 ms. B took 239.71 ms. In contrast the update
helped both March joint switches. Removing just those two leaves
19.97 vs 15.41 ms.

**A large win.** In [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
`sw140b_Coda_25` rows 16/17, B's previous 60.44 ms became 246.87 ms.
A's 248.37 ms cut error by 93.96 ms. Removing only that pair leaves
16.65 vs 16.17 ms on transfer. Just 26.49 ms remained until B's old
beat. Three of eight opening marks including history hit a digital
limit. Three of 80 displaced windows equalled or beat their marked
peak. B's within-click pulse spacing changed from 3.18 to 3.45 ms,
close to A's 3.42 ms. We retained this uncertain case.

## Can ordinary timing explain the gain?

Within each recording and order of wearer vs other, rotate the delay
between starts, keeping the wait from B1 to A2 fixed. Only **2/360**
transfer rotations did as well as the real pairing. But adding a
different start delay to that wait can manufacture unusual opening
gaps. Rotate A's **whole gap** instead, requiring every implied A1 to
precede B1 by more than 2 ms. Now **276/360** did as well. Both move
17 of 25 cases. The sampled counts were 64 and 7,648 per 10,000.
In development 119 of 141 could move, with tails of 1 and 46 per
10,000 respectively. These controls test specificity within recordings.
They cannot preserve every aspect of shared activity.

| Challenge | Development N, saving vs repeat | Transfer N, saving vs repeat |
| --- | ---: | ---: |
| No call reused, earliest eligible first | 99, −3.10 ms | 16, +2.07 ms |
| B assigned to tag wearer | 63, +2.20 ms | 16, −8.22 ms |
| Drop the two W03 joint-change dates | 108, −5.29 ms | 11, −0.33 ms |
| ≥50 ms to both old beat and actual B2 | 120, −4.00 ms | 22, −0.66 ms |
| Both histories consistent and pulse spacings distinct | 27, −1.20 ms | 3, −3.05 ms |

Even choosing a single blend **in hindsight** saved at most 0.397 ms
in development and 2.299 ms on transfer. We separately minimized
date-weighted absolute error over all weights from zero to one.
Between crossings of the target or elapsed floor the error is linear.
Checking all crossings and endpoints gives these upper bounds for this
family only. The two best weights on A were 0.148 and 0.992.

## Reconstructing May

This disputed file is outside the forecast. No triplet among the 464
worksheet marks in `sw140b_Coda_27` recovers both published differences
within 2 ms. The closest misses by 7.38 ms on its worse difference.
After inspecting the audio, we separated ten peaks at 24–26 s into
two groups by level alone. In the released mono FLAC at 60 kHz
the first three peaks in absolute change between samples occur at
1472850, 1484660 and 1489096, counting from zero.
The second voice starts **73.93 ms before A2**, or 78.68 ms using
pressure peaks, beside the published 77.02 ms. These are different
picks on one recording.

Across 1,830 detected peaks, 16 triplets fit the three timing differences
within 4 ms, against 13 with the intervals reversed. Only the one at
24.5475 s, and no reversed example, also gave two split fives among
ten consecutive peaks. This retrospective locator uses the outcome.
Among 126 five-against-five partitions the level split ranked first for
similarity of normalized waveforms under both peak rules. Yet comparing
to the preceding 19–22 s groups assigned **all ten** to the louder
earlier group. Two sound patterns here do not establish continuity of
two individuals. The previous May beat in the table is provisional.

### Could a different assignment reverse the order?

Hold exactly ten arrivals fixed. Assign the earliest to A and choose
four of the remaining nine for A. Keep the [split-five definition](../../discoveries/paired-starts.md#how-often-did-both-change)
for both. The same counts survive relaxing each gap and two-gap span
by 4 ms for ±2 ms per mark.

| Pair | Both split / 126 | Of those, B starts after A2 | Minimum spread of five putative echo delays |
| --- | ---: | ---: | ---: |
| 1784/1785 | 4 | **2** | 43.29 ms |
| 1917/1918 | 4 | 0 | 8.34 ms |
| May difference peaks | 2 | 0 | 62.25 ms |

For example, assigning the ten arrivals in time order as `AABBAABABB`
fits 1784/1785 and reverses the order. This does not overturn the
original labels. The two calls' median pulse spacings differ by
0.350 ms here and 0.092 ms at 1917/1918, as in
[#77](https://github.com/DenisSergeevitch/whales2human/pull/77).
Neither pair passes the full four-call check. S19A combines calls
in both histories, including row 1783 inside row 1753.
A fixed-delay echo with ±2 ms per mark allows at most 8 ms of spread
between the largest and smallest paired delays. The narrowest rejection
clears that by only 0.34 ms. Varying paths, missing or extra marks and
multiple speakers remain possible.

**Next test.** On new synchronized tags, localize both sources
independently, mark clicks blind to the other track and measure the
cue's arrival at B. Check departures from B's pre-call pace before
and after that arrival. The present result retires the halfway rule.
It cannot tell us whether either whale heard or intended a signal.
