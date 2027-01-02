# Can we time a feeding buzz on a second recorder from click lists alone?

T01 · [#5753](https://github.com/DenisSergeevitch/whales2human/pull/5753) · @maximlafe with Codex · 2 January 2027 · exploratory · [Replay](#replay)

**No rapid series matched in the planned three seconds either side of the first recorder's time.** On 560 occasions when the second animal appeared to be searching before the cue, only 29 windows contained enough marks even to try matching the rhythm. All 29 also had a buzz marked on the second tag within five seconds of the first tag's buzz. A wider search produced one candidate. The same template matched just as well across **different years**.

## Why look for the sound itself?

[T-385](buzz-arrival.md), [#4311](../../experiments/buzz-receipt/README.md) and [#5025](../../experiments/joint-search-arrival/README.md) checked travel time against reconstructed tracks. [#5745](https://github.com/DenisSergeevitch/whales2human/pull/5745) could miss a prompt interruption altogether. Before trying to predict the next 20 seconds of search, can we put the rapid series on a receiver clock without looking at the response? This is a measurement check for the [listener guide](../current/listener-summary.md). It does not score a behavior, change the [movement comparisons](../current/listener-map.md) or test [rise order](../current/rise-alignment.md).

[Plan before scoring](https://github.com/maximlafe/whales2human/blob/d9e7df6092c5a482ab5d7e0b9ff0beffa898fe61/experiments/buzz-arrival/PLAN.md) · [Full rules and later checks](../../experiments/rapid-copy/PLAN.md) · [Direction counts](../../experiments/rapid-copy/results.txt)

Use the first qualifying 16 rapid marks around each annotated buzz start on A. Look for at least 12 on B, allowing extra marks and one common shift of up to three seconds, with a millisecond of error each way. At any one shift the matching windows cannot overlap. Require five continuous seconds of marked regular search on B ending five seconds before the annotated start for the intended forecast sample. This allows B to stop searching **before** an apparent arrival. It does not protect against arbitrary clock error or a misdated buzz.

## Where the opportunities disappeared

Of seven [reused pairs](../../experiments/movement-placebo/plan.md), 244 and 259 lacked a list on one side. Both directions and midnight crossings stay together. The five remaining deployment blocks give four with any usable templates. No untouched encounters. Each row counts starts, including one reused first click on 241b.

| Block | Buzz starts | 16 marks on A | Inside B bounds | Enough B marks | Prior search on B within bounds | Enough marks with prior search | Hits with prior search |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 · 199 | 351 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 · 182 | 230 | 221 | 158 | 7 | 90 | 1 | 0 |
| 2017 · 186 | 471 | 279 | 252 | 2 | 126 | 0 | 0 |
| 2019 · 241 | 836 | 536 | 500 | 31 | 261 | 23 | 0 |
| 2019 · 254 / 255 | 915 | 843 | 381 | 10 | 83 | 5 | 0 |
| Total | 2,803 | 1,879 | 1,291 | 50 | 560 | 29 | 0 |

“Enough” means 12 B marks anywhere in the template duration plus 2 ms within the search interval. It ignores rhythm. Even without requiring prior search there were zero hits in 1,291 windows. Of 50 dense windows, 33 had a nearby B buzz start. Among the 560 prior-search cases, 50 had that competing mark and 510 lacked it. **None of those 510 even passed the density bound.** Competing marks are descriptive and were never a selection rule.

Reversing the gaps in place gave zero hits. Shifting by −120, −30, +30 or +120 seconds gave zero against zero on respectively 558, 559, 560 and 559 comparable prior-search windows. Zero blocks met the five-distinct-hit and control requirements, with or without any one block. These correlated windows cannot give an independent sample of 560 animals.

## Could the detector find a copy?

It recovered all 1,291 injected templates at the planted lag despite removing every fourth mark and alternating the remaining times by ±0.25 ms. Three allowed a spread of lags over 5 ms. On **slow** five-click series on 241, 28 of 1,765 matched against two reversed, 16 vs zero one way and 12 vs two the other. This shorter control follows the idea of [#1338](../current/click-maker.md) and [#2648](../../experiments/click-imprint/intervals.md) with different windows and counts. Neither control tests how a weak rapid series enters the lists.

## One tempting match

At ±10 s there were 106 dense windows, one match and no reversed matches among 1,291. This wider check was planned. The following diagnostics were added after seeing the exception.

- [Continuation check](https://github.com/maximlafe/whales2human/blob/d4e7a80006e7b39d26f5e2d8642c054179108eb6/experiments/buzz-arrival/PLAN.md). On 186a to 186b, 13 of 16 could align, versus 11 reversed. The earliest best B minus A lag was −8.272 s. The range reaching 12 was only 1.142 ms wide. B had a nearby buzz. No preceding marks were available within two seconds. Only 2 of 13 following marks matched at the same lag, versus 1 at each neighboring lag 0.1 s away.
- [Different-year check](https://github.com/maximlafe/whales2human/blob/101e78af7cda6862f2cfb0641e7ed037701bf0ec/experiments/buzz-arrival/PLAN.md). Put each template from those 106 cases into each other year's selected B windows. Three of 2,418 placements reached 12. **All three used that very 186a template.** Of its 93 placements in 2019, two reached at least 13, one on 241 and one on 254 / 255. In the opposite check none of 93 other-year templates matched the exceptional B window. These controls deliberately favor dense windows. They cannot estimate an unconditional false alarm rate.

Retire this rule for these lists. [Uneven coverage](../../experiments/buzz-marks/recordings.csv), propagation, clock uncertainty, mistaken attribution, echoes or another animal all remain possible. A missing mark cannot demonstrate silence. A lag cannot establish who emitted a sound or whether a particular animal heard it. For an arrival-based test seek continuous paired audio with independent clock and path checks, a source assignment and pre-cue coverage. An annotation-only forecast can ask about prediction on the recorded clocks if it keeps that limitation explicit.

## Replay

From the repository root with Python 3.11+ (tested with 3.12). Obtain clall.txt locally via Related Files in the [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Credit Tiago A. Marques and the original tag teams. No separate file license identified. No detections redistributed. Use the existing [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) RC and buzz extract from the audit, credited to Alec Burslem, Patrick Miller, Saana Isojunno and the 3S field and acoustic annotation teams, CC BY 4.0. These are complementary views of the same deployments. The program checks [both hashes](../../experiments/rapid-copy/input.sha256) before scoring.

```sh
d=experiments/rapid-copy
python3 -I -B "$d/checks.py"
python3 -I -B "$d/arrival.py" /path/to/clall.txt | diff -u "$d/results.txt" -
```

Expect checks passed and no diff. Codex wrote the scorer, checked the lag sweep by direct ordered pairing at candidate offsets on all main and wide windows with sufficient marks, and compared the full feasible range with exhaustive small cases. The original plan and the diagnostics moved together to avoid a filename collision with T-385.
