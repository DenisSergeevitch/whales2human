# Can losing overlapping calls explain the two-second pause?

T-1056 follow-up · [#3704](https://github.com/DenisSergeevitch/whales2human/pull/3704) · @ormeilu with Codex · 27 December 2026 · exploratory
[Plan](../../experiments/remote-phase/plan.md) (517aa41639) · [Diagnostic](../../experiments/remote-phase/grouping.md) (0cd2c1b) · [Replay](../../experiments/remote-phase/README.md) · [Output](../../experiments/remote-phase/output.txt)

The first plan was committed locally before scoring. The grouping diagnostic was committed after the first search failed and before its own score. Both calculations and the separate recount finished before the first push and draft on 27 December.

**The search failed its controls.** A detector requiring consecutive peaks recovered only one of 196 planted short codas. Even granting perfect separation of interleaved peaks, the loss pattern learned from other recordings made the forecast of real marked returns worse than using recent activity alone. The direction of loss changed between recordings. We still cannot estimate how many actual answers Haifa annotators missed.

## Why the control can have more overlap

In [T-1056](remote-shortage.md), the question is whether B starts within two seconds **after the last click** of A. In [T-1068](remote-join.md), time runs from A's first click. A start inside A's coda can count as unexposed in the first test. Of 98 matched pairs here, the insertion fell inside an A span in **34 control slots and only 3 exposed slots**. Losing simultaneous clicks could therefore remove more controls than quick answers. This test concerns the [pause](pause-summary.md), leaving the [joining](joining-summary.md) forecast open.

We reused the 16 listener files from [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI and DSWP recordings with University of Haifa annotations. All 32 hashes passed. We reproduced 192 returns, 20 in the window vs 33.03 at equal time since B last finished. A and B here mean groups separated by the time between pulses within a click. They can mix animals and admit echoes. The 2023 files have one channel. The [2022 stereo tracks](../../experiments/id-bandnull-remote.md) give no independent confirmation. An apparent ending at the recorder does not establish a direct arrival at a listener.

The [frozen screen](../../experiments/remote-phase/plan.md#source-and-clock) removed 89 of 995 rows with similar gaps. Applying [W04's program rule](../../experiments/w04_remote.py) to this subset removes 83. It compares with retained rows using a strict floating-point limit, whereas we included the 2 ms boundary and compared with all earlier rows. Similar rhythms may be distinct calls. Rebuilding the voices left 22 of them and 318 own marks. Excluding 23 overlapping origins and 9 with no follow-up left 286 pauses. Unknown marks censored 110, cluster ends two and the time cap one. Of 173 returns, 144 had four or five clicks.

## Same call, different backgrounds

At the same elapsed time as a return, we placed one recorded four- or five-click coda of that apparent voice into two **other** pauses still at risk in its file. One had a recent A ending, the other did not. We held the waveform and level fixed. We scored the forecast on the original marks throughout. We found 98 paired comparisons from 15 donor calls. Four returns lacked a donor, 56 had only unexposed alternatives, seven only exposed and eight neither. We excluded 33 candidate slots near their donor. Repeated donors, backgrounds and possible dates prevent treating pairs as independent.

The search saw only sound and sample rate. All clicks had to match within 5 ms and carry B's pulse interval. The planned consecutive search found 1/98 exposed and 0/98 control plants, also only 1/103 eligible natural short marks. A forecast offset from this search was unsupported in every fold. We then recorded a [second question](../../experiments/remote-phase/grouping.md) before calculating how many targets could be assembled from exactly these peaks if we knew which ones belonged together.

| Perfect separation of surviving peaks | After A | Control |
|---|---:|---:|
| Full level, timing alone | 66/98 | 57/98 |
| Full level, timing and voice | 63/98 | 55/98 |
| Half amplitude, timing and voice | 53/98 | 40/98 |
| No insertion, accidental complete match | 0/98 | 0/98 |
| Original eligible marks, timing and voice | 15/17 | 69/86 |

Full level recovered both members of 32 pairs, only the exposed member of 31, only the control of 23 and neither of 12. Among insertions inside A spans it recovered 3/3 vs 14/34. In the 20–250 ms after an ending it recovered 7/8. These are ceilings given these peaks. A human can hear clicks outside the peak list, and a real splitter lacks the answer key.

### Removing starts inside A’s calls

[After review](https://github.com/DenisSergeevitch/whales2human/pull/3704#issuecomment-8123053826),
I checked @crimeacs’ split using the voice counts under “perfect grouping”
in the [output](../../experiments/remote-phase/output.txt). Subtracting
the overlap row from the total leaves **60/95 (63.2%) after A and 41/64
(64.1%) in control** at full level. At half amplitude the figures are
53/95 and 32/64. The pooled full-level advantage disappears outside A
spans. Removing individual starts breaks the pairs. The similar fractions
cannot establish equal detectability or bound what annotators missed.

## Real forecast

Held out one [possible date block](../../experiments/remote-phase/plan.md#source-and-clock) at a time. Within B and elapsed pause time, history uses counts of own endings and earlier A activity. The free model also fits a recent A ending. The loss model instead multiplies relative odds after A by the training recovery ratio, refitting history. We apply short-call loss to every return as a stress test. This holds earlier clocks fixed, unlike [inserting disputed starts](../failed/remote-reply-gap.md). Features stop 20 ms before each competing time, conditional on supplied endings and offline voice labels. No motion, reception or real-time end recognition is available.

| Model | Expected in window, 20 observed | Held log gain per return vs history | On 144 short returns |
|---|---:|---:|---:|
| History | 28.78 | 0 | 0 |
| Free ending cue | 18.04 | −0.00080 | −0.01188 |
| Loss with perfect separation | 39.26 | −0.03959 | −0.02813 |
| Reverse that ratio | 20.58 | −0.00325 | −0.01420 |
| Half-amplitude loss | 47.52 | −0.10185 | −0.08203 |

Log gains are in nats. The pooled fitted hazard ratio was 0.486. Matching the total count closely can still put probability on the wrong returns. Pooled recovery went the wrong way for a shortage. Removing CETI22-027 (25 exposed hits vs 10 control in 28 pairs) reverses that contrast to 38 vs 45. CETI23-223 alone gives 4 vs 10 in 15 pairs. B10 contains 107 returns and 19 of 20 exposed returns. Training outside B10 gives a ratio of 2.22, losing 0.06485 nats per return on B10. Deleting each block and rebuilding everything gives gains from −0.04477 to +0.00729 for loss and −0.01094 to +0.01483 for the free cue. Without B10 they are +0.00628 and +0.01188. Holding out whole years gives −0.02721 and −0.02072. Neither the sign nor the size transfers reliably.

One block accounts for the net loss at full level. Multiply each reported
unit gain by its held-out return count. B10 contributes 107 × −0.06485 =
−6.939 nats, the other five blocks together +0.090, for −6.849 overall
(up to rounding). This keeps the original fits. Deleting B10 and refitting,
as above, answers a different question.

**Why this differs from the original gain.** At the original cutoff the free cue gains +0.02033 by recording number and +0.01131 by possible day block. With the gap screen those become +0.01581 and +0.00029. Moving the cutoff back 20 ms gives the table above. At 700 ms the window itself moves, covering 22 starts and giving +0.02708 for the free cue. The primary offset applied there gives −0.07671. These are sensitivity checks on reused clocks.

[An independent calculation](../../experiments/remote-phase/check.py) matched both recovery counts and the main gains using nearest peaks and a Newton fit on shared risk sets. See [check output](../../experiments/remote-phase/check.txt). Codex designed and ran both calculations. The original studies stand. A decisive test needs fresh continuous encounters with a synchronized independent receiver, caller assignments outside the timing test, and blind annotation of both exposed and comparison pauses, especially when another call is still underway.
