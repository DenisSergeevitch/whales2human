# Does an entry near the beat help the other role keep pace?

**The next complete interval was closer to the old pace in 9 of
14 comparisons.** The apparent advantage reversed one interval
later on the ten pairs with enough follow-up. Every one of those
ten paired paths shared at least one of the starts being scored.
Searching the entire control pool left only three entries with
separate two-interval comparisons, all on 2 March 2015. The
timing contrast is fragile. Coordination remains unresolved.

[T02](shared-rhythm.md) · [#3825](https://github.com/DenisSergeevitch/whales2human/pull/3825)
· @dKosarevsky with Codex · 27 December 2026 · exploratory.
[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/ac50b1f1e3205c4575452fb063e2dd9771fe44d1/experiments/keep-beat/plan.md)
and [subsequent checks](../../experiments/keep-beat/plan.md).
[Joining guide](joining-summary.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment).

## Beyond a quick return

[#3683](https://github.com/DenisSergeevitch/whales2human/pull/3683)
found 20 quick returns in 25 scored cases when B entered during
the first half second past A's expected beat. A quick return
could be followed by an irregular run. Here we freeze A's
period at the median of its last two to five start intervals.
When B starts, A is still pending. Call A's next three series
A1, A2 and A3. We predict the **whole interval from A1 to A2**
with the frozen period, then check A2 to A3 separately.

The control is the nearest other projected beat in the same
conversation with the same ordered roles. At the same delay
past that beat neither has yet started. B can enter later.
Choose before checking any outcome. Require each wait through
the endpoint being scored to be at most ten seconds and free
of the planned quality flags. No replacement after a failed
check. This compares predictability in two situations. It does
not isolate B's effect.

| Cases and interval | Pairs | Entry error | Control error | Closer after entry | Within .5 s, entry vs control |
| --- | ---: | ---: | ---: | ---: | ---: |
| All early, A1 to A2 | 14 | .537 | 1.669 | 9 | 7 vs 4 |
| Same follow-up, A1 to A2 | 10 | .636 | 1.839 | 7 | 5 vs 1 |
| Same follow-up, A2 to A3 | 10 | 1.583 | .706 | 3 | 3 vs 3 |

Mean absolute errors in seconds, weighting each date group
equally. Counts are raw. On those ten, removing each group
left a first advantage of .761–1.866 s and a second disadvantage
of .596–1.097 s. The advantage fell in six pairs. Averaging
both intervals gave 1.110 vs 1.272 s. Pooling pairs instead
gave 1.292 vs 1.191 s. Only **one on each side** held both
intervals within half a second of the original period.

Keeping the same spacing also differs from hitting an absolute
beat. Among the 14, A1 came within a second of the comparison
time in 11 vs 7. A1 and A2 both landed within .5 s of their
original projected times in just 3 vs 3.

## How independent are the comparisons?

Seven of 14 pairs shared an A1 or A2 line. **All ten** with
three returns on both sides shared an outcome line. Five
even used the same interval on opposite sides at different
steps. At B line 1628, the entry path uses 1629, 1630, 1632,
the control 1627, 1629, 1630. The entry's first interval is
the control's second. On the five with distinct intervals
the reversal remains (.232 vs 2.037 s then 1.773 vs .774 s),
but none have completely separate paths.

After seeing this, we searched all eligible controls for
complete windows disjoint from the entry window, from decision
through final A. This uses future availability and measures
support only. Pick the nearest surviving control per entry for
the errors. Separately maximize the count of comparisons with
no overlap across any selected windows in each block.

| End | Candidate pairings | Distinct entries | Groups | Maximum disjoint comparisons |
| --- | ---: | ---: | ---: | ---: |
| A2 | 23 | 13 | 4 | 12 |
| A3 | 5 | 3 | 1 | 3 |

Through A2 the 13 gave .605 vs 1.550 s. Through A3 the only
three entries were lines 364, 495 and 784 on 061b. Their first
intervals now gave **2.526 vs 1.293 s** and the second .578 vs
.976 s. Line 784 alone missed by 5.779 s on the first interval.
This is a different sample, far too small to settle either sign.
Without shared-click and echo screening, excluding only ties,
20 disjoint comparisons through A3 are possible on the broader
pool. That pool has weaker evidence for distinct sources.

## Where the first contrast comes from

| Group by tag | Pairs | Entry error (s) | Control error (s) |
| --- | ---: | ---: | ---: |
| 061b | 8 | 1.447 | .969 |
| 085a | 4 | .401 | 1.999 |
| 090b + 091b | 1 | .194 | 1.074 |
| 106a | 1 | .106 | 2.634 |

Only one group reached five pairs, five needed. Omitting one
group left .667–1.669 s advantage, pooling pairs gave .427 s
and keeping the two larger groups gave .560 s. Excluding
119b, 090b and 091b together gave 1.216 s. The three pairs
with B over .5 s late gave an even larger 1.336 s advantage,
all on 061b. The predicted stronger early contrast failed.

- Before B, the last A interval was already much further from
  its median at entries (1.094 vs .168 s). Subtracting these
  prior errors gives −.557 vs +1.501 s. Freezing the median
  before the last gap gives −.587 vs +1.394 on 13 pairs.
  Regression toward the mean remains possible. **Zero pairs**
  had steady A histories on both sides.
- Predicting the first interval with B's period, the average
  period or a fixed 4.2865875 s gave 1.004, .739 and .631 s
  at entries vs 1.737, 1.701 and 1.210 at controls. The old
  A period was the best of these at entries.
- Averaging all complete controls per issue gave .548 vs
  1.466 s on 17. Requiring no B before control A1 gave .849
  vs 2.066 on eight. Greedily keeping disjoint windows through
  A2 left six (.252 vs 2.053). Requiring both waits over
  150 ms left six in two groups (1.353 vs 1.798, pooled
  disadvantage .014 s). Combining that wait screen with
  separation within pairs left two on one date.
- With ties alone excluded the first interval gave .676 vs
  1.273 s on 38. On the same 33 longer paths the errors went
  from .565 vs 1.236 s to 1.074 vs .623 s.
- Post-score, four earlier and ten later controls gave gains
  of 1.012 and 1.019 s. Rematching only to earlier controls
  gave 13 matches, eight scored (.541 vs .852). Matching on
  prior error and period within .5 s gave 17 matches, eight
  scored (.791 vs 1.709). Allowing an omitted midpoint when
  helpful on controls alone reduced the first advantage to
  .159 s (.537 vs .696). Allowing it on both sides gave
  .378 vs .696. No missing click sequence is asserted.

## Replay and limits

Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's
[retagged table](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. Separate data terms unclear.
Save the linked CSV as `../metronome19.csv` outside the tree.
Python 3.10+ standard library. SHA-256 checked, no hand scoring.

```sh
python3 -I experiments/keep-beat/run.py ../metronome19.csv
```

Of 3,041 marks in 185 blocks, 806 lacked A pace, 968 returned
early, 307 lacked recent B, 142 lacked B pace and 486 failed
history checks. From 332 projections, 212 lacked B in the
window, A came first or tied in 53 and four B marks were
flagged. Of 32 early and 31 later issues, 28 and 20 had
controls. Among 28 early matches 20 entry and 16 control
paths reached A2, 14 jointly. Of 20 later matches eight and
12 reached A2, three jointly. Missing marks cannot show silence.

The script prints the issue and matched lines, then paths by
length and reason. Side 0 is entry and 1 control. Columns give
own, prior, difference, B, shared, fixed errors and quick,
pace, A1, A2 and joint phase rates followed by raw counts.
Coverage gives endpoint index, pairings, entries, groups,
maximum and errors by side. A second scan from B using integer
ticks and sorted clicks recovered all 63 issues and matched
paths, primary losses and both maxima by subset enumeration.
Removing future starts preserved issues with quality flags fixed.

Fourteen reused dates. Local roles may pool callers. Quality
screens use complete marks. No independent localization, direct
arrival proof, movement control or causal inference. Test new
continuous pairs with steady histories, disjoint control windows
and three returns on each side, retaining long gaps.
