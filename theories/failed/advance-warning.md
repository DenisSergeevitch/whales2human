# Does a long gap warn *before* the end?

[W01](../../discoveries/closing.md) predicts **at most two more marked clicks** in an eligible rapid coda. That can mean zero. We kept the rule unchanged and asked a narrower question: does it give advance notice, **one or two clicks before the last mark**, more often than just counting clicks? In the Dominica development data it did. In the main Pacific sample it did not beat either planned comparison. This does not overturn W01.

| Reused archive | Eligible codas / dates | Advance (1–2 left) | On last click | Too early (3+ left) | No forecast |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Dominica development, Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues) | 115 / 5 | 63 | 8 | 3 | 41 |
| [Main Pacific, Hersh et al. (S02)](../../SOURCES.md#s02-pacific-codas) | 354 / 56 | 73 | 195 | 17 | 69 |
| [Galápagos 2023, Beguš (S03)](../../SOURCES.md#s03-galapagos-codas), secondary | 18 / 8 | 2 | 8 | 3 | 5 |

We screened all source rows exactly once. S01: 3,840 original rows; 810 outside the development set, 2,832 shorter than nine clicks, 11 later duplicate tag views, 72 failing the opening screen. S02: 24,237 original, 22,168 short, 1,715 failed openings. S03: 687 original, 630 short, 39 failed openings. Counts of excluded rows are ordered and disjoint. The independent replay can write the outcome/reason of **every source row** locally, including all misses; source tables are not redistributed.

For example, on 1985-04-16, 17 Pacific codas qualified. Of seven alarms, two landed on the last click and five came too early. None gave one or two clicks' notice. Conversely, 36 of 57 eligible Dominica codas gave advance notice on 2015-03-02. The raw categories reconstruct the earlier [F03 table](one-click-left.md); they are **not** by themselves new evidence. W01 already compared its **inclusive zero-to-two target** against same-date peers at the same click number, similar elapsed time and similar opening pace; we do not claim to have invented position-matched controls. Our contribution is the two controls and their date-level comparison on *all* eligible codas, including abstentions.

## Same opportunities, two controls

The W01 signal is observed only when a click **ends** the first gap of ≥100 ms at click 9 or later, not when a silent interval first reaches 100 ms. The caller's annotated coda is the unit; no listener is identified.

1. **Counting, without hearing the current gap.** At each click position, fit the probability that W01 would first signal there among eligible calls that reached that click without a prior signal, using **other dates of that source only**. The resulting virtual listener uses just the initial eligibility and the number of clicks already heard. It may make one forecast or abstain; we compute its expected outcomes exactly. Its alarm rate need not match W01's on a new date.
2. **Moving the late gaps.** Fix the first eight gaps and hence the W01 opening and any click-nine signal. Within the rest of each coda, assign its existing number of long gaps uniformly to possible positions. Count the first long gap exactly over these assignments. This retains coda length, slowdown count and *every call's alarm/abstention status*. Unlike the live count policy, it uses final length and is **only a retrospective control**.

| Advance warnings per eligible coda, each date equally weighted | W01 | Count only | Move late gaps |
| --- | ---: | ---: | ---: |
| Dominica development (5 dates) | **49.45%** | 14.87% | 3.24% |
| Main Pacific (56 dates) | **19.58%** | 21.01% | 20.63% |
| Galápagos 2023 (8 dates; secondary) | **5.00%** | 25.87% | 15.42% |

On the five eligible Dominica dates W01 beat both controls every time. Fifty-seven of 115 eligible codas were recorded on one date. Removing any one evaluation date from the averaged scores leaves a gain of **32.0–36.7 percentage points** over counting and **43.1–49.4** over placement. On Pacific dates the corresponding ranges are **−3.24 to −0.33** and **−2.74 to −0.17** points. These are descriptive deletion ranges of already out-of-date predictions, **not confidence intervals**. Positive/tied/negative dates versus counting: 5/0/0 and 17/9/30, respectively. All nine Pacific dates with eligible codas but no W01 alarm are included. Only 62 Pacific codas on 26 dates can change their advance status under placement. On the other codas the expected advance indicator is fixed, for example when W01 fired at click nine.

Alarm frequency is not the whole reversal. In the main Pacific collection W01 signals in 80.5% of eligible codas vs 62.2% for counting. Among signals, *only* 25.6% of W01 alarms give advance notice vs 35.6% for counting and 30.9% for placement. In Dominica these fractions are 85.1%, 36.1% and 5.5%.

## Can simpler or more persistent rhythms explain it?

These additional stress tests were chosen **after** the primary results, not used to select the rule:

- Select one click number maximizing the same advance-warning yield on all *other* dates, weighting training dates equally. This feasible counter gives **15.00%** in Dominica and **32.22%** in the Pacific. Even selecting the single best count *on each test date after seeing the endings* reaches only 33.21% in Dominica (W01 wins all five dates). That is an upper bound only for count-only, one-alarm policies constant across codas within a date; it is not an achievable forecast or a bound on richer timing predictors.
- Rotating the post-nine sequence rather than shuffling individual gaps preserves neighboring gaps except at the wrap/cut. Equal-date advance yields are **8.99%** and **21.26%** for this control. Circular placement is also retrospective.
- Withhold a whole year from fitting the count policy. Giving dates equal weight inside each year, then years equal weight, W01 vs the counter is **44.14% vs 1.64%** across two Dominica years and **24.77% vs 24.67%** across 14 Pacific years. Thus even the *sign* of the small Pacific count contrast changes with weighting/training. We find **no stable extra advance warning**, not grounds to claim that Pacific codas generally warn less effectively than counting.
- An [explicitly secondary plan](../../experiments/advance-warning-extension.md) requested S03 after seeing S01/S02. Both Galápagos advance alarms occurred on 2023-02-15, the only date with advance alarms. The S02-trained count policy, not fitted on S03 at all, gives **24.86%** by date in S03. Its total is small and only three calls on two dates are informative for placement. S03's eight 2023 dates do not coincide with any S02 eligible date (1985–2014); S02 includes the same ocean and some Galápagos recordings. These data had previously been studied, so this is not a blind biological replication.

## What this cannot establish

The target is the **annotation**, not a verified acoustic stop. Consistent cutting, missed or overlapping clicks, coda-type composition and repeated animals within or across dates could create the difference. More microphones or more clicks are not more independent encounters. Recording date is a grouping proxy, not a counted individual encounter. Only five of the seven permitted development dates in S01 contributed eligible codas; none of the six later, previously scored dates was used. We keep W01's cross-tag duplicate filter (same length and nearly identical gap sequence), which uses the marked whole coda for retrospective cohort construction, not to predict the alarm. This analysis does not show that a whale heard, understood or acted on a warning.

The decisive next data would be continuous, independently and blindly annotated recordings across multiple encounters, with enough follow-up after the candidate end to recover missing continuations. Compare the same stopping rule against a count-only policy frozen in advance. [T03](../current/endings.md), [PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7) (waveform control) and [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107) concern that boundary; this test deliberately does **not** move it.

[Plan](../../experiments/advance-warning-plan.md) · [commands and input hashes](../../experiments/README.md#advance-warning-replay) · [date table and run journal](../../experiments/runs/2026-12-20-w01-advance-warning/)

Related work: [#184](https://github.com/DenisSergeevitch/whales2human/pull/184) retains the inclusive zero-to-two outcome and stratifies by eventual coda length. [#154](https://github.com/DenisSergeevitch/whales2human/pull/154) already implies 41/129 strict positive Pacific leads versus about 90.83 expected among retrospectively matched peers. The additional comparison here uses all eligible codas and online policies fitted on other dates.
