# T-208 · Does an identified listener hold back after an identified call?

Question and plan: @ifgolubev ([#208](https://github.com/DenisSergeevitch/whales2human/pull/208), open; [frozen plan](../../experiments/own-tag-reply-plan.md), commit `21ad6b8`) · Run: @lemonleks with omp (Claude Opus 5.5), [#979](https://github.com/DenisSergeevitch/whales2human/pull/979), 21 December 2026 · [Readings](../../experiments/own-tag-reply-run.md) · [Step 1 output](../../experiments/own-tag-reply-step1.md) · [F04 output](../../experiments/own-tag-reply-f04.md) · [Diagnostics](../../experiments/own-tag-reply-diagnostics.md) · [Replay](../../experiments/README.md#own-tag-reply)

**The planned instrument cannot be built on the development dates, so the plan's verdict is "failed instrument".** The plan takes each whale's calls from the tag it wears and ties the two tag clocks by two-way travel time. Then it asks whether the listener holds back after a call reaches it, at the same point in its own calling cycle. On the five development dates, no tag pair passes step 1:

- sw119a/b shares 69 calls, but 37 of them are credited to the wearer on both tags, and only 5 two-way anchors form (the plan needs 10).
- The other development pairs have no candidates at the clock difference implied by `TagOnTime`. The exception is sw078b/c: 4 third-whale matches, at the edge of the ±60 s tolerance.
- On sw090a/b and sw078a/c, `TagOnTime` is off by one hour. For sw090a/b, earlier offsets on record already imply this.
- Amendment A allows for that hour. It was added after step 1 failed and before any reply timing. It recovers 169 and 9 shared calls, but only 1 and 0 anchors.

The single pair that builds is sw091a/b, on an F04 date. If its labels are right, its 49 distance fixes put the whales about 1 m apart (median 1.35 m). The fixes range from −1.20 to 4.64 m, and the negative values show the timing noise. The pair cannot be told apart from one source credited to both tags.

Its reply test has 9.5 expected starts, below the plan's floor of 15. The O/E is 0.95 at 0.25–2 s. The calls form only 2 exchanges (O/E 0.41 and 1.13 each), so no interval is meaningful. Leaving out both copies of the double-credited calls, as the maintainer asked on #208, gives 1.06. The question stays open. These tags cannot answer it with this instrument.

## What the plan asks

On single tags, open PR [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) found that a wearer's quick starts after another voice's coda were about half as common as chance. The plan names three explanations:

- the listener holds back;
- the caller times its call;
- marks are missed when the wearer is calling.

On paired tags, a call by X is read from X's own tag, and Y's starts from Y's own tag. Neither depends on hearing a faint call through another. Two-way timing of calls heard by both tags gives the clock offset and the distance between the whales. That places each call at the moment it reached the listener. The primary score is O/E for listener starts 0.25–2 s after arrival, against shifted moments at the same point in the listener's own cycle (comparison 2).

**Data:**

- the retagged 2014–2016 table of Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)), for calls, focal flags and `TagOnTime`;
- the dialogue table of Sharma et al. ([S01](../../SOURCES.md#s01-dominica-dialogues)), only for a table check;
- pressure-derived depth from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture)), for the depth check.

## Step 1: the instrument

| Date | Pair | Shared calls in window | Labels A / B / third / conflict | Two-way anchors | Result |
| --- | --- | ---: | --- | ---: | --- |
| 2014-04-16 | sw106a/b | 0 | – | – | no shared calls at any offset |
| 2014-04-24 | sw114a/b | 0 | – | – | no shared calls at any offset (sw114a has 1 row) |
| 2014-04-29 | sw119a/b | 69 | 6 / 15 / 11 / **37** | 5 | fewer than 10 anchors |
| 2015-03-19 | sw078a/b | 0 | – | – | no shared calls at any offset |
| 2015-03-19 | sw078a/c | 0 (9 with the hour) | with the hour: 5 / 3 / 1 / 0 | with the hour: 0 | no candidates at the nominal |
| 2015-03-19 | sw078b/c | 4 | 0 / 0 / 4 / 0 | – | fewer than 5 matches (all third-whale, 59.6 s from the nominal) |
| 2015-03-31 | sw090a/b | 0 (169 with the hour) | with the hour: 61 / 13 / 87 / 8 | with the hour: 1 | no candidates at the nominal |
| 2015-04-01 (F04) | sw091a/b | 57 | 25 / 24 / 2 / 6 | 23 | **built**: order 23/23, depth 49/49 |
| 2015-04-10 (F04) | sw100a/b | 0 | – | – | no candidates (one gap-identical pair at any offset, 7,296 s away) |
| 2016-05-12 (F04) | sw133a/b | – | – | – | no `TagOnTime` (9 gap-identical pairs in one 3 s window) |

