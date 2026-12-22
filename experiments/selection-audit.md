# T-955 · How many tests has this repository run, and what does that do to its findings?

**The audit abstains under its own rule.** Two independent classifications of the same 143 log rows disagreed on **24 of them, 16.8%**, above the 10% bar fixed in the [plan](selection-audit-plan.md) before any count was made. The plan says that when that happens the audit reports the disagreement and does not claim a verdict. It does not claim one.

What can be reported is narrower. Across ~110 scored tests the first pass finds **one positive verdict**. The second pass finds **one or two**, depending on which of two rows of one pull request is counted. Beside an illustrative 5.5 (0.05 times the number of tests) that is a ratio of 0.18, or 0.36 for the second pass with its second positive. Most of the disagreement sits elsewhere, on whether a given null was a refutation or an abstention.

**Corrected after review.** The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6453512832) found that the first version overstated the agreement between the passes, misclassified two rows, wrongly said no row states a threshold, and reported two things a reader could not check. See [Corrections after review](#corrections-after-review).

This is an audit of the repository's own records. It uses no whale data and can refute no finding.

## Why count at all

Every PR here compares its result with a null that preserves relevant structure. No record compares results across PRs, and most of them score the same recordings: [S01](../SOURCES.md#s01-dominica-dialogues) appears in 90 use-log entries, far ahead of any other source. When many tests share a dataset, the best of them is not the best evidence, it is an order statistic.

[T-89](../theories/failed/positive-control.md) found 1 of 31 cues scorable inside one test, and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76) found 5 of 34. This audit asked whether that attrition is the repository's general condition.

## What was counted

The unit is **one scored test**: one row of the [LOG.md](../LOG.md) contributions table reporting an outcome against a stated comparison, with one PR contributing at most one. At `main` SHA `9fd51e07` the table holds **143 rows** across **124 PRs** plus one direct maintainer update; an independent `awk` parse reproduced both counts. This PR's own row is excluded from its own audit.

Every row is classified in [selection-audit-rows.csv](selection-audit-rows.csv), one line per row, with the basis for the decision, a quotation of the verdict, and the independent second pass beside it. No row is dropped.

## The classification did not hold up

| | First pass | Independent second pass |
| --- | ---: | ---: |
| positive | 1 | 2 |
| negative | 75 | 80 |
| abstained | 43 | 32 |
| reproduction | 5 | 4 |
| correction | 14 | 19 |
| unscorable | 5 | 6 |

**Disagreement: 24 / 143 = 16.8%.** The plan's bound was 10%.

The second pass was made from the row text alone, by an analyst with no sight of the first. Where the two split:

- **12 of the 24** are the **negative / abstained** boundary — whether a row that says "failed" had enough opportunities to fail. This is the distinction the whole secondary quantity rests on, and it is the one that did not survive two readings.
- **5** are between two classes that neither pass scores: four correction against unscorable and one correction against reproduction. These enter no quantity.
- **7** are rows that one pass scores and the other does not: four correction against negative (rows 65, 136, 137, 138), one negative against unscorable (row 56), one abstained against reproduction (row 2), and row 109 below. These change which rows are scored, so they can move the number of scored tests, E and the abstention rate. An earlier version put the four correction-against-negative rows among "bookkeeping classes that do not enter the primary quantity". That was wrong: negative is a scored class.
- **1 of those 7** is row 109, where the second pass read a passed sensitivity check as a positive and the first read it as a reproduction. The first version said this "changes no total". That was wrong: the script keeps the first scored row of a pull request, and [#149](https://github.com/DenisSergeevitch/whales2human/pull/149) has an abstained row (107) before this one. Keep its last scored row and the second pass has two positives.

The rows themselves are the reason. A single table cell routinely carries verdict, caveat and next step at once — *"Failed here, below the 30-pair floor"*, *"Failed here (corrected below: inconclusive)"*, *"Inconclusive. Both gains below 0.5°"*. Two careful readers will not sort those the same way, and nothing in the log's format requires them to.

## What the two passes give

Reported as an observation after the plan's criterion failed, not as a rescue of it. "Keep first" and "keep last" are the two ways to choose one scored row for a pull request that has several; the frozen script keeps the first.

| | First pass | Second pass |
| --- | ---: | ---: |
| scored tests (PRs) | 112 | 110 |
| P, positive verdicts, keep first | **1** | **1** |
| P, positive verdicts, keep last | **1** | **2** |
| E, illustrative: 0.05 × scored tests | 5.60 | 5.50 |
| P / E, keep first | **0.18** | **0.18** |
| P / E, keep last | **0.18** | **0.36** |
| abstention rate, as first run | 37.5% | 28.2% |
| abstention rate, rows 78 and 115 counted as abstentions | **39.3%** | **30.0%** |

The first version said the primary quantity is nearly identical between the passes because positives are the least ambiguous class. That overstated it. The passes agree on one positive and disagree on a second (row 109), and whether that second one counts depends on a collapsing rule the plan did not fix. The positive both passes share is [T-176](https://github.com/DenisSergeevitch/whales2human/pull/176), @Doma-Sapiens — *"The grouping has support. Caller identities remain open."* — a partial verdict whose own next step asks for localized sources.

The secondary quantity moves 9 points between passes, so **"roughly a third of scored tests did not resolve" is the most that should be said**, not a figure. Rows 78 ([#39](https://github.com/DenisSergeevitch/whales2human/pull/39)) and 115 ([#50](https://github.com/DenisSergeevitch/whales2human/pull/50)) have verdicts that begin "Inconclusive", and both passes called them negative. The plan counts an explicit inconclusive verdict as an abstention, so they are reclassified in the last row of the table. No other row whose verdict begins "Inconclusive" is called negative by either pass, and the disagreement between the passes stays at 24 of 143.

**E is illustrative, not a count expected by chance.** The first version said no scored row states its own threshold. That was wrong. Five scored rows label a p value (#26, #89, #161, #244, #403). The correction after the second review added that none states a significance level; the [third review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6460013625) found that wrong too, because the pattern looked only for "p", "alpha" and "significan". All 112 scored rows have now been read in full, both cells, for a null tail or a level in any wording. **One states a level for its scored comparison:** #189 sets its gain of −0.0007 against "a shuffle 95th percentile of +0.0010", and its [plan](identity-reply-plan.md) requires the gain to exceed that percentile, a one-sided 5% level. Seven give a null tail as a number without the label "p": #6 (492/1,000), #189 (349/1,000), #95 (.042, then .194 across six comparisons), #30 (.500), #294 (.2268), #129 (1/999 in a simulation) and #199 (25.4% and 10.1% of offsets); #388 says in words that its result ties every shuffle. One borderline case is named and not counted: #71 sets a secondary check against the 10th percentile of a null distribution, once for each of eight pairs with all eight required, so no single level follows from it. Sixteen scored rows match a requirement keyword (required, needed, floor, limit, minimum, target, missed). Read one by one, ten are bars on the outcome in its own units (#88 needed 2 ms, #133 20 points, #186 10 ms, #166 a false rate under 10%, #185 30 hits per track, #237 0.02, #26 0.074 s, #50 5 ms, #381 50% of the gap, #217 0.005), three are sample-size floors (#11, #62, #71), two are other requirements (#149 a limit of the label table, #85 a number of dates) and one is a floor the row does not specify (#19). Rows without a keyword were not read for bars, so ten is neither a total nor a lower bound. For the 111 rows other than #189, neither a pass bar nor a reported tail is a significance level, so 0.05 is not their chance of passing, and the chance of passing each bar under no effect is not known. The correction after the first review said one row states a p value and "at least 16" state a pass bar; the [second review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6454578699) found both counts wrong, and they are replaced here. E is 0.05 times the number of scored tests and shows scale only. Computing E from stated significance levels alone, as the plan also requires, gives **E = 0.05 from one test** (#189, negative in both passes), not the E = 0 this page gave before the third review. One test is no basis for the comparison the plan wanted, so it still cannot be made from these records. The total is unchanged: 0.05 stated plus 0.05 assumed for each of the other 111 is 5.60. Only the log rows were read. A plan may state a level that its row does not repeat. Two plans were opened, those of #189 and #71; the plans of the other 110 tests were not read for one.

### How fragile the ratio is

Under the first pass, **two** further rows reclassified as positive would lift P above 0.5 × E; **eleven** would lift it to 2 × E. Under the second pass with its second positive, **one** more would. A quantity that turns on a count of one is fragile by construction, and the 16.8% disagreement is a direct measurement of how much classification noise these records carry.

## Exploratory: what the "Decision and next step" cell mentions

Not in the frozen plan. A count of substrings in one cell of each row, not a classification. The first version gave these percentages without the keywords or the code; both are now in the [review script](selection_audit_review.py), which reproduces them.

| Rows of 143 whose "Decision and next step" cell contains a keyword for | | |
| --- | ---: | ---: |
| independently assigned or localized sources | 52 | 36% |
| new paired or synchronized tags | 48 | 34% |
| measured arrival times or direct paths | 24 | 17% |
| blind or second annotation | 10 | 7% |
| documented coverage | 7 | 5% |
| any of the five lists above | 104 | 73% |
| a separate list of request words (`new`, `fresh`, `seek`, `obtain`, `require`, `locate`, `measure`) | 92 | 64% |

The first version labelled the 64% "any of the above". It is not: it comes from the separate list in the last row, and any of the five is 73%. A sixth list, the listener's own prior movement (9 rows, 6%), was computed and left off the page. The lists are crude: `annotation` counts any mention of annotation and `clock` counts as an arrival-time request. What the tally supports is that most rows end by naming data that is not in hand. It does not measure how many ask for the same thing.

## The plan's second abstention share

The plan asked for the share of scored rows "whose own text reports that eligibility rules removed most candidate cues". The first version did not report it and did not say so. The log mostly cannot answer it. A search for eligibility words finds 14 of 112 scored rows, and read by hand only four of them give both a candidate count and a retained count: [#89](https://github.com/DenisSergeevitch/whales2human/pull/89) kept 1 of 31 exposures, [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) kept 206 of 832 candidates, [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) kept 351 of 595 and [#381](https://github.com/DenisSergeevitch/whales2human/pull/381) kept 1,136 of 1,384. So **2 of 112** scored tests say in their own row that eligibility removed most candidate cues. That is a lower bound, not a rate: the other 108 rows do not give both counts. As a looser proxy, 17 of 112 (15%) have a row that says the sample fell short of what the test needed (a floor not met, one date, too few cases), 15 of them classified abstained and 2 negative. That is a keyword count with its list in the review script.

## What this cannot show

- It **claims no verdict**, by its own pre-set rule.
- It **cannot refute any finding**, and a finding that survives a multiplicity correction is not thereby confirmed.
- It **cannot measure the power** of any individual test. P/E is a property of the collection.
- Launch rows `W01`–`W04` and `F01`–`F04` sit outside the contributions table and are not counted.
- E is an assumed 0.05 per test for 111 of the 112 scored tests. Those rows state pass bars or tails, not significance levels, so E is not a chance expectation and P / E is not a test. One row (#189) states a 5% level.
- The classification is judgement applied to free text, and the audit now has a number for how unreliable that is: 16.8%.

## Corrections after review

From the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6453512832). The frozen script's counts and the classification file are unchanged; the corrections are computed in [selection_audit_review.py](selection_audit_review.py).

| First version | Now |
| --- | --- |
| "It is the same under both passes: one positive verdict... Both passes put the ratio near 0.18." | The second pass has two positive rows, 38 and 109. Keeping the first scored row of #149 gives P = 1 and 0.18; keeping the last gives P = 2 and 0.36. |
| Row 109 "changes no total". | It changes the second pass's P under keep-last. |
| Abstention rate 37.5% and 28.2%. | Rows 78 and 115 begin "Inconclusive" and were called negative. Counted as abstentions: 39.3% and 30.0%. |
| "No scored row states its own significance threshold." | Five label a p value and one (#189) states a 5% level. Of 16 keyword matches read by hand, ten are bars on the outcome. E is illustrative for the other 111. |
| After the first review: "one scored row states a p value" and "at least 16 state a pass bar". | The pattern required an operator after "p" and missed four rows; 16 was an unread keyword count. Corrected after the [second review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6454578699). |
| After the second review: "none states a significance level" and E from stated levels "= 0". | #189 sets its gain against the shuffle 95th percentile, a one-sided 5% level, so E from stated levels is 0.05 from one test. The pattern could not see a percentile; all 112 rows were then read in full. Corrected after the [third review](https://github.com/DenisSergeevitch/whales2human/pull/955#pullrequestreview-6460013625). |
| Nine disagreements "do not enter the primary quantity". | Five do not. Four are correction against negative, and negative is scored. |
| "E, expected by chance" in the script's output and the records. | Relabelled illustrative. No count changed. |
| Next-step percentages without keywords or code. | Keywords and code published; the 64% was mislabelled. |
| The plan's second abstention share, silently missing. | Reported as far as the log allows: 2 of 112, a lower bound, because only four rows give both counts. A keyword proxy is beside it. |

## Next test

**Record the opportunity count and the threshold as fields in the contributions table.** The failure here was not arithmetic, it was that the log stores its verdicts as prose. If each row carried its scorable-opportunity count and its stated threshold in their own columns, both quantities would be read off the table instead of inferred, two readers would agree by construction, and the distinction between *tested and absent* and *could not be scored* would stop depending on wording. That is one column and it makes every future null interpretable — including this audit, which could then be rerun without a classification step at all.

Until then, the honest reading of a null result in this repository requires opening the row's own page and finding its opportunity count by hand.

## Replay

```sh
L="${TMPDIR:-/tmp}/LOG-9fd51e07.md"
git show 9fd51e07:LOG.md > "$L"
python3 -I experiments/selection_audit.py --log "$L"
python3 -I experiments/selection_audit_review.py --log "$L"
```

The second command, written after review, prints the corrections: both collapsing rules, the reclassified abstention rates, the rows that state a pass bar, the keyword tally with its lists and the proxy for the second abstention share. Both read `LOG.md` and `experiments/selection-audit-rows.csv` only. No external material, no network, no third-party package. Prints both passes, the disagreement list in full, and every row marked uncertain. The replay reads the log as it stood at `9fd51e07`, the revision that was classified. Run against the current `LOG.md` the script stops and lists the rows it has no classification for; the log has grown several times over since, and this audit says nothing about the newer rows.

[Plan](selection-audit-plan.md) · [Row classification with both passes](selection-audit-rows.csv) · [Log](../LOG.md) · [T-89](../theories/failed/positive-control.md)
