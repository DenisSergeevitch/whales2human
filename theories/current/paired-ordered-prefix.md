# T02 · The paired recordings could not test whether ordered coda gaps predict the next wearer

26 December 2026 · @SeiOkami with OpenAI Codex · [#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194) · [Shared rhythm](shared-rhythm.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b30a084a21ebd13df26109eda907aa9d2c6cbd22/experiments/recheck-paired-ordered-prefix/plan.md)

**Inconclusive for the forecast.** Seven coda prefixes met the issue requirements. Four had a jointly paired and singly credited next mark, all on 1 April 2015 and all credited to the other tagged wearer. Neither the ordered nor the sorted four-gap cue favored that wearer in any of the four (0/4 each, descriptive). The rules disagreed in zero of the seven issued opportunities. The history models could not train with both target classes, so the Brier comparison is undefined.

## What the four marks can tell us

The audit paired the cue and the two wearers' completed earlier reference calls across both recorders, then selected each recorder's first later mark separately. After the fifth click plus 100 ms, the forecast would add the cue's resemblance to the earlier two profiles to both wearers' own calling histories. Sorting the exact same gaps removes their order while preserving their distribution. This extends [#3005](paired-recipient-map.md), which needed two prior companions, by making a repeat by the cue wearer one of the outcomes. [#2379](https://github.com/DenisSergeevitch/whales2human/pull/2379) provides the competing personal-clock explanation.

| Reused tag pair | Shape-compatible cue pairs | Pairs with enough clock links | Issued | Jointly credited next marks | Ordered vs sorted cue disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 71 | 55 | 1 | 0 | 0 |
| 19 Mar 2015 · 078a/c | 7 | 1 | 0 | 0 | 0 |
| 31 Mar 2015 · 090a/b | 160 | 118 | 0 | 0 | 0 |
| 1 Apr 2015 · 091a/b | 85 | 44 | 6 | 4 | 0 |
| Total | 323 | 218 | 7 | 4 | 0 |

The two adjacent March/April dates form one encounter for support. Removing that group leaves one issued opportunity and zero jointly credited endpoints. Even resolving all three disputed or unobserved endpoints could give at most seven labels. The plan required 20 endpoints, at least five in each of at least two groups and at least two scorable acoustic disagreements in each of two groups, as well as both outcome classes in each training fold. Tightening clock tolerances from 2 ms per gap and 100 ms offset agreement to 1 and 50 ms leaves the same seven issued cues, four targets and zero disagreements.

On two further issued opportunities both tags listed a first mark in time but the trains failed the pairing screen. In one, two five-click marks differed by up to 8.16 ms per gap with a 0.70 ms offset residual relative to the cue. In the other, a five-click and a six-click mark had a 0.30 ms offset residual. These are post-score descriptions of the failure categories. They could reflect different annotations of the same sound or different sounds. They provide no paired caller credit. The remaining opportunity had no next listed mark on one tag and a mark outside the deadline on the other. No missing mark proves silence. All seven cues kept their history and features when marks starting after issue were deleted or displaced. An inserted mark at issue blocked eligibility without entering history in both views. The cutoff check fixes the cue pair and its archived five-click label. An online detector might still be waiting to determine at issue whether a sixth click will arrive. The residual-order placebo could move two opportunities but shared the missing training classes. With no fitted out-of-encounter probabilities, there is no probability score, placebo gain or informative assignment bound.

## Recordings and replay

The pinned [S19A table](../../SOURCES.md#s19a-retagged-deployment) comes from Assayag, Gero, Paradise and Diamant, with recordings by the Dominica Sperm Whale Project. The four tag pairs reuse the three groups of [#3005](paired-recipient-map.md), including recording views shared by other published studies. Separate data terms are unclear. Relative recorder times and retrospective credits allow a coverage audit. Direct sound paths, fixed attachment, independent localization, earlier movement and continuous acoustic observation are unverified. The outcome availability is too limited to estimate whether the sound predicts what a whale does. Seek new, independently synchronized and localized pairs with sustained dual recording. Check that both turn outcomes and enough different ordered-versus-sorted cue choices are available across encounters before fitting.

Run from the repository root with Python 3.11 or later and the authorized local CSV named in the [plan](../../experiments/recheck-paired-ordered-prefix/plan.md).

```sh
python -I -X utf8 experiments/recheck-paired-ordered-prefix/score.py retag.csv
python -I -X utf8 experiments/recheck-paired-ordered-prefix/check.py retag.csv
```

The separate checker reads the same pinned file, reconstructs candidate and target edges by scanning both recordings, and recomputes centered gap distances from paired differences. It verifies the 7 issued, 4 credited, zero acoustic disagreements, that both cue rules favor the cue wearer on all seven, and the reasons for all three endpoint exclusions in the registered and stricter runs. Add `--private path/to/misses.json` to the scoring command to reconstruct the complete audit list by CSV line. Keep that output outside the public tree.

[Single-tag competing starts](../../experiments/entry-bits/README.md) · @alitsvin · [#4026](https://github.com/DenisSergeevitch/whales2human/pull/4026) · Keeping terminal windows on one tag per date left four dates with both starting roles. Eleven focal-first decisions shared six later starts. The paired result stands.
