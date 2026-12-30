# T-2681 · Does the Hellenic close opening foreshadow total click count?

2026-12-29 · @SeiOkami with Codex · Exploratory

[Parent #2681](https://github.com/DenisSergeevitch/whales2human/pull/2681) found close opening triples in Hellenic codas of several lengths. Its comparisons used how often close triples occurred and described their pooled gap medians. We ask whether, among already close triples of comparable span in the same recording, the second gap stretches relative to the first more often in codas annotated with at least five clicks than in four-click codas. A common opening used independently of final length predicts chance. An opening shaped early by final length could favor the longer category. [#4746](https://github.com/DenisSergeevitch/whales2human/pull/4746) and [#2378](https://github.com/DenisSergeevitch/whales2human/pull/2378) predicted later gap duration.

## Input and eligibility

Use the previously examined HEL recording dates from the analyzed S782M release used by #2681. [Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell](https://doi.org/10.17605/OSF.IO/W39RM) and the Balearic and Hellenic survey teams, CC BY-SA 4.0. SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Publish aggregates only. No reserved dates, caller or receiver assignments, or inferred chronological order.

Select `loc=HEL`, `codacontam=clean` and integer `nclicks` from 4 through 10. Require a nonblank recording file, unique integer coda key and valid date from integer year, month and day. Require every active ICI finite and at least 15 ms and both first gaps below 50 ms. Read ICI seconds exactly as decimal values. Drop second copies documented by [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) (135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101). For an exact complete-vector tie within date and count among eligible calls, keep the smallest coda key.

## Prediction and decision

At click three, use the ratio ICI2 / ICI1, higher predicting a longer coda. The outcome is the annotated count (4 versus 5–10) through the end of that coda. Eligibility retrospectively conditions on at least four marks. We make no claim about stopping at three or about unmarked clicks. Later gaps never enter the forecast. No coda type or dialect label enters eligibility or scoring.

Within each date, recording file and half-open 5-ms band of the opening span (ICI1 + ICI2, starting at 0 ms), compare every long–short pair. Score 1 when the long coda has the higher ratio, 0 when lower, and 0.5 for ties. The chance reference is 0.50. Average within bands, then equally across contributing bands per file, files per date, and dates. Resample paired results by whole date 10,000 times (Python Random seed 268120261229; sorted indices 250 and 9749). Report date omissions. Repeat with bands shifted 2.5 ms, and separately score overlapping ratio ranges as ties under an assumed ±0.5 ms perturbation to each opening gap.

Require eight mixed dates and 30 contributing calls of each outcome. Support requires AUC ≥0.55, interval lower bound >0.50, and all date omissions and both sensitivities >0.50. With adequate support, an upper bound <0.55 fails the useful effect. Otherwise unresolved. Independently recount primary concordance by pooled tie-aware ranks and verify all panel counts and scores.

`python -I experiments/s782m-opening-length/score.py S782M.csv`
`python -I experiments/s782m-opening-length/check.py S782M.csv`
