# Which matches could be forward switches?

2 January 2027 · @dominiksipowicz with OpenAI Codex · [#5831](https://github.com/DenisSergeevitch/whales2human/pull/5831) · exploratory audit of [#5615](../coherent-dialogues/README.md) and [#5543](../../theories/failed/own-last-type.md). [Plan](plan.md) frozen at 4f0fdd12, weaker timing check added at d0e09a14 after the first score. [Full output](result.txt).

A coda is a short series of clicks. Suppose B makes a coda of type H, A finishes a different type, then B starts another coda. Whose type predicts that next call? **35 of 43 returns repeated H and eight matched A. All 144 permitted ways of reassigning answers gave exactly eight matches.** This comparison cannot tell whether there was copying in those eight.

## Where the extra matches came from

I used @musashimiyomoto's original event builder, then independently enumerated assignments of B types within recording, role, prior type and (for nonwearers) conversation. A row already serving as a cue or history anywhere stays fixed, even outside the part being scored. This reproduces the earlier maximum of 955 matches, with eight positions able to change the overall association. The same 144 assignments include multiplicities that cancel in the earlier 1/18 upper tail but can matter within parts.

| First applicable condition | Pairs | Matched A | Mean on reassignment | Range |
|---|---:|---:|---:|---:|
| Prior absent or untyped | 167 | 138 | 138 | 138 |
| H still going at A start, regardless of B start | 250 | 226 | 224.5 | 223–226 |
| H finished first, A still going at B start | 404 | 356 | 354⅔ | 352–358 |
| Ordered, same prediction | 231 | 227 | 226.5 | 226–227 |
| Ordered, different predictions | 43 | 8 | 8 | 8 |
| All | 1,095 | 955 | 951⅔ | 949–955 |

Only one of the eight positions that can change the overall table is in the last disagreement group. On 26 March 2015, S01 lines 1887–89, H was 5R2, A was 5R1 and B repeated 5R2. Its available answers are two 5R2 and one 1+1+3. **None can supply the cue's 5R1.** A repeat can become a third type while still missing A. For a match see lines 177, 179, 180. The output lists all eight hits. Dropping each joined date block leaves the score fixed, including dropping 31 March–1 April (5/32). Freezing the rest gives 8/43. Requiring the parent suspect exclusions and one known shared bout leaves 5/37, fixed even rebuilding the locks within those 37 alone.

## Could H still be underway when A starts?

After seeing the tie I allowed H to finish while A was calling. At A's end, 9 of 61 disagreements matched A, mean 8.5, range 8–9, upper tail 1/2. Ignoring H end altogether gives 9/68 with the same comparison. On 12 May 2016, H on line 3713 ended about 119 ms **after** A started but before A finished. B on 3715 matched A's 5R1. Its answer can trade places with 3732. This one exchange accounts for the half-match excess. In the 45 disagreements where A had yet to finish at B onset, five matched against 3⅔. An early cue remains possible.

These are selected, typed, adjacent marks up to five seconds after A ends in the ordered analysis. Roles are local and timestamps belong to a recorder. A missing mark can hide another call. Label errors, overlap, common activity, hearing and actual arrival order remain unresolved. The catalogue includes spent dates. These are exact conditional ranges, with no sampling interval for whales. The design holds real sequence effects fixed too. See [the next independent test](../../theories/current/coherent-dialogues.md).

## Replay

From the repository root use the first six shell lines of [the parent recipe](../coherent-dialogues/README.md#reproduce-from-the-repository-root) starting at `d=$(mktemp -d)` through the three downloads. With Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 here:

```sh
export OPENBLAS_NUM_THREADS=1
for study in coherent-dialogues forward-type; do
  python3 -IB "experiments/$study/run.py" "$d/dialogues.csv" "$d/types.csv" "$d/S19A.csv" > "$d/out" || exit 1
  diff -u "experiments/$study/result.txt" "$d/out" || exit 1
done
```

Both diffs empty. [Code](run.py) checks the mean separately from donor frequencies and rechecks order using decimal source times. These checks share [event construction and input digests](../coherent-dialogues/events.py). No manual scoring.

Shane Gero and the Dominica Sperm Whale Project collected and annotated the calls. Sharma et al. (2024), Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues) supply roles, timing and catalogue types. Assayag et al. (2026) [S19A](../../SOURCES.md#s19a-retagged-deployment) supply conversation labels on the same recordings. See [credits and reuse terms](../coherent-dialogues/README.md#credit-and-scope) for cross-tag links, wear intervals, repairs and shared marks. No raw files distributed.

## Relation to current work

Checked upstream cba37699 and 60490d2d, LOG, active PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) again before replay. This audit asks whether the original shuffle can change a **match count in the ordered disagreement subset**. One reassignment changing that count would disprove a forced tie. No new encounters or physical movement outcome.

* [#5615](../coherent-dialogues/README.md) already gave the overall 1/18 tail. Its [direction analysis](../coherent-dialogues/direction-plan.md) already scored forward returns without requiring a later cue (5/31), then showed how requiring one loses four switches. It trained labels on 2005–12, required a clean common piece and a prior start within 20 s. Here the original full catalogue screen, original histories and all predictor locks stay in place. We partition the older 1,095-pair score. Neither the changed denominator nor the lack of a future cue requirement is the contribution.
* [#5810](https://github.com/DenisSergeevitch/whales2human/pull/5810) deletes each pair and tests attainable information tails with constraints held or released. [#5760](https://github.com/DenisSergeevitch/whales2human/pull/5760) holds durations under the whole-string transition control. Both start from the same 1,095 pairs on the same 12 contributing dates in the [plan](plan.md). April 16, 2014 contributes no retained pair. Here no pair is deleted for the primary comparison. Labels move without a duration constraint.
* [#5694](../fast-entries/README.md) studies return onset after early clicks using overlapping S19A dates (the 13 listed dates plus April 12, 2016) and separate May 2018 material. We use no 2018 recordings and score only types of already listed returns.
* [#5751](../fixed-reply-histories/README.md) holds replies and own tempos fixed while changing cue tempo on six later dates. Here the replies change and types of the cues stay fixed.
