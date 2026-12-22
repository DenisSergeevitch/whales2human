# Plan · How many listener opportunities does S01 actually contain?

**Frozen before any count was computed.** Base commit of `main`: `9fd51e07215717dc339d3bd649c5a0ab28373ac2`. Input: [S01](../SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, verified against [inputs.sha256](inputs.sha256).

## The question

[T-89](../theories/failed/positive-control.md) found 1 of 31 cues scorable inside one listener test. [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) could not read sensitivity off the log. [#970](https://github.com/DenisSergeevitch/whales2human/pull/970) measured four listener nulls at 1.3×–1.9× but could assess only six of 49 pages.

All three asked about *tests*. This asks about the *recordings*: before any design, how many listener opportunities does the project's main dataset contain at all? If the answer is small, no design can rescue it, and the right next move is data rather than another hypothesis.

Scope is deliberately narrow: **vocal responses only.** S01 records codas, not movement. A whale's depth and heading need [S06](../SOURCES.md#s06-depth-and-posture); nothing here speaks to those.

## Definitions, fixed here

A **listener opportunity** is a coda by local role A, at onset `t`, inside one `REC`, such that:

1. another local role **B ≠ A** is present in the same `REC`;
2. B has at least **m prior codas** that ended before `t`, so B's own pace before the cue is observable;
3. the `REC` continues for at least **H seconds** after `t`, so a non-response is observed rather than censored;
4. B is **not already calling** at `t` — any B coda that started before `t` is excluded, whether or not it was still running.

The **outcome** is whether B starts a coda in `(t, t + H]`.

Primary settings: **m = 2, H = 10 s**. The census is reported over m ∈ {1, 2, 3} and H ∈ {5, 10, 20} s so the reader can see how fast opportunities vanish with strictness, which is the quantity [T-89](../theories/failed/positive-control.md) identified as the killer.

**Unit of comparison is the recording date**, not the coda and not the `REC`. A role number is local to a deployment, so roles are never matched across `REC`s. Counts are reported per date, and the dominant date is reported separately.

## Metric and direction

Primary: **N, the number of listener opportunities**, per date and in total, on the seven development dates. Reported separately for all 13 dates.

Secondary, a best case: the **minimum detectable risk ratio** reachable at that N, by the same method as [#970](https://github.com/DenisSergeevitch/whales2human/pull/970) — holding a comparison group of equal size at the baseline rate, the smallest cue-group rate reaching p < 0.05 by two-sided Fisher exact. The baseline rate is B's start rate in all non-overlapping H-windows of that `REC` in which no other role began a coda during the preceding H seconds.

| Reading | Fixed in advance |
| --- | --- |
| **Data-capable** | At least three development dates each reach MDRR ≤ 1.5. S01 can support a listener test; the shortage is of designs, not recordings. |
| **Pooling-only** | MDRR ≤ 1.5 is reached only by pooling dates. Possible, but it collides with this project's own date-splitting rule. |
| **Data-limited** | MDRR stays above 2 even pooled. S01 cannot settle the listener question for vocal responses, and more recordings are the binding constraint. |

**What would make this fail:** if fewer than three dates supply any opportunity at the primary settings, the census reports that and claims no MDRR. If the single largest date supplies more than 80% of all opportunities, the pooled MDRR is reported but **no pooled reading is claimed**, because one encounter would be carrying it.

## Guard

- **A response already in progress is not a response** (rule 4 above). Excluded counts are reported.
- **Censoring is counted, not dropped.** Opportunities lost to the end of a `REC` are reported separately from those lost to eligibility.
- **An opportunity is not audibility.** S01 shows that a recorder captured both voices. It does not show that B heard A, and nothing here establishes arrival times or direct paths. Every number is therefore an **upper bound** on real listener opportunities.
- **Annotation is partial.** An interval with no annotated coda is not silence. The outcome "B did not start" means "no B coda is annotated", and the census says so wherever it reports a rate.
- **No forecast is fitted and no hypothesis is scored.** This counts what exists.

## Verify

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/listener_ceiling.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

The script checks the input's SHA-256 before reading, prints the census per date and per setting, the exclusion tally, the baseline rates and the MDRR, and writes nothing. Source data stays outside the checkout.

## Already seen (exploratory disclosure)

Before freezing this plan I had inspected the file's **structure only**: its column names, that it holds 3,839 codas in 219 `REC`s across 22 deployments, that 131 `REC`s contain two or more local roles, the distribution of role numbers, and one printed `REC` showing eight consecutive codas by role 1. I had computed **no opportunity count, no baseline rate and no MDRR**.

---

*Links corrected 2026-12-22 after review: links to `SOURCES.md` and `theories/failed/` now resolve from this folder, and the T-955 and T-970 links point to their open, unmerged pull requests because those pages are not on `main`. No other word of the plan was changed.*
