# T-762 · Only 12 of 32 one-second entries have a matched cue credited to the other wearer

[#762](https://github.com/DenisSergeevitch/whales2human/pull/762) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/join-witness-plan.md) · [Follow-up checks](../../experiments/join-witness-coverage.md) · [Code](../../experiments/join_witness.py) · [Replay](../../experiments/README.md#join-witness)

**In 32 one-second windows the second tag corroborates 21 complete
cues, of which 12 have the other wearer credit. Eleven of those 12
come from one date.** Most exact-match misses still have a start
near the predicted time. The distinction matters when selecting a
specific pair of calls for a recipient test.

## Different denominator

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) asks
how often a wearer starts after another onset, controlling for its
cycle. #740 compares the preceding and following second. Here condition
on an already matched **wearer start** and audit its proposed cue.
We do not estimate their hazard, reproduce their exclusions, or need
evidence that the wearer finished an earlier series to score H1/H2.
Unlike #606 the target anchors the search backward. Unlike #747 no
pulse measurement is used to resolve the source.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) after both records
end. Of 3,933 rows from 23 tags on 14 dates, 3,919 have complete positive
intervals and 3,863 also have ≥4 clicks. Match ≥4 by count and every
gap within 2 ms, unique both ways per same-date tag pair. Of 308 links
across ten possible pairs, 305 have a distinct link within 60 s on
both clocks and onset lag within 100 ms. Of these, 140 mark exactly
one wearer with explicit 1/0 credit. Call that recorder A, the other B.

At each target start take the latest A nonfocal onset strictly earlier
by ≤1 s. For 108 there is none, for 32 exactly one. No trained model,
ties or short cues. A separate earlier or later link may supply context.
The dates and recordings have been studied before.

| Date | Cues | H1 exact | H2 B wearer | Local expectation | H3 active / assessable |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 2 | 1 | 0 | .083 | 0/2 |
| 2015-03-19 | 3 | 1 | 0 | .000 | 0/3 |
| 2015-03-31 | 15 | 8 | 1 | .636 | 0/15 |
| 2015-04-01 | 12 | 11 | 11 | 5.322 | 0/11 |

## Three decisions

**H1 · Exact visibility failed.** Require one B row in its own prior
second, same count ≥3, positive gaps, onset residual ≤50 ms using
the target lag, spread of corresponding lags ≤4 ms. Only 21/32, or
65.6%, clear this screen, short of 75% on ≥12 cues. Moving the search
window and predicted cue by ±1 through ±10 s gave zero matches in
640 trials. This rejects the planned yield despite strong timing
specificity. Dropping March 31 gives 13/17 and dropping April 1 gives
10/20. For example A lines 1368 → 1369 have a B start 1483 before
1484 but fail the lag spread test.

**H2 · Reciprocal credit passed only as a pooled comparison.** Of 21
visible cues with controls, 12 are credited to B (57.1%) and nine
are nonfocal on both. Expect 6.04 (28.8%) using the local fraction of
positive labels in each B cue REC among complete ≥3-click rows with
binary credit within 30 s of target, excluding cue and target.
This clears a majority and +15 points on ≥8 cues. The comparison
conditions on known links and uses future marks. Dropping April 1
leaves 1/10 vs .72 expected, losing both gates. Eight of the 21 have
no wearer marks anywhere in the B cue excerpt, including lines
2037/2322. With an available B mark, 12/13 vs 6.04 expected.
This last screen can select the answer itself. See
[@siriusfreak on #606](https://github.com/DenisSergeevitch/whales2human/pull/606#pullrequestreview-6439610419)
and #714 on uncertain label coverage.

**H3 · An already active wearer failed.** In 31 windows a previous
A wearer start is known within 30 s and its row has a known end.
Zero of 31 are active at the cue and zero at target. The same holds
for all 310 control probes spaced every 100 ms from 50 to 950 ms
before the target. The predicted half and +10 points above that
exposure control on ≥10 cases both fail. Thirteen windows also have
the prior series and trigger located on B, with zero active there.
The contrast has no exposure variation. It rules out an explanation
by a still-running **marked** wearer train in these windows only.

## Challenges and limits

- [After scoring](../../experiments/join-witness-coverage.md), 10/11
  H1 misses have B starts within 50 ms. Eight have equal counts,
  two match after a single deletion (A targets 2127 and 2618). One
  window, target 1356, has no B start in that second. No competing
  starts in the 21 successes. The 12 positive credits cluster in six
  B excerpt combinations. No earlier complete A nonfocal row runs
  through a cue.
- Greedy disjoint target windows on both clocks give 17/26 visible,
  12/17 reciprocal and 0/25 active. Rebuilding links at 1 ms per gap
  and cues at 2 ms spread gives 17/33, 11/17 and 0/32. No gate changed.
- A separate decimal reader and time search reproduce 32, 21, 12,
  6.041552 expected and 0/31. The same encounter can contribute many
  windows. Echoes, edits, paths and mistaken credit remain possible.
  No unmarked interval proves silence. Test new paired encounters with
  synchronized audio and independent source confirmation.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) · [#740](https://github.com/DenisSergeevitch/whales2human/pull/740) · [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) · [#606](https://github.com/DenisSergeevitch/whales2human/pull/606) · [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) · [#383](https://github.com/DenisSergeevitch/whales2human/pull/383) · [#747](https://github.com/DenisSergeevitch/whales2human/pull/747)
