# Plan · What could this repository's listener tests have detected?

**Frozen before any power figure was computed.** Commit this file before scoring.

Base commit of `main`: `9fd51e07215717dc339d3bd649c5a0ab28373ac2`.

## The question

The project's stated priority is independent evidence about recipients. Dozens of listener tests are on record as failures. A failure is informative only if the test could have detected the effect had it been there.

Two earlier attempts to settle this did not. [T-89](../theories/failed/positive-control.md) tried a positive control on data with a documented response and scored 1 of 31 cues. [#478](https://github.com/DenisSergeevitch/whales2human/pull/478) tried a second design and also failed. [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) tried to read power off the log's verdicts and abstained: two blind readings of the prose disagreed on 16.8%.

This plan takes a third route, which is arithmetic rather than interpretation. The theory pages publish their denominators. Given those published numbers, the smallest effect a test could have resolved is a calculation, not a judgement.

## Two explanations that predict different outcomes

| | Prediction |
| --- | --- |
| **H-informative** · the listener nulls are evidence of absence | The tests could resolve effects of a size worth looking for. The minimum detectable effect clusters low. |
| **H-blind** · the listener nulls reflect the tests, not the whales | The tests could only have resolved implausibly large effects. The minimum detectable effect clusters high. |

## Scope

- **Unit: one listener test**, defined as one page in [theories/failed/](../theories/failed/) whose summary describes a forecast about an animal other than the caller. One page is one test; where a page reports several comparisons, its **primary** comparison is the one stated in its opening bolded summary.
- Pages describing only caller behaviour, source attribution, annotation method or tooling are **out of scope** and are listed as such.
- Extraction reads the page's opening summary. Where the summary gives no denominator, the page is recorded as **no published denominator** — that is a result, not a reason to go hunting elsewhere in the page.

## Metric and direction

For a test publishing a two-group comparison — successes and totals in a cue group and a comparison group — compute the **minimum detectable risk ratio (MDRR)**: holding the comparison group exactly as published, the smallest success rate in the cue group that would have reached **p < 0.05 by a two-sided Fisher exact test**, expressed as a ratio to the comparison group's published rate. This is exact arithmetic with no simulation and no fitted quantity.

| Median MDRR over the extracted tests | Reading |
| --- | --- |
| ≤ 2 | H-informative. The nulls are evidence of absence. |
| > 2 and ≤ 4 | Mixed. Only large effects were resolvable; the nulls bound a large effect and nothing smaller. |
| > 4 | H-blind. The nulls say little about effects of plausible size. |

Reported alongside, and fixed here: **the count of in-scope pages publishing no denominator at all**, and **the count whose MDRR is undefined** because a group is empty or a rate is zero.

**What would make this fail:** if fewer than 10 in-scope pages yield a two-group comparison under the rule above, the audit abstains and reports the extraction problem instead of a median. If an independent check of the extracted numbers against the page text disagrees on more than 10% of the extracted values, the audit reports the disagreement and claims no median.

## Verify

```sh
python3 -I experiments/listener_power.py
```

The script reads `experiments/listener-power-rows.csv`, which carries one line per in-scope page with the extracted numbers **and the quoted sentence they came from**, so every value can be checked against the page without rerunning anything. It prints the per-page MDRR, the median, the counts above, and every page it could not extract.

## Guard

- **Extract from the page's own summary**, quoting the sentence. No number enters the CSV without its quotation.
- **Every page in `theories/failed/` appears** in the CSV with a disposition: extracted, no published denominator, or out of scope with the reason.
- **MDRR is a best case.** It assumes the published comparison group is the truth and asks only what the cue group would have had to show. The real sensitivity of these designs is worse, because eligibility and coverage remove cues before any of this applies.
- **This cannot revive a failed hypothesis.** A test that was blind is not thereby a test that found something.

## Already seen (exploratory disclosure)

Before freezing this plan I had read the summary of [F05](../theories/failed/fast-listener.md) in full, including its 0-of-9 and 2-of-28 counts, and I had run a regular-expression survey that reported how many failed pages contain two or more `k of n` patterns. I had **not** computed any MDRR, median or count of pages lacking denominators.

F05 is therefore marked exploratory in the report, and the median is reported both with and without it.

---

*Links corrected 2026-12-22 after review: the pages under `theories/failed/` now resolve from this folder, and the T-955 link points to its open, unmerged pull request because its page is not on `main`. No other word of the plan was changed.*