- **Two-way anchors are rare.** An anchor needs one call by each whale, both heard on both tags, within 10 s of each other. On sw090a/b, with the hour allowed, just one of the 61 calls by A and one of the 13 calls by B fall within 10 s of a call by the other whale.
- **Double credit.** On sw119a/b, 37 of the 69 shared calls are marked as the wearer's own on both tags. This is the double crediting the maintainer asked about in #208, and we reported the same 37 rows there before this run.
- **Clock metadata** ([diagnostics](../../experiments/own-tag-reply-diagnostics.md)):
  - Calls with the same click count and every gap within 1 ms are scanned at every offset. On sw090a/b, 169 sit in one 3 s window 3,599.8 s before the `TagOnTime` nominal. On sw078a/c, 9 sit 3,599.1 s after it.
  - The sw090a/b hour was already implied on record. [T-244](../failed/vowel-move.md) aligned the pair at −1,449.7 s, and our #208 note at −1,449.8 s, against a nominal of +2,150 s. We did not connect these before step 1.
  - On sw119a/b and sw091a/b the shared calls sit in windows starting 0.17 s before and 9.76 s after their nominals. That confirms the reading of the clock origin.
- **sw091a/b:**
  - The clock offset is −2000.291567 s + 6.125 ppm, with residuals within 1.07 ms and no step between files.
  - Anchor travel times fall in two groups: 15 of 23 are 0.10–0.65 ms (0.15–1.0 m) and 8 are 2.15–2.60 ms (3.3–4.0 m).
  - The order check passes 23/23. Travel times near zero would pass it whatever the labels, though, so it cannot tell two whales within a body length (for example a mother and calf) from one source credited to both tags. That is the degeneracy [T-297](pair-range.md) described.
  - Depth differences at the 49 fixes are at most 2.78 m (median 2.07 m). The depth check allows 5 m, so it could not fail on this pair.
  - The plan asks for third-whale calls outside the physical limits to be reported. Both third-whale matches are outside the travel bound. At travel times of a fraction of a millisecond, that says little.

## Step 2 on the F04 pair (reported only, never in the verdict)

| View | Comparison | Calls | 0–0.25 s O/E | 0.25–2 s O / E (O/E) | 2–5 s O/E |
| --- | --- | ---: | ---: | --- | ---: |
| Own tags | 2: same point in the listener's cycle | 39 | 2.66 | **9 / 9.50 (0.95)**; 2 exchanges, 0.41 and 1.13 | 1.09 |
| Own tags | 1: shifted clock | 43 | 2.98 | 11 / 14.76 (0.75); 3 exchanges, one with no starts | 1.07 |
| Single tag | 2 | 29 | 2.91 | 7 / 5.06 (1.38) | 1.21 |
| Single tag | 1 | 33 | 2.00 | 9 / 10.78 (0.83) | 1.18 |

The plan's exchange bootstrap resamples these 2 or 3 exchanges. Its printed intervals reflect only those few units, so they are not quoted here.

- **Too few cases.** The summed expectation at 0.25–2 s is 9.5, below the plan's floor of 15, and there is only one date. As a development result this would read "no verdict, too few cases".
- **Missed marks.** When the listener's own coda overlapped the arrival, the call was marked on the listener's tag 5 of 7 times; otherwise 27 of 32. The deficit of 0.13 is below the plan's 0.15, so masking is not shown.
- **Mutually blind starts:** 1 against 0.08 expected (Poisson tail 0.074), below the plan's threshold of five.
- **Near and far** (median travel 1.4 ms): O/E 0.82 and 1.06.
- **Starts within 0.25 s of arrival** run at 2.7–3.0 times expected. With the whales about a metre apart, some may be overlapping or doubly credited codas: 3 of the 39 eligible calls are double-credited. Leaving the double-credited copies out (below) lowers the excess only to 4 against 1.88 expected.

### Checks asked in the maintainer's review of #208 (run after the F04 test)

The maintainer asked the plan's owner, before scoring, to leave both copies of double-credited calls out of cues and replies, count the losses, and check the clock on anchors held out from the fit. The frozen plan predates that review and has not been amended. So this run follows the plan and applies the checks afterwards with `--review`. They do not touch step 1, so the development verdict stands.

