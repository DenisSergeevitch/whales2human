# T-3048 · Entry timing and return clocks

[Result](../../theories/current/third-phase.md) · [#3048](https://github.com/DenisSergeevitch/whales2human/pull/3048)
· @weals-theater with OpenAI Codex · 25 December 2026

## Sequence

1. [First commit](https://github.com/weals-theater/whales2human/blob/7ccaba9c6eef42a69ef2f36e4dcb005ebb190f7d/experiments/third-phase/plan.md) after the prior outcomes and
   count of comparable starts were known, before scoring the new
   comparisons. The zero local support was known. The numeric
   limits were chosen after looking at the available histories.
   All 14 dates listed there are exploratory including all views
   of each date. No held-out cases. FORK was of prior interest.
2. [Planned scores](https://github.com/weals-theater/whales2human/blob/24a2101d3315e948b285a879359964fef88692d4/experiments/third-phase/score.txt)
   and [independent calculation](https://github.com/weals-theater/whales2human/blob/24a2101d3315e948b285a879359964fef88692d4/experiments/third-phase/check.txt).
   The three subagents reviewed related work, rebuilt comparisons
   directly from CSV and checked source attribution respectively.
   Their checks share recordings and hypotheses. Two programs
   agreeing tests arithmetic, with no independent field replication.
3. [Post hoc specification](https://github.com/weals-theater/whales2human/blob/24a2101d3315e948b285a879359964fef88692d4/experiments/third-phase/threshold-plan.md)
   after seeing the delays. List every change with the same
   cases. The local counts and order in threshold.txt are also
   descriptive checks of the earlier comparisons.

## Inputs and attribution

From the linked releases place these files under an external directory
`D`. Keep their original bytes. Both Dominica CSV releases, the focal
metadata and the tag views overlap. The paper licences do not establish
dataset terms. No separate grant for the S01, S19A or S58B tables
assumed. S19A code licence descriptions differ. No external table,
sensor stream or audio included.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, 2026. DSWP fieldwork.
  [Retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  for timing, roles and pulse intervals. Reuse the reader and
  duplicate flags by @YevgeniyMovsesov [T-865](../lead_placebo.py).
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
  Torralba and Jacob Andreas, 2024, [Project CETI](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e).
  DSWP and Gero collected and annotated the recordings. Sharma,
  Gero and colleagues curated them. Catalogue for dates, dialogue
  export for the two FORK triples. No independent evidence of hearing.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen, 2024. [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Two pressure files, summarized after faults and end repairs
  with @Danikanik's [T-2428](../../tools/s06.md). Use the checked-in
  [T-1632](../behaviour-labels/README.md) deployment bounds and
  phase intervals by @yesetsissenov. The samples, attachment estimates
  and shifts do not prove when a click reached any listener.
* [S58B](../../SOURCES.md#s58b-spectral-labels) · Gašper Beguš,
  Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and
  Shane Gero, 2026. [Focal labels](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv)
  only, via Project CETI. Same DSWP recordings.

SHA-256 for external inputs, also enforced in the scripts.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  S01/DominicaCodas.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  S01/sperm-whale-dialogues.csv
d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c  S06/sw15_078aprh10.mat
4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc  S06/sw15_085aprh10.mat
e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899  S58B/codamd.csv
```

For the two in-tree T-1632 CSVs normalize CRLF to LF before hashing.
`deployments.csv` is `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`
and `bouts.csv` is `faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7`.

## Commands from repository root

Set `D` to the external directory. Python 3.12.16, NumPy 2.3.5
and SciPy 1.17.0 for depth. Others use the standard library.

```bash
set -eo pipefail
E=experiments/third-phase
for name in score check credit depth threshold
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

Expect no differences. S06 reports repairs on stderr. No manual
event selection for the scores. The separate metadata lookup uses
the two previously published FORK examples. With header on line one,
take S19A lines 1349, 1350, 1351 and 1776, 1778, 1779. Require exact
recording, start, click count, local number and all within-coda gaps
for the S01 crosswalk. Join S58B by catalogue number. Its 1,375
rows all say focal. The two outside numbers remain unresolved.
Check nearest click pairs and equality of pulse intervals within
the two rows, without assigning which row owns a shared click.

## Reading the output

* [score.txt](score.txt) · Of 2,353 outside starts remove nine
  ties, 121 ineligible wearers or attachment windows, 1,256 without
  exactly one prior partner, 506 without the recent pair and 80
  failing the last-start rule, in that order. Six entries and
  375 repeats in 86 blocks on 19 tags, 13 dates and 13 wearers.
  All six have a local repeat before timing requirements.
  Dash means unavailable. Counts before scored-C are before
  dropping missing outcomes. Y, Z, end, lower and upper are
  differences of proportions, wait in seconds. The keyword
  `during` checks if a click remains, `continue` and `late` test
  the two planned subsecond windows. The three rows with a
  previous gap ≤400 ms are exactly the matched entries on these data.
* [check.txt](check.txt) · Independent decimal rebuild including
  0/6 within block and 3/6 across the same tags, +0.088889 for
  restart by four, −0.244444 for next starter. Agreement includes
  the shifts of the prefix cutoff. Its endZ is an extra diagnostic
  that restarts the next-starter count at B's end.
* [credit.txt](credit.txt) and [depth.txt](depth.txt) · Verify
  the two assignments and the separate depth comparison. Depth
  changes are later minus earlier in metres. Shift affects depth
  samples only. The shallow flag refers to the 2 m screen and
  differs from the T-1632 phase called shallow.
* [threshold.txt](threshold.txt) · No change in known rows
  at 2, 4, 6, 8, capped 12 and the end clock. A post hoc scan
  uses the fixed capped waits and checks the cumulative scores
  against the other implementation at each breakpoint. Changing
  a row's deadline from four seconds to four plus a fraction of
  B's remaining call first reverses the overall sign at about
  0.06329 of that duration. That is the sole 19 March repeat.

## Closest comparisons

FORK was selected after the March 2015 recordings had already been examined. These studies share many of the same observations. The links include open submissions as well as merged work. B denotes the presumed wearer.

| Project work | Previous comparison or limitation | Relevance to entry timing |
| --- | --- | --- |
| [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047) | Both strictly third FORK entries began during its own coda. Four seconds ran from the outside start. | The relevant comparison is an established partner entering at a comparable point in B’s call. Count the time B still has to finish. |
| [#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) · [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022) | Earlier return scores used B’s last click. In the activity test one outside start could supply two successive labels. | Keep distinct earlier and entering rows. The two clocks answer different questions. |
| [#1276](https://github.com/DenisSergeevitch/whales2human/pull/1276) · [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637) · [#51](https://github.com/DenisSergeevitch/whales2human/pull/51) | Earlier work counted recent outside voices, examined joint cadence when number 3 joined, or predicted whether a third role came next. | Separate a first local appearance from a returning number. Here the entrant is already marked. |
| [#256](https://github.com/DenisSergeevitch/whales2human/pull/256) · [#643](https://github.com/DenisSergeevitch/whales2human/pull/643) | An interruption did not improve forecasts of the interrupted caller’s return. The second study used a common cutoff half a second after B ended. | Compare two kinds of outside entry while B is calling, with the same rule for when B can return. |
| [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) · [#1070](https://github.com/DenisSergeevitch/whales2human/pull/1070) | Time since the wearer’s own call explained much of a reply deficit. A late-entry contrast reversed in a restricted comparison. | Check elapsed time, earlier pace and reuse of calls. An entry late in a pause differs from one late in a coda. |
| [#35](https://github.com/DenisSergeevitch/whales2human/pull/35) · [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) | Excluding physically impossible next speakers reversed one apparent turn effect. Two independent calling rhythms explained part of another. | Another voice can win the next turn without delaying B. Report B’s own return as well as who starts next. |
| [#11](https://github.com/DenisSergeevitch/whales2human/pull/11) · [#42](https://github.com/DenisSergeevitch/whales2human/pull/42) | Tests of a disrupted next interval and an early ending compared similar points in the ongoing rhythm. The unmatched early-ending excess disappeared. | Match the click index and timing already observed. Distinguish a changed gap from an ordinary ending. |
| [#532](https://github.com/DenisSergeevitch/whales2human/pull/532) · [#2506](https://github.com/DenisSergeevitch/whales2human/pull/2506) | One analysis scored stopping at each further click. Another matched rhythm and required at least one post-entry click. | Selecting a start inside B’s completed coda guarantees a later click. Such a sample cannot test an immediate stop. |
| [#1344](https://github.com/DenisSergeevitch/whales2human/pull/1344) · [#1690](https://github.com/DenisSergeevitch/whales2human/pull/1690) · [#1911](https://github.com/DenisSergeevitch/whales2human/pull/1911) | Previous work split the opening interval into halves, compared first and continuing clicks, and checked whether long intervals simply admit more entries. | A long gap offers more time for an entry. The completed gap length is unavailable at entry. |
| [#129](https://github.com/DenisSergeevitch/whales2human/pull/129) · [#1909](https://github.com/DenisSergeevitch/whales2human/pull/1909) · [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) | Assigning the first free number can manufacture overlap. Removing other roles can manufacture adjacency. Numbers can restart between bouts. | Preserve every intervening mark and keep numbers local to recording and bout. |
| [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) · [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) · [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) | The FORK calls flanking the 19 March example link to two numbers on Tweak’s tag. Local renaming can fail. The paired pre-cue audit found no eligible two-partner match. | Agreement about B does not establish two distinct partners. Check the same decisions on a second recorder. |
| [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) | Clicks can be credited twice. The pulse comparison was sensitive to exact band edges. | On 19 March check shared clicks. On 26 March keep the strict boundary at a 0.10 ms difference from B. |
| [#1512](https://github.com/DenisSergeevitch/whales2human/pull/1512) · [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) | Nearby calls were often listed on both tags inside jointly annotated exchanges. Attachment and dive phase have separate estimates. | Check coverage and placement before interpreting missing calls. Several views of one date share the encounter. |
| [#2924](https://github.com/DenisSergeevitch/whales2human/pull/2924) | A Hawaiian three-direction overlap was sensitive to timing and species screens. | Independent directions could test source separation on new encounters. This example does not verify FORK. |

**Primary material.** [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) provide the retagged Dominica table. [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supply linked catalogue dates. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) supply sensor data behind the [T-1632 derivatives](../behaviour-labels/README.md). The Dominica Sperm Whale Project recordings underlie these views.
