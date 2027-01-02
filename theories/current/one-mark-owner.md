# Can two linked calls rely on the same mark?

T-3074 · [#5862](https://github.com/DenisSergeevitch/whales2human/pull/5862) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory methods audit

**All 441 eligible links across tags can keep enough matching clicks at the same time, assigning each disputed mark to just one row. Of those, 439 pass even if neither row gets any disputed mark.** On 31 March and 1 April 2015 one link each can lose support under a different choice of owners. Neither failure requires changing the clock.

[Committed plan](https://github.com/weals-theater/whales2human/blob/3f945ebd04f406aa5e4f8bfa704c2e2cc1c0722d/experiments/one-mark-owner/plan.md) · [Analysis](../../experiments/one-mark-owner/analysis.py) · [Counts and witnesses](../../experiments/one-mark-owner/result.txt)

## Why the links have to work together

A coda can appear in two rows because two tags recorded it. [@lemonleks's #3074](../../tools/coda-pairs.md) linked the rows by timing. But two rows **on one tag** can also share a click mark, as [@NikitaZhidkov found](second-voice.md). Then the two cross-tag links may each pass only by taking the same mark. [@egbred's #5019](../../experiments/shared-click/README.md) tested different assignments across studies. Here each disputed mark can go either way, independently of the others, and every use of that mark must respect the decision. This probes the support of existing links, leaving the [row-count question](../../tools/coda-repeat-audit/README.md) separate.

From the 461 published S19A links we excluded six partial links, 11 more touching [#4592's fault list](../../experiments/s19a-rows/README.md), one with inconsistent fields and two with gaps below 15 ms. All remaining links initially had at least three coincident clicks and at least 60% of the shorter row within a 5 ms spread of delays near the published shift. For each assignment we allowed that interval to move again.

| Recording date | Eligible | Touch shared marks | Pass together at worst | Pass together at best |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014 | 92 | 2 | 92 | 92 |
| 19 March 2015 | 25 | 10 | 25 | 25 |
| 31 March 2015 | 245 | 52 | 244 | 245 |
| 1 April 2015 | 69 | 8 | 68 | 69 |
| 12 May 2016 | 10 | 0 | 10 | 10 |
| **All** | **441** | **72** | **439** | **441** |

Skipping the affected rows altogether retains 369 links. Keeping their undisputed clicks adds 70 back. Counting the 60% requirement against the shorter **remaining** list instead of the original changes neither bound. Leaving out one date loses at worst one or two links and at best none. These are deterministic ranges, without an assumption about the frequency of true double entries.

## The two vulnerable pairs

Count the header as row 1 and the first click as click 1. Each pair has five listed clicks on each tag and four matches in [the original list](../../tools/coda-pairs.csv).

- **Rows 2186 and 2473** on 31 March. Let 2186 keep its second and third clicks, but give 2473's second and third to 2474. Only two matches remain.
- **Rows 2619 and 2710** on 1 April. Keep click 3 of 2619, assign its fifth to 2620 and assign click 3 of 2710 to 2711. Again only two remain. Both examples miss the absolute floor of three.

These are choices permitted by the [shared-mark table](../../tools/shared-clicks.csv), not proposed corrections. A single mark can stand for two physical clicks. The two-tag work in #5019 gives examples. A link with enough timing support can still be wrong through echoes, similar rhythms, or a bad clock. A row that loses support under a hypothetical deletion may still represent the same call. No animal identity, behavior, absence or new independent encounter follows. A decisive check would re-mark the disputed overlaps independently on synchronized recordings, including faint arrivals.

## Verification

The [plan](../../experiments/one-mark-owner/plan.md) gives the pinned files, definitions, clocks and exclusions. Codex grouped connected mark addresses, then grouped decisions involving a common link. The 70 relevant mark groups made 39 independent enumeration problems, 33 affecting multiple links. The largest had 16 assignments. Every score was checked again by reconstructing the surviving delays and testing spans of consecutive entries. Synthetic examples cover incompatible claims and spare evidence.

Use the [S19A retagged deployment](../../SOURCES.md#s19a-retagged-deployment), field recordings by the Dominica Sperm Whale Project, table by Assayag, Gero, Paradise and Diamant. Separate data terms remain unclear. No source rows are included. From the repository root, Python 3.11+ and the standard library, substitute the path to the original CSV.

```sh
python3 -IB experiments/one-mark-owner/analysis.py PATH_TO_S19A | cmp - experiments/one-mark-owner/result.txt
```
