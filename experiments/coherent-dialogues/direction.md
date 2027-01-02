# Which side could the returning voice have followed?

2 January 2027 UTC · @musashimiyomoto with OpenAI Codex · [Parent audit](README.md) · [Plan before this extension](direction-plan.md) `02cb144a94` · [After seeing the scores](selection-plan.md) `b29266578c` · [Full counts](direction.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md).

**On 100 ordered returns with a usable cue before and after the return, the two cues had the same type 97 times. On the other three the returning role kept its own type.** Not one observed switch to a different type favored one side over the other. The comparison cannot decide direction. It also **excluded four of the five apparent switches toward the preceding cue** seen without requiring a future call.

## Why 140 mismatches are not 140 different replies

In the [#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543) replay, H is the returning role's last coda, A the preceding other role's coda, Y the return. The [parent comparison](README.md#replay-first) allowed overlap. These are counts of **all** its pairs, not forecasts trained only on differences.

| H relative to A | Y matches A | Y differs from A | What the differences mean |
|---|---:|---:|---|
| Not found | 64 | 15 | No comparison to H |
| Not typed | 74 | 14 | No known previous type |
| Same type | 803 | 12 | Left a shared type |
| Different type | 14 | 99 | All 99 repeated H; none chose a third type |

Of the 140, **12 are demonstrable changes from a known previous label**, 99 are repetitions and 29 cannot be classified that way. The 14 switches *to* A are among the 955 matches, not these 140. This reproduces the known parent counts. The new question is which switches can distinguish past from future.

## Same return, different predictions

For the extension, fit the four-type screen on 2,614 earlier catalogue entries from 2005–2012 only. Rebuild the timeline from scratch. Require H to end before A starts, A to end before Y starts and no more than five seconds earlier. Keep roles within an uninterrupted file and bout; screen clocks, alternate copies, suspect marks, wear bounds and uncertain links as in the [plan](direction-plan.md#samples-fixed-before-scoring). From 1,171 eligible adjacent typed pairs, 508 overlap or touch, one crosses a piece boundary, 119 lack recent typed history, 271 have H not finished before A and 76 fail the remaining screens. **196** survive on nine calendar blocks. A matches 167, H matches 188. On 31 disagreements, 26 keep H and five take A. After two equal prior calls, 18 keep H and four take A. With the original catalogue fit and the parent panel the strict counts are 31 vs five on 36 disagreements, 212 returns total.

F is the next coda of A's role in the piece. Do not skip bad rows. Requiring a clean typed F starting within five seconds **after Y ends** loses 16 missing, 62 out of window and 18 untyped or suspect. On the remaining 100, 93 repeat H with identical cues and four switch with identical cues. All three distinguishable cases repeat H:

| [S01](../../SOURCES.md#s01-dominica-dialogues) lines H, A, Y, F (header = 1) | H and Y | A | F |
|---|---|---|---|
| 1297, 1298, 1299, 1300 | 1+1+3 | 5R2 | 1+1+3 |
| 1808, 1811, 1812, 1813 | 1+1+3 | 5R2 | 1+1+3 |
| 2969, 2970, 2971, 2973 | 5R1 | 5R1 | 1+1+3 |

On the first two, **F itself is the next apparent switch toward the other role** when scored as a return. Counting that future as an unaffected control would beg the question. No case has two different cues both differing from H, even before adding the half-second margin. The original catalogue fit leaves 109 ties in 112, again one past and two future matches with no switch on any of the three. Compare [T-1443](../../theories/failed/wearer-heard-type.md), [T-1111](../../theories/failed/coda-context.md) and [#5247](../../theories/failed/count-sides.md).

## Forecasts with history held constant

Mean log probability gain in bits per return, equal weight per nonempty calendar block. A positive value favors the first rule. Prior types, run, local pace and activity enter the baseline, not motion. The two updates put 10% weight on copying a differing cue or on a distinct answer inferred from **other** blocks. Abstentions retain baseline probabilities. A pooled rule learns the same kind of changes without the cue label. All [rules and thresholds](direction-plan.md#forecasts-and-counterexamples) were set before this computation.

| Contrast | Returns | Blocks with different forecasts | Gain | Range deleting a block and refitting |
|---|---:|---:|---:|---:|
| Copy vs history | 196 | 7 | −.00540 | −.01243 to +.00343 |
| Distinct answer vs history | 196 | 9 | −.11272 | −.12089 to −.09110 |
| Distinct answer vs pooled | 196 | 5 | +.00962 | +.00607 to +.01082 |
| Copy, past vs future | 100 | 3 | −.00239 | −.00428 to −.00032 |
| Distinct answer, past vs future | 100 | 3 | +.00239 | +.00032 to +.00428 |

Both forward updates miss the .05-bit requirement. Direction is **underidentified** by the five-block rule. Weighting individual returns instead gives +.00611 for copying; the sign is unstable. Joining calendar blocks through [shared wearers](../../SOURCES.md#which-recordings-overlap) leaves only three nonempty groups and no hits for the distinct rule. The score is conditional on a classified return and does not forecast calling or nonreturn.

Only three returns differed from both H and A, all departures from H=A. `1+1+3` → `5R1` occurs twice in two blocks, the reverse once. Nine of 81 possible non-copy maps get all three in hindsight. The fitted rule puts weight on a different answer 170 times and gets two right, the same hits as the pooled rule in 179 attempts. This is not a transferable dictionary. See [T-1533](../../theories/failed/content-test.md) and [T-3684](../../theories/failed/third-form.md) for different tests.

Keeping each role's own transition counts, as in the [whole-string challenge](README.md#let-cues-and-histories-change-together), gives 6.11 expected switches toward A vs five observed. Only five row indicators can change, on 10 April 2015 and 12 May 2016. **None** can move into or out of a third type after disagreement. The paired net switch score can vary on just two rows on 12 May. This is a limit of the control, not a population test.

## What the filters hid

**Post-score diagnostics.** Relax only the demand that Y be a classified five. Among disagreements, 31 become 32: S01 line 3118 has six marks. Thus one recorded return falls outside both types if the marks are correct. Among agreements, 165 become 185: eight rejected fives, five shorter and seven longer. Among the 31 classified disagreements, a third classified type appears elsewhere in the same piece only twice and in the preceding 20 seconds **never**. This does not imply that another type was impossible.

Four switches ran from `5R2` toward `1+1+3` (Y lines 932, 1300, 1813, 1994; four March 2015 dates). These are four of six opportunities with this cue versus zero of two with another cue; only 26 March contains both conditions. All four are non-1 role labels. **None has a qualifying F**: three gaps fail and one lacks a later call in the piece. None can vary under the transition control. The fifth switch (2994) has just 18.1 ms between A's listed end and Y's start on the recorder and identical cues on both sides. A recorder gap is not a time bound at a whale. The direction comparison loses the cases of interest rather than showing they were unrelated to A.

No new encounters or independent source assignment. Roles can be [reused](../../theories/current/one-name.md) and [follow loudness](../../theories/current/caller-audio.md). Missing calls, movement, shared activity and detection may explain the sequences. A new test needs localized encounters with independently checked timing and coverage, competing types, and outcomes recorded whether or not A calls again. Keep the [forward switch prediction](../../theories/current/coherent-dialogues.md) separate from the availability of a future comparison.

## Replay

Use the [same seven checked files, credits, environment and download commands](README.md#reproduce-from-the-repository-root). From the repository root in the same shell:

```sh
OPENBLAS_NUM_THREADS=1 "$d/env/bin/python" -IB experiments/coherent-dialogues/direction.py \
  "$d/dialogues.csv" "$d/types.csv" "$d/S19A.csv" > "$d/direction.out"
diff -u experiments/coherent-dialogues/direction.txt "$d/direction.out"
```

Expect empty diff. [Main calculation](direction.py), [independent neighbor-index recount](order_check.py), [exact support](direction_paths.py) and [selection check](selection.py). The recount checks every ordered line tuple and the five mismatch categories; it shares labels and quality flags. The selection check independently recovers the 196 ordered rows before adding rejected targets. Original calculations are preserved in [result.txt](result.txt).
