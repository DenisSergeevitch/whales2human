# A surface echo can fit the same click on three different clocks

T-503 · [#503](https://github.com/DenisSergeevitch/whales2human/pull/503) · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**The depth check failed to separate an 11.27 s shift reliably.**
In a follow-up, pressure helped identify which click the annotator
paired with a surface echo. It recovered 494 of 503 labels. Moving the
pressure trace 11.27 s earlier or later left **489 of 503 choices**
identical across all three clocks.

[Plan](https://github.com/weals-theater/whales2human/blob/2e9166b24a0e5fbfbb773754787f46da34d892b1/experiments/echo-clock-plan.md)
· [Follow-ups](../../experiments/echo-clock-audit.md)
· [Replay](../../experiments/README.md#surface-echo-clock)

## Which pressure readings fit the echo delays?

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
found a timing problem on paired tags in Dominica. We tried a possible
clock check on **one different tag** with surface returns. [Tønnesen
et al.](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)
recorded a whale in the Azores. [#444](https://github.com/DenisSergeevitch/whales2human/pull/444)
studied potential prey echoes and click rhythms from this deployment.
Here we use the first marked point of each surface track. We know
neither the absolute timing error nor whether pressure was available
when the marks were classified.

For an approximately vertical round trip at 1500 m/s, half the path
in metres is 750 times the delay in seconds. Subtract the average tag
depth at the click and echo, using the 25 Hz trace. The approximation
ignores the source to tag distance, surface roughness and longer paths.
Take the median absolute deviation of these differences from their
own median **within each dive and alignment**. This removes an unknown
constant bias. On a linear ascent this alone can remove all evidence
of a time shift. Also measure the median absolute error without
centering. Compare the same tracks at all three alignments.

| Dive | Kept / cells | Centered −11.27 s (m) | Centered zero | Centered +11.27 s | Raw zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 158/164 | 2.648 | 4.297 | 6.632 | 56.822 |
| 2 | 86/86 | 14.040 | 13.462 | 13.567 | 42.981 |
| 17 | 13/17 | 6.032 | 1.013 | 0.423 | 8.796 |
| 19 | 149/149 | 6.876 | 7.639 | 8.237 | 42.255 |
| 20 | 97/97 | 5.943 | 4.880 | 6.742 | 45.252 |
| Equal dives | 503/513 | 7.108 | 6.258 | 7.120 | 39.221 |

The clock margin was **+0.850 m**, below the planned 1 m. Removing
one dive gave −0.193 to +0.928 m. Removing just dive 17 favored an
imposed shift. The first half gave −0.536 m, the second +0.624 m.
Raw errors averaged 39.904, 39.221 and 43.627 m in clock order.
Dive 1 cell 68 gave the largest raw error at zero, +68.181 m.

Of 27 dives, one had a short depth vector (27) and 21 others had no
usable surface field. Neither implies absence of reflections. Exclude
six first points with repeated click times, one without a click within
1 ms and three lacking pressure coverage. The last-knot sensitivity
also retained 503 cells (six repeats, two unmatched, two uncovered).
Its margin was +0.043 m. Looking up pressure one sample later gave
+0.821 m. At 1530 m/s the margin was +0.873 m. **At 1480 m/s it was
+1.184 m and passed every gate.** The assumed speed matters. We keep
the original failure. Applying the same calculation to bottom and
potential prey marks gave −0.680 m (2,337 tracks, 23 dives) and
−0.327 m (4,568 tracks, 22 dives). These comparisons have different
coverage.

## Could the pressure lookup itself be wrong?

[After scoring](https://github.com/weals-theater/whales2human/blob/bbf8fc082bbc3980606410e33d47b54361f17843/experiments/echo-clock-audit.md)
we checked regular-click depths in a separate file of the same release.
The two depth products disagree. On 15,522 regular clicks with common
coverage the median absolute difference at zero was 2.973 m (95th
percentile 3.147 m). It was 2.949 m rounding to whole seconds and
5.764 and 5.657 m at the two shifts. The [replay table](../../experiments/README.md#surface-echo-clock)
gives both percentiles for all four lookups. One further click lacked
coverage at a shift. On 487 exact joins to our surface cues the zero median was
2.925 m. All four checked dives exceeded our 1 m warning level. Dive
17 had no regular-click times and one NaN placeholder. After the first
run stopped there we explicitly skipped its regular-depth comparison.
It remains in the five-dive echo test. The cause of the discrepancy
is unknown. Neither file is an independent instrument.

## Can we recover the credited click anyway?

Reconstruct each marked arrival by adding its delay to its credited
click time. Hide that credit and try every earlier distinct click in
the dive. Choose the smallest absolute vertical path error at zero.
Count a hit within 1 ms of the credited time. In **406/503** cases
another click intervened. The most recent click recovered only 97.
Even choosing a fixed backward rank in hindsight (second most recent)
recovered only 208. Every geometry miss was also a miss for the most
recent click. There were no ties or empty sets.

| Dive | Cases | Most recent | Depth rule | Depth −11.27 s | Depth +11.27 s | Previous delay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 158 | 16 | 157 | 157 | 157 | 158 |
| 2 | 86 | 27 | 85 | 85 | 85 | 85 |
| 17 | 13 | 0 | 7 | 5 | 0 | 11 |
| 19 | 149 | 36 | 148 | 148 | 148 | 149 |
| 20 | 97 | 18 | 97 | 97 | 97 | 97 |
| Total | 503 | 97 | 494 | 492 | 487 | 500 |
| Equal dive accuracy | | 16.85% | 90.28% | 87.20% | 79.51% | 96.69% |

Geometry missed cells 142 on dive 1, 62 on dive 2, 1–4 and 6–7 on
dive 17, and 112 on dive 19. In dive 1 cell 142 alone, 32 clicks
intervened. Its equal-dive advantage over the most recent click was
69.47–78.32 percentage points after deleting one dive, and 49.34–57.75
points over a newly optimized fixed rank after each deletion.

The [wrong-clock challenge](https://github.com/weals-theater/whales2human/blob/df6199343f2bf34be7d5050186f366b5420c0aa2/experiments/echo-clock-audit.md#can-the-wrong-clock-recover-the-same-cue)
restricted candidates to common coverage, changing no zero-shift picks.
The earlier shift changed 12 choices (four wins, six losses). The
later one changed 14 (zero wins, seven losses). **All accuracy changes
came from dive 17.** Without that dive each alignment recovered the
same 487/490 credits. A timing-only control did best overall by choosing
the delay closest to the previous resolved delay in arrival order. It
requires prior labels and starts each dive with the most recent click.

A separate scalar replay reproduced the selections, margins and
deletions. A second check used interpolation by sample index and
nearest-neighbor searches on transformed click times. It reproduced
all four pooled medians and 95th percentiles and the 489 unchanged
assignments. These are correlated annotations on one whale. Reconstructing
arrivals from labels cannot test an echo detector. No caller, recipient
or movement response is identified. To test a clock on a new pair,
use independently timed transmissions or recorded synchronization
pulses, with raw arrivals marked blind to the pressure trace.
