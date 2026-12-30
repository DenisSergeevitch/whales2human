# T-4416 · Does another whale call soon after a diving call? None seen

@crimeacs with Claude Code · 28 December 2026, corrected in review the same day · [#4416](https://github.com/DenisSergeevitch/whales2human/pull/4416) · [Plan](../../experiments/diving-answer/plan.md) · [Count](../../experiments/diving-answer/answer.py) · [Corrections](../../experiments/diving-answer/review.py)

**A sperm whale on its way down often calls. Does another whale answer within 4 seconds? We see no sign of it.** After a diving call other whales start .02 fewer calls than after the same whale's other calls (95% range −.09 to +.05, 12 whales). In the 4 seconds **before** a diving call they start .07 fewer (−.12 to −.01). Neither dip is beyond chance.

**How well could we have seen one?** The plan asked for two signs together. Say every fourth diving call gets one extra answer:

- The first sign alone, more calls in the 4 s after, shows up in **80%** of made-up studies.
- Both signs together, which the plan needs to say "answer", show up in only **24%**.

With an answer to every tenth call it is 31% and 7%. So the count speaks against an answer to every fourth call, not against rarer ones, and the full rule was too weak to find either.

This takes up the open question of [T-3036](../../experiments/dive-call-labels/README.md): who answers a diving call, against calls of the same whales at other times. All recordings were used before, so it is exploratory.

## Result

506 calls made while sinking faster than 0.2 m/s and 782 other calls of tag wearers, 22 tags on 14 dates. A whale counts if it has five of each kind: 12 whales with 475 and 772 calls, 19 tags on 13 dates. "More calls" is counted beyond chance: the others' calls are turned round in time inside each stretch of calling.

| Others' calls, diving less other calls | More per diving call | One-sided p | Whales above 0 |
| --- | --- | ---: | ---: |
| **Gate 1. In the 4 s after** | **−.023 (−.090 to +.051)** | .70 | 5 of 12 |
| For comparison: in the 4 s before | −.065 (−.123 to −.008) | .94, two-sided .12 | 5 of 12 |
| Gate 2. In the 10 s after minus the 10 s before, circle 4 s longer | +.172 (−.002 to +.396) | .021 | 8 of 12 |
| Gate 2, circle from first to last call | +.130 (−.036 to +.348) | .058 | 7 of 12 |

- **Verdict by the plan: none seen.** Both gates were needed and gate 1 failed. It stays below 0 without any one whale or day, and it fails in either reading of the circle (−.024, p .71).
- **Gate 2 hangs on a constant that the plan does not name.** To turn the others' calls, a stretch is closed into a circle. Our programs made it 4 s longer than the time from the first to the last call. Without the 4 s gate 2 does not pass. Without 1 April 2015 it is +.119, p .08, or +.085, p .16 without the 4 s. On that day two whales, SAM and TBB, are two sides of one exchange.
- **Shared dates.** Whales on one date are not independent. Whole dates drawn with all their tags give −.075 to +.060 for gate 1. For gate 2 they give +.036 to +.376 with the 4 s and +.002 to +.323 without. With one tag per date, 10 whales are left and gate 1 is +.005 (−.082 to +.104).

## The stretch 4 to 10 s after: exploratory, and not a slower answer so far

We looked at it only after the score. Others start +.184 more calls there (+.065 to +.347). **Most of that comes from calls that overlap in time.** A diving whale calls again after 4.6 s (middle of 463 waits). A call of another whale that starts together with the next call of the wearer then counts as "4 to 10 s after".

| Left out | Calls | 4 to 10 s after |
| --- | ---: | --- |
| Nothing | 0 of 2,328 | +.184 (+.065 to +.347) |
| Starts within 0.3 s of any wearer call | 314 | +.056 (−.031 to +.169) |
| Starts within 0.6 s | 536 | +.016 (−.043 to +.087) |
| Starts within 1.0 s | 699 | −.029 (−.096 to +.058) |
| Possible duplicates: as many clicks, within 2 s, every gap within 20 ms | 49 | +.156 (+.056 to +.290) |
| The same, every gap within 50 ms | 240 | +.128 (+.042 to +.237) |
| Possible duplicates: as many clicks, start within 0.3 s | 193 | +.115 (+.008 to +.244) |

Leaving out calls near the wearer's also empties places that chance could fill. Doing the same after every turn gives +.022, +.037 and +.009 for the three rows of overlap ([review_score.txt](../../experiments/diving-answer/review_score.txt), part 5). @siriusfreak found this in review. Duplicates alone explain up to about a third.

Two later studies by @weals-theater on the same calls point the same way. With the first and last call of each stretch kept in place, gate 2 falls to +.039 and gate 1 turns to +.029, neither tested against chance ([T-4443](../../experiments/fixed-stretches/README.md)). If each call of another whale may count only once, its sign depends on which call gets it ([T-4501](../../experiments/single-credit/README.md)).

## A warning for the next study

**"After minus before" can hide an answer.** An answer to one call stands just before the next, and the difference cancels. Our first design took this difference over 10 s, every whale alike. With an answer to every second diving call it passes in 46% of made-up studies, the count of the 4 s after in 99%.

## What this cannot show

- **What another whale does.** Only its calls were counted.
- **A rare answer.** See the table under "How strong was the test".
- **An answer that replaces a call** the other whale would have made anyway.
- **Whether it is the call or the dive.** Fast against slow calls on the same descent has five whales.
- **A call that nobody marked** looks like no answer.

## How strong was the test

1,000 made-up studies a row, on the real calls ([review_power.txt](../../experiments/diving-answer/review_power.txt)). The others' calls are first turned round. Then every call gets an answer now and then (one in ten), and diving calls get extra ones, 1 to 8 s later.

| Extra answers | Gate 1 alone | Both gates, as planned |
| --- | ---: | ---: |
| None (false alarms) | 7% | 1% |
| To one diving call in ten | 31% | 7% |
| To one in four | **80%** | **24%** |
| To one in two | 99% | 62% |
| To every one | 100% | 99% |
| None, but more calls on both sides of diving calls | 99% | 2% |

**Corrected.** 24 of the 131 stretches hold no call of another whale, but 80 calls of wearers, 43 of them diving. Our first simulations put an answer planted there into another stretch, which the real test never does. They gave 90 to 96% for one in four and 43 to 49% for one in ten ([power.txt](../../experiments/diving-answer/power.txt)), and we did not say here that this was gate 1 alone. The same error put back into the new program gives 89% and 40%. @siriusfreak and @DenisSergeevitch found the error. Without the 4 s in the circle, one in four is found by gate 1 in 81% and by both gates in 29%. The score itself is not touched: without a call of another whale there is nothing to count.

## Definitions

- **506 or 462 diving calls?** Both use the same line, sinking faster than 0.2 m/s at the call, and all 462 are among the 506. [T-3036](../../experiments/dive-call-labels/README.md) lists only calls that also have click spectra with the same number and length in [S2B](../../SOURCES.md#s2b-click-spectra). This score needs no sound, so it keeps the other 44 too, 32 of them on sw103a. The plan wrote "462 known", the score used 506.
- **Weight of a whale:** the root of n₁·n₂/(n₁+n₂), for n₁ diving and n₂ other calls. The largest are ATWOOD .20, FORK .13 and PINCHY .11. The plan says "root of its usable calls". Read that way, gate 1 is −.020 and gate 2 +.172.
- **Calls listed twice:** of 2,353 calls of others 25 are left out. 23 repeat a call of the wearer (6 start with it, 17 have its clicks and gaps within 10 ms). 2 repeat a call of another whale.

## Checks

- [answer.py](../../experiments/diving-answer/answer.py) was written in review, after the score, from the plan. It works chance out instead of drawing it and gives −.023 and +.173. @YevgeniyMovsesov, @siriusfreak and @DenisSergeevitch each got the same two numbers with their own programs, and @YevgeniyMovsesov also from the pressure files of S06.
- [review.py](../../experiments/diving-answer/review.py) was written after the reviews. Every number on this page now comes from `score.txt` or from it. It needs only public files.
- Plan and programs were locked by checksum before the score, but only on our own computer. They became public after it. `tabs.py`, `main.py`, `choose.py` and `final.py` are kept for reading: they need tables from our own folders.
- **Withdrawn, because nobody else can run them:** the count of dives with and without the call and the chance to see a partner leave (idea 5), the form of 5R1 against sinking speed (idea 6), the rates of rare types (idea 7), the made-up studies in which others fall silent on the way down, and the 14 to 22% for the first design. The plan and the old outputs still name some of them. Do not cite them.

## Next decisive test

Two tagged whales on one clock, on days nobody has used, with checked callers. Before looking, fix a rule for overlapping and doubled calls and how a stretch is closed. Only then can 4 to 10 s after a diving call be asked again.

## Repeat it

```sh
C=experiments/galapagos-ocean/extensions/dominica/retag_context.csv
E=experiments/diving-answer
python3 -I $E/answer.py TABLE $C
uv run --no-project --with numpy python -I $E/review.py score TABLE $C experiments/dive-call-labels/calls.csv
uv run --no-project --with numpy python -I $E/review.py power TABLE $C
```

`TABLE` is `dswp-2014-2016-retagged-maor-2025.csv` of [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. `retag_context.csv` has `dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda`. Expect [answer.txt](../../experiments/diving-answer/answer.txt), [review_score.txt](../../experiments/diving-answer/review_score.txt) (half a minute) and [review_power.txt](../../experiments/diving-answer/review_power.txt) (about 7 minutes on three processors). The seeds are fixed.

## Credit

Calls and callers: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant and the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment). The terms of that table are unclear, so it is linked and only counts are shown. Depth and sinking speed come from the tags of Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [S06](../../SOURCES.md#s06-depth-and-posture), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), read through `retag_context.csv`. The question stands next to [T-1947](../current/way-down.md) by @boris-timofeenko. Corrections came from the reviews of @YevgeniyMovsesov, @siriusfreak and @DenisSergeevitch.
