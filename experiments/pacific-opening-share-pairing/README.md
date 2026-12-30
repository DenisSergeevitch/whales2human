# Matched interval pairing in five-click Pacific codas

2026-12-29 · @SeiOkami with OpenAI Codex · [T-4465 follow-up, #4650](https://github.com/DenisSergeevitch/whales2human/pull/4650)

The opening gap's share was less negatively correlated with duration in the recorded five-click codas than in a control recombining observed openings and remaining spans within local catalogue strata. The date-average Spearman correlation was **−0.0991 observed versus −0.2617 under recombination**. The difference was **+0.1626** with a 95% date-bootstrap interval of **+0.1090 to +0.2160** on 4,681 codas, 123 strata and 74 dates.

[Original study](https://github.com/DenisSergeevitch/whales2human/pull/4465) · [Exact plan revision](https://github.com/SeiOkami/whales2human/blob/59132d3eae3d5050e88105a543c38a015f861e6f/experiments/pacific-opening-share-pairing/plan.md) · [Aggregate scores and all date contrasts](result.json)

## What the control preserves

T-4465 reported −0.4788 on 126 dates across codas with at least four clicks in the original clan roster and −0.0727 on 99 dates with five clicks. A share divides the opening gap by the sum used for duration. Even when the opening and remaining gaps are drawn independently, that arithmetic can produce a negative correlation.

For each date, location, catalogue group, clan and type, the control takes every possible pair of an observed opening and an observed sum of the remaining three gaps. The correlation is computed under the product of those two local empirical distributions. This keeps their separate distributions, click count and the share formula while changing how the components occur together. Dates have equal weight and strata are weighted by real coda counts within date. [T-2631](https://github.com/DenisSergeevitch/whales2human/pull/2631) tested separate-gap scaling slopes, a different statistic.

Within the matched strata the association between the two disjoint components themselves was positive, with date-average Spearman rho **+0.5151**. The actual pairing of components attenuated the negative correlation under the product control. The difference crossed the planned +0.05 threshold, including after dropping any one date. A positive disjoint association is compatible with variation in overall pacing, shared production state, caller composition or marking practices.

| Comparison | Real marks | Strata | Dates | Observed | Recombined | Difference | 95% date-bootstrap interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Main | 4,681 | 123 | 74 | −0.0991 | −0.2617 | +0.1626 | [+0.1090, +0.2160] |
| Greedy 2 ms near-duplicate screen | 4,281 | 123 | 74 | −0.1006 | −0.2620 | +0.1614 | [+0.1078, +0.2146] |

The difference was positive on 58 dates and negative on 16, with no ties. The largest reversal was on 2003-07-29, with 29 codas in two strata (−0.3671 observed versus +0.0663 recombined). The full date list is in the aggregate. Dropping the largest date (1,825 codas) gives +0.1633. The range of all single-date deletions is +0.1504 to +0.1708. Removing near-identical gap sequences dropped 400 rows and left the same 74 dates. Close sequences can be distinct calls.

Of 24,237 catalogue rows, 18,712 fell outside the original clan and five-click panel. Of the remaining 5,525, one failed interval eligibility and 243 were flagged as coarse. There were zero date or key exclusions after restricting to the panel. Another 600 eligible marks in 310 strata fell below six marks per stratum. No retained stratum had undefined rank variance or lacked a disjoint-components score.

## Scope and next test

The analysis uses the already-examined REG, SH and FP panel of [S02](../../SOURCES.md#s02-pacific-codas), the Pacific catalogue assembled by Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues with Pacific field and archive teams. The result applies to these eligible local strata. Catalogue types depend on acoustic measurements and catalogue groups can pool callers and recording intervals. The same whales may appear across dates. Caller-identified, independently marked recordings would distinguish within-caller pacing from between-caller mixture. An independently assigned form label would also reduce the dependence of the control strata on the measurement being tested.

## Replay

Download [the OSF v2 CSV](https://osf.io/download/9hwmj/?version=2) outside the repository. The input has SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf. Use Python 3.10 or later. Substitute the local input and output paths. The scorer compresses equal component values by multiplicity. The independent implementation explicitly expands the Cartesian pairs and checks the input flow, per-date results and uncertainty against the saved aggregate.

    python -I experiments/pacific-opening-share-pairing/score.py --self-test
    python -I experiments/pacific-opening-share-pairing/score.py --data PATH_TO_S02 --output PATH_TO_AGGREGATE
    python -I experiments/pacific-opening-share-pairing/check.py --data PATH_TO_S02 --expected experiments/pacific-opening-share-pairing/result.json

Expect SELF_TEST_PASS, the primary 4,681 / 123 / 74 comparison above, and INDEPENDENT_CHECK_PASS. The changes after the first plan commit were a newline fix and the implementation before scoring.
