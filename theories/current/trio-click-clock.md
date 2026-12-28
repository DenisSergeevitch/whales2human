# T-3655 · Can a click list verify the half-second ending off Norway?

**The two lists agree closely on where the regular train ends on
199c. They cannot establish when the sound on 199b reached that whale.**
The proposed depth-based clock correction failed. Applying it would
move most of the matching train boundaries apart.

@TeaOwl with Codex · 27 December 2026 · [#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655)
· [Plan](../../experiments/trio-click-clock/plan.md)
· [Additional check](../../experiments/trio-click-clock/addition.md)
· [Replay](../../experiments/trio-click-clock/README.md)

## A check on the pivotal case

On 18 July 2005 the seventh listed slow click on sw05_199b falls
0.5 seconds before regular interval 153 ends on sw05_199c. The
[matched comparison](https://github.com/DenisSergeevitch/whales2human/pull/3652)
depends on that case. The outcome is a recorded boundary. The final
regular click can precede that boundary or the list can stop early.

On the printed clock the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
has 12 distinct marks within 15 seconds either side. One train has at
least four consecutive clicks with gaps from 0.3 to 2 seconds. Its
last mark falls **18.5 ms before** the regular interval ends in the
[Burslem, Miller and Isojunno archive](../../SOURCES.md#s2648r-norwegian-sound-intervals).
The next listed mark is over two seconds later. Thus the final regular
mark falls **481.5 ms after** the slow mark on nominal clocks. These
digits describe tables, not arrival precision. A one-second change
can reverse the order. An unlisted click need not be absent. The last
listed click is not a measured time of deciding to stop.

## Why not shift the click times to match depth?

[The depth check](transit-dive-boundaries.md) excluded 199c. We reproduce
229 near-minute matches, median absolute discrepancy 10.62 m and
90th percentile 14.87 m. We tried a constant time shift, setting aside
ten minutes either side of the disputed end on both 199c lists.
Of 14,401 integer shifts the first half favored adding **-7 s** to
the click times. Only 51 of 191 temporal matches were then within 3 m.
Fitting in reverse gave -6 s.

| Second half on 199c | Within 3 m / within 1 s | Median absolute error | 90th percentile |
| --- | ---: | ---: | ---: |
| Printed | 7/30 | 9.19 m | 13.48 m |
| First-half time shift | 10/31 | 8.90 m | 22.57 m |
| First-half depth bias only | 5/30 | 6.73 m | 10.01 m |

The two other whales' minute records used as decoys gave 0/0 and 0/29
on validation. One was unsupported. The required 50 temporal matches
and errors at most 1 and 3 m were missed. Even choosing by the second
half itself gives 10/32 within 3 m. No calibrated correction follows.

## Do other ends favor the printed clock?

After seeing the local match, we [specified](../../experiments/trio-click-clock/addition.md)
a comparison outside the same exclusion window. Match distinct train
ends to distinct annotated ends within 0.5 s. The best rival is selected
separately in each half over integer shifts of 1 to 30 s either way.

| 199c | Printed | Shift by -7 s | Best displaced | Shift |
| --- | ---: | ---: | ---: | ---: |
| First half | 271/314 | 3/314 | 32/314 | +1 s |
| Second half | 30/53 | 0/53 | 2/53 | -27 s |

Starts agree too, 296/314 and 30/53 against best rivals of 10 and 2.
The printed clock also wins for ends at 0.2 and 1 s tolerance.
Uneven coverage matters. Only 31 qualifying train ends are available
for 53 second-half annotations. [#2964](../../experiments/buzz-marks/README.md)
also found missing buzzes. Timing agreement can come from shared
annotations. It cannot certify depth values or independence.

**Next test.** Compare the raw tag pressure clock against the click
depth extraction and the minute summaries. To test a response, first
identify the emitter and directly locate the incoming slow sound on
199c, with the regular clicks and the next expected beat timed on that
same recording. A break already underway before arrival would rule
out initiation by this cue. No direct sound, separation at that moment
or cross-tag synchronization at this precision was available here.
