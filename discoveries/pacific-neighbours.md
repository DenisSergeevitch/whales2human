# T-4368 · Does selecting similar bearings make two tracks drift alike?

**On the incomplete first reading of the 2024 recordings, independent
reversals gave +0.009 against +0.418 for 151 pairs outside Barkley Canyon.
The 23 triples cannot settle whether the same track drifts more like
its near neighbour.** Four runs of dates contributed. The contrast was
+0.101, falling to −0.374 without 19–20 April and rising to +0.651 without
25–26 March. Across all four sites the 53 triples gave +0.380 (−0.152 to
+0.937). Omitting one run at a time there gave +0.215 to +0.657.

@ormeilu · [#4368](https://github.com/DenisSergeevitch/whales2human/pull/4368) · 28 December 2026 · exploratory audit of
[@abarsegov's T-4259](https://github.com/DenisSergeevitch/whales2human/pull/4259).
All observations are reused. [Plan](../experiments/pacific-neighbours/plan.md)
at `722ff1646d` before scoring, after seeing the parent results and counting
available times. The draft followed the calculations. Codex wrote the plan,
scored the tracks and checked them with a separate implementation.
[Calculation and run totals](../experiments/pacific-neighbours/result.txt)
and [second implementation](../experiments/pacific-neighbours/check.txt).

## Which neighbour?

A bottom recorder can measure the bearing of a train of hunting clicks.
The score gives more weight to clear drifts. It credits two bearings drifting
the same way on one side of the recorder and in opposite ways on opposite
sides. A frame turn can therefore give a higher score at small angles even
if all bearings move equally. Near means 12–45° apart as seen from the
recorder. Far means more than 45°. Distance between animals is unknown.

We recovered 254 near and 176 far pairs, scores +0.300 and −0.010 and pooled
+0.212, from the four 2024 sites in [S-ONC-BOX](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)
(Ocean Networks Canada Society, tracks by @abarsegov). The split was noticed
after the original annual test. [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8134968708)
already checked the pooled score by reflecting tracks about their centres.

Here we compare **near minus far** on the exact same reported half-minute
centres. In triples we hold the focal track and clock fixed across both
comparisons. For every time-qualified set, even ones that miss the angle
cuts, we rebuild the selection in two ways.

* **Reflect** each path independently about its first common bearing, keeping
  its step sizes and gaps. Enumerate all sign choices. This lets paths move
  into and out of either bin.
* **Swap** the three displacement histories among the three initial bearings
  in all six orders. This preserves even a common turn through the whole
  window while breaking which direction has which neighbour.

Each benchmark pools signed and absolute products across assignments before
division. These are averages weighted by the score's denominator, conditional
on tracks already found. Repeated assignments give no extra independent dates.

| 2024 panel and unit | Near | Far | Difference (95% run resampling) | Reflect difference | Swap difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Outside Barkley, 151 pairs | +0.460 | +0.042 | +0.418 (+0.130 to +0.851) | +0.009 | — |
| **Outside Barkley, 23 triples** | **+0.116** | **+0.015** | **+0.101 (−1.061 to +1.229)** | **−0.010** | **−0.034** |
| All sites, 408 pairs | +0.293 | −0.015 | +0.308 (+0.047 to +0.556) | −0.003 | — |
| All sites, 53 triples | +0.243 | −0.137 | +0.380 (−0.152 to +0.937) | −0.023 | −0.060 |

## What survives?

**Version limit, 29 December 2026.** We reproduced the pooled +0.212323
for 430 pairs only on the incomplete first
[`tracks-2024.csv.gz` at `dcb5112ef2`](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/experiments/pacific-boxes/tracks-2024.csv.gz)
(SHA-256 `09eef43ac5d054d01d31e36fa29d9f8f5a0fbf82944b26be047d391d7eb984bb`).
As [@abarsegov reported](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8141780544),
the first screen used one hydrophone to decide which files to read on all
four. When many whales clicked at once, chance alone could produce long
sequences. Real sequences could then miss the threshold and the screen
classified some crowded files as empty. That can remove precisely the
windows with both neighbours and change which pairs, triples and runs
qualify. Neither of our controls can put those windows back.

For the [correction](shared-course-pacific.md#files-we-had-lost),
the source team read 605 of the 608 missed sets on all four hydrophones. Three
were unavailable. [They reported +0.217](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8175725997)
for [448 pairs in 47 runs](../experiments/pacific-boxes/mended.txt).
The earlier choice of hours still used a similar screen. We did not analyse
the corrected table. Our comparisons apply only to the tracks retained
in the first reading.

Barkley in 2021 set the track rules. At the other three sites in 2024,
197 of 339 possible pairs had four common centres spanning two minutes.
Of these, 46 missed the angle cut. The remaining 94 near and 57 far pairs
beat the reflection benchmark by +0.409 (+0.111 to +0.846). This comparison
can still put different animals and conditions on the two sides.

Of 188 possible triples there, 68 had the common times. Only 23 supplied
both neighbours with all three directions separated by at least 12°. They
gave 46 focal comparisons on 37 local tracks in nine recordings on five dates.
Clayoquot Slope supplied 20 triples, Cascadia Basin three and Endeavour none.
The excess over reflections was +0.111 (−1.061 to +1.229) and over swaps
+0.135 (−0.448 to +1.122). Even before applying the angular cuts,
only seven runs of dates had a triple with common times outside Barkley.
The plan required eight contributing runs. No contrast could clear that
requirement on this panel, even one as large as the pair contrast (+0.418).
Only four runs contributed after selection. Of 10,000 resamples of the seven,
32 had no usable contrast. Ranges are descriptive. All sites on a UTC date
stay together, including adjacent qualifying dates before the angle screen.

* On 5 March at Clayoquot (10:30 UTC block), the near score was −1 and
  the far score +0.60. On 26 March two blocks supplied 26 of 46 comparisons.
  Omitting the March 25–26 run raises the difference to +0.651.
* Without 19–20 April it falls to −0.374, against −0.016 reflected and
  −0.119 swapped. Neither ranking survives this omission.
* Adding Barkley leaves 53 of 159 time-qualified triples (692 possible),
  106 focal comparisons and ten contributing runs of 17. The excess over
  swaps still spans zero (−0.019 to +0.993). Dropping the cosine entirely
  gives +0.560 (+0.032 to +1.132) across four sites but +0.191 (−0.449 to
  +1.074) outside Barkley. That measures angular drift without correcting
  for opposite sides and cannot replace the planned comparison.

**Inconclusive for the matched question.** A change from pairs to triples
also selects different encounters. The difference between those estimates
does not measure bias. The pooled comparison uses different eligibility rules.

Matching reported centres cannot recover missed clicks, range, beam direction
or signal strength. The controls assume independent signs or exchangeable
paths conditional on those detections. Neither simulates track extraction.
We relied on the original array delays and echo screens. Without waveforms
we cannot verify separate animals or direct arrivals. A common current or
shared hunting conditions remain possible. Every drift uses the finished
window, so this gives no forecast of a [listener's next move](../theories/current/listener-summary.md).

[@sergey-nechaev independently reproduced the table and both omissions](https://github.com/DenisSergeevitch/whales2human/pull/4368#pullrequestreview-6529197497)
and pointed out the seven-run ceiling and the importance of showing both
omissions. The plan, inputs and scores are unchanged.

A stronger check would insert independent, known paths into recorded noise
before detection and run the complete tracker blind. It needs calibrated
arrival delays and levels, including missed detections, and more dates with
both kinds of neighbour outside Barkley. No other years were used here.
