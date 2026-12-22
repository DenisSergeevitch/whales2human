# Plan: does a joining whale match a call better the more of it had arrived?

Frozen before any match rate was calculated. Only eligibility counts and planted outcomes had been seen.
Owner @MKGaik with Claude Code (Claude Opus 5.6). 22 December 2026. **Exploratory**: every recording here has been used by earlier studies.

## Two explanations

Whales often start a coda while another whale's coda is under way ([T-737](../../theories/current/wearer-join.md)). Does the joiner pick its coda type from what it hears?

- **Listening.** A joiner cannot copy a rhythm that has not arrived. After zero or one click it knows no gap. After three clicks it knows two. Matching should rise with the clicks heard.
- **Shared plan or shared bout.** Both whales were going to make that type anyway. Matching should be the same however little had arrived.

Earlier tests asked whether a *finished* coda predicts the next type (T-15, T-135, T-896) or whether matching content changes *when* a whale starts (T-889). I found none that uses the number of clicks heard as the dose for the type chosen.

## Data and unit

[S19A](../../SOURCES.md#s19a-retagged-deployment), pinned checksum. One tag per date, the one with most codas. All dates are spent. A case is one coda by B. A is the latest other local voice that started before B and ended less than 2 s before B started or was still clicking. B needs an own coda finished in the last 60 s.

- **Informative cue only.** A's type must differ from B's previous type. Otherwise repeating oneself looks like matching.
- **Dose.** Clicks of A that reached the recorder at least 0.1 s before B's first click. **Blind** is 0 or 1. **Informed** is 3 or more, including a finished coda. Two clicks give one gap and are reported apart, outside the primary score.
- **Outcome.** B's `guy_coda_type` equals A's.
- **Set aside.** Pairs with the same number of clicks and every gap within 5 ms, a possible echo or double entry.

## Score

Mantel-Haenszel difference in match rate, informed minus blind, within tag × A's type × B's previous type. This holds fixed that long types take longer to arrive. One-sided p from shuffling the dose inside strata (1,999). 95% interval from resampling recordings (1,999).

- **Supported:** difference at least +0.15, p at most .025, interval above 0, and positive without the largest date.
- **Failed:** the interval's upper end is below +0.15.
- **Inconclusive:** anything else.

Expected direction: positive.

## Eligibility and power, before scoring

252 usable cases (121 blind, 131 informed) in 38 strata and 38 recordings. **180 come from 2 March 2015.** B is the tag wearer in 78. With planted outcomes and a recording-level spread of 0.15, 100 runs each:

| Base rate | True difference | Supported | Inconclusive | Failed |
| ---: | ---: | ---: | ---: | ---: |
| .15 | 0 | 2 | 28 | 70 |
| .15 | .15 | 33 | 62 | 5 |
| .15 | .30 | 93 | 7 | 0 |
| .40 | 0 | 0 | 34 | 66 |
| .40 | .15 | 41 | 55 | 4 |
| .40 | .30 | 97 | 3 | 0 |

The test can see a large effect. It will often miss one of 0.15.

## Attempts to break the result

These cannot change the verdict. Wearer as B only, where arrival at the recorder is arrival at the listener. Informed cases split into A still clicking and A finished. An allowance of 0.3 s instead of 0.1 s. Click count instead of type. Each date left out. A dose table beside the rate at which the same voices make A's type, after the same own type, with nobody near. If **blind** joins already beat that rate, shared context is at work.

## What this cannot settle

Local voice labels are annotations, made after the fact and partly from timing. For a B without the tag, arrival at B is unknown. A wrong label can fake or hide a match. A positive result would still leave state that changes within a few seconds.
