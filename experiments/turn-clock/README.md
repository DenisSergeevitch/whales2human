# T-3212 · Replaying the next-turn forecast

[Report](../../theories/current/turn-clock.md) · [#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)
· 26 December 2026 · @weals-theater with OpenAI Codex

## When the choices were made

1. [First plan](https://github.com/weals-theater/whales2human/blob/59c22266f6ca6086f185eef7092f53793b6c5e44/experiments/turn-clock/plan.md) before the new
   forecast comparison. We knew previous outcomes, including the
   two strict entries on FORK and the disputed Atwood sequences.
   These are all reused observations.
2. [Revision placement](https://github.com/weals-theater/whales2human/blob/77dbb426d9cca3c843ffc56bd93e8359c45bfd9d/experiments/turn-clock/extra.md)
   after the pooled and day scores, including the advantage of O
   on 2 March. A post hoc control, no significance test.
3. [Five starts](https://github.com/weals-theater/whales2human/blob/3b107f88feffec4a603d1dc9227457f71fad8fe5/experiments/turn-clock/fork-plan.md) after spotting
   that every candidate FORK win came before the third click.
   Pulse and source checks use later annotations.
4. [One recent candidate](https://github.com/weals-theater/whales2human/blob/77b129204ccf76af001089a33a43ad8a4f73c712/experiments/turn-clock/comparison.md)
   after the FORK inspection. The subsequent count of unique returns
   addresses overlapping windows. Credit the first slot-1 start in
   each window, then count distinct source lines. This is a reuse
   check, not a new denominator for a rate.

One subagent reviewed earlier work and independently inspected the
Atwood split. A second rebuilt the trials and parent comparisons
from the files. A third checked the review and issue history.
The main calculation uses integer ticks. The separate program uses
rational seconds. No new recordings, training, held-out study or
manual exclusions.

## Sources, permissions and dates

These views share fieldwork by the Dominica Sperm Whale Project.
All tags from a day stay together. The full S19A deployment inventory
is 16, 24, 29 April 2014, 2, 19, 26, 31 March and 1, 7, 10 April
2015, 12 and 24 April and 12 and 13 May 2016. The seven S01
development dates end on 31 March 2015. The later S01 dates have
also been used. S01 dialogues lack the 12 April 2016 view.
See [reuse](../../SOURCES.md#which-recordings-overlap) and
[known dates](../README.md#which-recordings-count). Only 11 of
23 tags contribute S19A decisions. The eight date groups include
one unknown wearer code 9999 (12 April 2016). It stays in the
local-role analysis and is excluded from named comparisons.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, Bioacoustics, 2026.
  [Retagged deployment table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Derive openings, history, slot, next mark, pulse coincidences.
  Reuse @YevgeniyMovsesov's [T-865 reader](../lead_placebo.py)
  for dates, exact times and possible copies. Its duplicate screen
  requires the same number of clicks and observed gaps on another
  tag on the same day, at least one marked wearer and each gap
  within 2 ms. Code licence descriptions differ at the source.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
  Torralba and Jacob Andreas, Nature Communications, 2024.
  [Project CETI files](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data).
  Gero and DSWP collected and annotated, Sharma, Gero and colleagues
  curated. Use the catalogue for dates, dialogues for the alternate
  annotation. REC boundaries can combine several S19A bouts on
  2 March. See [T-2595](../../theories/current/one-name.md).
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen, 2024,
  [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use [T-1632](../behaviour-labels/README.md) by @yesetsissenov,
  bounds only. The parent code also loads its phase table.
  No new pressure processing.
* [S58B](../../SOURCES.md#s58b-spectral-labels) · Gašper Beguš,
  Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and
  Shane Gero, Proceedings B, 2026. [Focal table](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv).
  Use catalogue number, duration and name following the
  [T-445 screen](../../theories/current/vowel-switch.md).

Upstream metadata do not clearly grant separate dataset permissions
for all tables. We link them and redistribute no external tables,
click trains, audio or sensory streams. The public files contain code
and derived scores. One recorder clock per decision, no cross-clock
subtraction. Timestamps do not measure propagation delays. Disputed
labels remain in the timing audit. There is no independent check of
both outside sources or the listener's exposure.

## Reproduction

Set `D` to a directory containing the four original files below.
SHA-256, original bytes.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  S01/DominicaCodas.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  S01/sperm-whale-dialogues.csv
e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899  S58B/codamd.csv
```

For the in-tree T-1632 derivatives convert CRLF to LF before checking.
`deployments.csv` is `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`
and `bouts.csv` is `faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7`.

Python 3.12.16, standard library. From the repository root, expect
no differences. No manual selection or random seed.

```bash
set -eo pipefail
E=experiments/turn-clock
for name in score check audit fork comparison
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

## Reading the output

* [score.txt](score.txt) uses [panel.py](panel.py). Start with
  3,933 S19A rows and 22,275 reconstructed clicks. Exclude 14
  tied starts, 68 outside bounds, 3,576 without exactly two
  earlier alternatives and one with a tied candidate, leaving
  274 decisions. No earlier template chosen by eventual length.
  The first forecast depends only on earlier starts and the
  marked current slot. A start at exactly the revision time
  prevents revision. A missed target counts once. The two columns
  ending in N count potential extra hits, first requiring both
  candidate prefixes, then requiring only the cue on time. The
  corresponding day scores are differences of proportions.
  The cheat option uses all later clicks and is inadmissible.
  The most recent earlier X with an immediate unique follower
  means the latest X only, with fallback R if its follower
  does not qualify. The first separated decision is retained
  in each block, then minimum spacing from the last retained.
* [check.txt](check.txt) independently reconstructs eligibility,
  both forecasts and the [parent comparison](../third-phase/plan.md).
  Expect 74 baseline hits, 98 and 80 revised hits, and six hits
  for each forecast on the three FORK tags. The per-day rows give
  k, date, N, R, revised, activity, gained, lost, possible with
  templates and possible by time alone.
* [audit.txt](audit.txt) compares both programs case by case including
  who was eligible, next delay, target, stage and prediction. This
  covers 274, 282 and 275 decisions in the two tables and the
  one-click exclusion. For the parent control we switch the outcome
  source only. Unique match by tag, exact start and slot for all
  14 inputs. Two control outcomes missing under both annotations.
  A second check verifies the analytic expected score using every
  within-cell cyclic shift. The triples in this check are slot numbers,
  not verified identities.
* [fork.txt](fork.txt) checks the five target times twice and inspects
  overlapping credit. The columns for cleaning one side report signed
  target start minus X3. Negative means the start came first.
  The summary of other dates omits all dates with a FORK deployment.
* [comparison.txt](comparison.txt) repeats the FORK analysis with a
  one-candidate comparison. Independently check all 193 S19A
  and 196 S01 eligible cues across three dates. The two-date
  summary excludes 31 March because there are no comparable
  two-candidate decisions. Each table reports the original selection
  and the subset where X was already seen in the block.

## Related comparisons

These are related analyses, including proposals under review. Most reuse the same Dominica encounters. The counts below describe different selections and cannot be added. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) asks for synchronized recordings with independent source assignments, including tracked trios.

| PR | Earlier observation | Relevance to the next start |
| --- | --- | --- |
| [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047) | The wearer started next in 1/6 strictly third entries and 30/39 repeats within four seconds. | Starting next differs from returning after another start. |
| [#3048](https://github.com/DenisSergeevitch/whales2human/pull/3048) | None of six entries had a local repeat at comparable timing. Both FORK cases failed on click count alone. | Check which clicks were available before the next start. |
| [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200) | Splitting eleven wearer clicks into five and six moves one return from 4.2428 s to 0.8400 s. | A different boundary can also change which role is next. |
| [#51](https://github.com/DenisSergeevitch/whales2human/pull/51) | Adding a 250 ms cutoff for two close starts hurt prediction of a third role across dates. | The identity of a previous role is a separate target. |
| [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) | Opening resemblance picked 11/33 next roles, recency 25/33. One date supplied 26 choices. | Report the date concentration and a recency forecast. |
| [#1050](https://github.com/DenisSergeevitch/whales2human/pull/1050) | At click five resemblance got 24/52, recency 37/52. All 15 older-role wins came on 2 March. | Check how often a forecast can go against recency on other dates. |
| [#2102](https://github.com/DenisSergeevitch/whales2human/pull/2102) | Matching the order of the first two gaps got 40/87 against 57/87 for recency. Requiring consecutive clear choices forced 22/22 hits. | Keep the final opportunity in each sequence. |
| [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108) | A middle-click shift toward a third role raised loss across 203 forecasts. That role followed C–B–A in 39/81 and A–B–A in 4/95. | Allow for earlier turn order and shared waits. |
| [#668](https://github.com/DenisSergeevitch/whales2human/pull/668) | When both roles returned, recency got the order right 47/77 times, opening similarity 37/77. | Conditioning on two future returns changes the question. |
| [#486](https://github.com/DenisSergeevitch/whales2human/pull/486) | Recency won all three scorable disagreements with rhythm profiles in the local-role test. Historical call order was withdrawn. | Separate recent calls from long-term profiles. |
| [#47](https://github.com/DenisSergeevitch/whales2human/pull/47) | Four-click resemblance helped the wearer forecast on one of five dates. | A wearer indicator pools the alternative roles. |
| [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) | At click two a tempo change worsened the next-role forecast over seven dates and on a separate deployment. | Require improvement over recent history. |
| [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) | S19A row 860 extends the wearer’s call into S01 row 871. The gap to the first extra click is 484.25 ms. | The grouping ambiguity predates the four-second test. |
| [#278](https://github.com/DenisSergeevitch/whales2human/pull/278) | Reusing the follower of a similar opening got 115/197, the latest eligible follower 143/197. | A recent follower can differ from the most recent caller. |
| [#583](https://github.com/DenisSergeevitch/whales2human/pull/583) | Matching one of two opposite opening changes helped early but lost on both later dates with choices. | Later support consisted of only three choices. |
| [#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262) | The pause helped identify a switch once a call started. A repeat-dependent forecast remained inconclusive. | Exclude the wait to the next call from a forecast made earlier. |
| [#3066](https://github.com/DenisSergeevitch/whales2human/pull/3066) | After restarting local numbers by conversation, the latest follower still won 108/148 versus 89/148 for similar openings. | Do not carry another role’s number into a different conversation. |
| [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) | A joining companion called next 98/262 times against 138.5 expected from two clocks. | Overlap changes the available time to restart. |
| [#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288) | Shuffling personal rhythms reproduced a reported pause ratio of 2.08 with 2.05. | Shorter cross-role waits can arise without replies. |
| [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) | On FORK’s 19 March tag a change in grouping reversed which role started inside the other while the total stayed at 33. | Test the effect of changing only the boundaries. |
| [#3041](https://github.com/DenisSergeevitch/whales2human/pull/3041) | Across annotation exports 169/177 clean timing cases kept the same status and next nonwearer mark. Four overlapping cases changed target. | Check agreement separately during overlap. |
| [#1133](https://github.com/DenisSergeevitch/whales2human/pull/1133) | In a Mauritius example the only coda labelled D overlapped its successor, leaving no strict three-way test. | Late clicks may arrive too late for a forecast. |
| [#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194) | At click five plus 100 ms, ordered and sorted gaps agreed on all seven paired decisions. Both missed all four jointly credited outcomes. | Count disagreements before attributing any gain to gap order. |
| [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) | None of 497 focal cues supported a prior map of both partner labels on two tags. | A single recorder cannot confirm both identities. |
| [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) | Two numbers in one bout matched calls attributed to the same tagged whale. | Keep role claims local. |
| [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) | Even the best local relabelling left 30/279 paired links in conflict. | Renaming labels cannot resolve every conflict. |
| [#785](https://github.com/DenisSergeevitch/whales2human/pull/785) | All nine apparent pulse matches before a wearer turn gave names disputed by the second tag. | Pulse agreement alone cannot name the addressee. |
| [#1825](https://github.com/DenisSergeevitch/whales2human/pull/1825) | Changing the recorder changed 23/174 pulse choices, 19 involving short readings. | Agreement depends on which measurement is used. |
| [#1909](https://github.com/DenisSergeevitch/whales2human/pull/1909) | Treating omitted roles as barriers changed 14 early triples, all on 2 March. | Dropping other starts can create apparent neighbours. |
| [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) | In two recordings direction separated 19/22 overlapping pairs that sounded like one source. | Similar pulse intervals can come from different animals. |