- **Held-out clock.** Refitting the clock without each anchor in turn predicts that anchor's offset within a median of 0.11 ms (max 1.08 ms, n 23).
- **Losses.** Six double-credited copies leave each tag. Own-tag calls eligible for comparison 2 drop from 39 to 37. Single-tag calls rise from 29 to 31, because the listener's cycle changes.
- **Own tags, comparison 2, 0.25–2 s:** O 9 against E 8.50 (O/E 1.06). Comparison 1: 11 against 13.96 (0.79).
- **Single tag, comparison 2, 0.25–2 s:** 7 against 5.32 (1.32).
- **Missed marks:** 3 of 5 overlapped against 27 of 32 not overlapped. The difference is 0.24, but its interval is withheld (56 undefined draws). The first implementation prints "masking not shown" and the second "undetermined".

### Related evidence from review

@abarsegov checked the run with his own code (his numbers, not recomputed here):

- **sw133a has no clock in either source** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/979#issuecomment-7920654214)). `TagOnTime` is blank on all 52 sw133a rows in the original `Shane_Annotations.xlsx` and in S19A, and the two May 12 S06 files hold no absolute time. He found no documented basis to put sw133a/b through the ±60 s gate.
- **Resolving double credits does not rescue a second development date** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/979#issuecomment-7922394572), [results](https://github.com/abarsegov/whales2human/blob/0f09c6c2342ac3ff98caef574a0f20b236a9ac8a/experiments/credited-calls-results.md)). On 31 March 2015, with the one-hour clock adjustment, all 6,561 ways to give each of eight conflicting calls to A, B or neither give at most seven anchors (ten needed). On 29 April 2014, corrections of up to three credits reach at most seven.
- **The F04 O/E depends on the six disputed credits.** Giving each to exactly one wearer (64 assignments) spans O/E 0.893–1.059 with the published instrument, and 0.871–1.087 when anchors, clocks and travel are rebuilt each time. O stays 9 across all 4,096 patterns that also allow neither or both.

## Checks

- **Order of work.**
  - The plan file is byte-identical to `21ad6b8`.
  - The readings needed to run it were committed at [b3ecb1d](https://github.com/lemonleks/whales2human/blob/b3ecb1d2/experiments/own-tag-reply-run.md), before this run matched any call across tags. Cross-tag offsets and double credits already on record from earlier work are listed in the readings' ["Already seen" note](../../experiments/own-tag-reply-run.md#already-seen-by-the-runner-added-after-the-f04-test).
  - Readings raised while writing the code, the step-1 output, the development verdict and Amendment A were committed at [112faf8](https://github.com/lemonleks/whales2human/commit/112faf86), before any reply timing. The F04 reply test was run once afterwards.
- **Two implementations.**
  - omp wrote [`own_tag_reply.py`](../../experiments/own_tag_reply.py). A separate agent wrote [`own_tag_reply_check.py`](../../experiments/own_tag_reply_check.py) without seeing it.
  - Readings 21–25 came from the second agent's questions and were answered by omp. That departs from the plan's "written from this plan alone".
  - They agree on every number both print in step 1, with and without the amendment, and in the F04 and review runs. The second implementation's step-1 output is in the [step-1 record](../../experiments/own-tag-reply-step1.md).
- **Inputs.**
  - Of the scored tags' 247 S19A rows, 245 pair with an S01 dialogue row, and all 245 agree within 1 ms on start and first gap. The 2 unpaired sw091b rows are listed in the diagnostics.
  - The 17 S06 v2 files each match the archive's published SHA-256.

## What this means

- The identified-listener test the plan describes cannot be run on these tags. Paired tags rarely give two-way anchors, double credits are common where they do, and the clock metadata has hour errors.
- The one usable pair is either two whales within about 4.6 m of each other or one source credited to both tags. With 9.5 expected starts, it is far too small to test holding back.
- The post-coda shortage therefore still rests on single tags with unidentified other voices, in the open PRs [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465), [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) and [T-929](https://github.com/DenisSergeevitch/whales2human/pull/929). It also rests on remote recordings whose listeners are inferred from pulse intervals: open PR [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056), supported under the frozen rule (HR 0.44, 0.23–0.83) but fragile post hoc. Neither identifies caller and listener independently.

## Next test

A different identity check, not two-way timing:

- **Stereo direction** on tags with two hydrophones ([#914](https://github.com/DenisSergeevitch/whales2human/pull/914)), to tell the partner's calls from the wearer's without relying on the focal flag;
- **new paired deployments** with synchronized clocks and recorded tag-on times.

The plan's owner may instead amend the anchor rule, for example with a wider window than 10 s. That is a design decision for @ifgolubev and is not taken here.
