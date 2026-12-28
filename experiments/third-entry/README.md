# T-3047 · Replaying the third-entry comparison

[Result](../../theories/current/third-entry.md) · [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047) · @weals-theater with OpenAI Codex

## Sequence of decisions

1. [First plan](https://github.com/weals-theater/whales2human/blob/14a3f8cff18ef1802a4777fc66358fd3874ab883/experiments/third-entry/plan.md)
   before the new return contrast. Old outcomes, exposure counts
   and the preliminary cross-tag results were known.
2. [Check order](https://github.com/weals-theater/whales2human/blob/96b8d3aee8881acee53f5ec533211611ecb42093/experiments/third-entry/order-plan.md)
   after 3/8 vs 48/61. Limit the history to two numbers since
   block start and compare first, back and repeat on common support.
3. [Keep the clocks](https://github.com/weals-theater/whales2human/blob/f5e71f84e1b385dc2699e03275df893d159c7d78/experiments/third-entry/timing-plan.md)
   after the order check. Change slot numbers, reselect cases and
   count who starts next.
4. [Fix the counts](https://github.com/weals-theater/whales2human/blob/ec5ab60741684db91251d11a74183037ea30dc04/experiments/third-entry/next-plan.md)
   after the B-next score. Rebuild in separate code. The last
   inspection of the two FORK examples (fork.py) is post hoc,
   including the relative delays, pulse difference and link to T-158.
   All follow-ups are exploratory. No new data split.

## Inputs and credit

Python 3.12.16, standard library only. Put the two external files
under D outside the checkout. Hashes are SHA-256. All views of a
date reuse the same Dominica Sperm Whale Project (DSWP) fieldwork.
No audio or new sensor processing. Source files and click tables
stay with their stewards. No separate data licence identified for
the two external tables. The S19A repository and README name
different code licences. Neither settles rights to the recordings.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, DSWP retagged table at
  aab40e2. All 3,933 rows for timing, attribution and alignment.
  `S19A/dswp-2014-2016-retagged-maor-2025.csv`
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
  Torralba and Jacob Andreas, Project CETI, DSWP. Collection and
  original annotation by Gero and DSWP, curation by Sharma, Gero
  and colleagues. 7228c8e, date votes only.
  `S01/DominicaCodas.csv`
  `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen, Mendeley v2, CC BY 4.0.
  Use @yesetsissenov's checked-in [T-1632](../behaviour-labels/README.md)
  attachment and phase summaries. After converting CRLF to LF,
  `deployments.csv` `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`
  and `bouts.csv` `faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7`.

## Commands from the repository root

Set D to the directory containing S01 and S19A. Keep assertions enabled.

```bash
set -eo pipefail
E=experiments/third-entry
for name in score check links crosscheck order timing next fork
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

No output means exact agreement. Every program prints aggregate or
derived diagnostics only. A dash or NA means insufficient comparison.
All contrasts in the logs are differences of proportions. Multiply
by 100 for percentage points.

| Output | What to check |
| --- | --- |
| [score](score.txt) | Reuses @YevgeniyMovsesov's [T-865](../lead_placebo.py) parser and flags. Prefix and synthetic cutoff probes on 2,353 outside starts. Counts are hits, known outcomes, total. 7 blocks, 8 vs 61, −0.43287559. |
| [check](check.txt) | A separate agent used Decimal starts and all treated-control pairs from the CSVs. No import of score. Here the last count in each raw triple is **unknown**, not total. Date and individual omissions agree. |
| [links](links.txt) | Optimize renaming with a bit mask. Column 01 means only the second recorder changes number in an adjacent matched pair. None of the 11 first entries links to another recorder. |
| [crosscheck](crosscheck.txt) | Independent agent's exact rational reconstruction and enumeration of renamings. Uses the tag day code, checked against S01 grouping in links. Tight FORK and PINCHY fit gives 145 links with 26 losses. |
| [order](order.txt) | Six first entries are strictly third. Earlier/later repeat sets use the union on that side of at least one matched first in the block. Nearest comparisons are per entry, allowing reuse. |
| [timing](timing.txt) | Keep call times and rotate the sequence of other numbers. Rebuild eligibility at each offset. FORK uses the exact product including repeated configurations. Counts include undefined draws. |
| [next](next.txt) | Separate Decimal implementation, reusing only the file reader and FORK ID from check. Output triples give B by four, B next, known denominator. The phase row here is whether B was still calling, distinct from dive phase in score. |
| [fork](fork.txt) | Two strictly third examples. Relative delays only. Base links to Tweak test the two B calls in #158. They do not identify either of the other slots. |

## Which earlier results bear on the test?

These studies are related comparisons and checks. Several use the same Dominica recordings. They do not provide independent replications.

| Work | Earlier question or result | Why it matters here |
| --- | --- | --- |
| [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) · [#388](https://github.com/DenisSergeevitch/whales2human/pull/388) | The original test compared returns within three seconds after calls with similar or different pulse spacing. A follow-up kept only the first opportunity. | The earlier analysis already compared pulse spacing with role numbers. The question here is how the wearer's return varies with a **change of local number** after an exchange. |
| [#1276](https://github.com/DenisSergeevitch/whales2human/pull/1276) · [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637) | The crowd study compared log pauses after one versus several outside roles. The cadence study examined role 3 entering a 1–2 exchange. | Follow one identified wearer. A further outside call is present on both sides of the comparison. Its relation to the earlier role is the contrast. |
| [#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) · [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022) | The return studies compared overlap and prior activity. The same outside call could set the next activity label. | Ask which role supplied the new mark. FORK and the March dates were selected after seeing their earlier results. |
| [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) · [#1042](https://github.com/DenisSergeevitch/whales2human/pull/1042) | The studies compared openings or spectral categories across local partners. On 19 March, two numbers in one bout on Tweak's tag both matched possible FORK calls. | That example concerns FORK as the possible **source**. A change of number on a receiving tag can occur even if the sender stays the same. |
| [#51](https://github.com/DenisSergeevitch/whales2human/pull/51) · [#1934](https://github.com/DenisSergeevitch/whales2human/pull/1934) · [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108) | The forecasts asked when a third role would start next. Shared opportunities and small groups affected the raw contrast. | Here the outside start is already observed. Repeated use of the same exchange can still overweight one sequence. |
| [#416](https://github.com/DenisSergeevitch/whales2human/pull/416) · [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) · [#1277](https://github.com/DenisSergeevitch/whales2human/pull/1277) | Other tests used overlapping outside calls to forecast joining, or the number of outside voices to study coda type and duration. | A count of voices loses the order of their entry. Two voices can also be active without overlapping. |
| [#648](https://github.com/DenisSergeevitch/whales2human/pull/648) · [#771](https://github.com/DenisSergeevitch/whales2human/pull/771) · [#1952](https://github.com/DenisSergeevitch/whales2human/pull/1952) | Earlier studies asked who started before a return, which competing mark mattered, and whether busy periods changed joining. | Activity, the wearer's own pace and a single busy date can each account for an apparent difference between partners. |
| [#490](https://github.com/DenisSergeevitch/whales2human/pull/490) · [#1909](https://github.com/DenisSergeevitch/whales2human/pull/1909) | A missing mark can create a repeated order. Dropping higher role numbers can make nonadjacent calls look adjacent. | One omitted call can turn a previously active role into an apparent newcomer. |
| [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) · [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) | Caller numbers can restart between conversations. Changing their scope also changes how many comparisons remain. | Read each outside number locally. Counting a first appearance within a window cannot establish arrival in the group. |
| [#176](https://github.com/DenisSergeevitch/whales2human/pull/176) · [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) | Pulse spacing can disagree within repeated roles, and audio checks found errors in measurements and overlapping click assignments. | Pulse evidence can expose a conflict. Agreement alone cannot certify three distinct sources. |
| [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) · [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) | Which role returns can depend on the receiving tag. A paired-tag audit found no unambiguous mapping of two earlier roles under its pre-cue rule. | A second view of the same exchange is useful for checking attribution. It supplies no new encounter. |
| [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) · [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) · [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) | The joining work compared starts at the same point in a pause and checked later onsets. The behaviour tables describe the tag and dive state. | Distinguish calling pace, recorder timing and attachment from changes in a listener's behaviour. |
| [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) | Timing measures were tested on species whose calling patterns are known. | The time of the next marked coda alone cannot establish turn yielding. |
| [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) · [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) | One-to-one renaming can fail across recorders. Start offsets can help find corresponding series. | Check the intersection with the actual behavioral comparisons. The new counts use different filters and leave the published counts intact. |

## Checking the call boundaries

[Result](../../theories/current/third-entry.md#could-the-same-clicks-count-as-another-start) · [Exploratory plan](boundary-plan.md) · [Code](boundaries.py) · [Output](boundaries.txt)

Run from the repository root with Python 3.9 or later and assertions enabled.
Use the S19A table and the checked-in T-1632 deployments above. For this
check S01 means Sharma et al.'s [dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
at 7228c8e. Put it under D as `S01/sperm-whale-dialogues.csv`.
SHA-256 is `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The [source credits and terms](../../SOURCES.md#s01-dominica-dialogues)
apply. Only derived summaries and row locators are included.

```bash
set -eo pipefail
python3 -IB experiments/third-entry/boundaries.py "$D" | diff -u experiments/third-entry/boundaries.txt -
```

Expect no differences. The program verifies all three input files. It
reconstructs the seven original blocks from S19A and uses S01 local
number 1 as the wearer proxy. Date labels come from deployment names.
It does not import the original scoring code. A separate calculation with
integer clock ticks and a direct recount of lines 868 and 871 against 860
gave the same changed score. The history variants recheck only the fixed
sample. Extra S01 cues are outside this audit.

## Replaying the pause forecast

27 December 2026 · @v-boop-bop with OpenAI Codex · [#4053](https://github.com/DenisSergeevitch/whales2human/pull/4053) · [Method](pause-plan.md) · [Results](../../theories/current/third-entry.md#can-a-pause-forecast-travel-between-exchanges)

From the repository root with Python 3.9 or later, standard library only, set D to the external data directory in [Inputs and credit](#inputs-and-credit).

```sh
python3 -IB experiments/third-entry/pause.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" > "$D/pause-replay.txt"
diff -u experiments/third-entry/pause.txt "$D/pause-replay.txt"
```

Only S19A and the checked-in T-1632 deployment summary of S06 are needed. The [replay](pause.py) verifies their digests and reuses the [#3200 selector](boundaries.py). It reports [aggregate errors](pause.txt) with no manual decisions. Wait error is in seconds. Brier is the mean squared error of the forecast probability of a listed click by four seconds. Smaller is better for both. Each pair of columns gives wait error then Brier, first matching pause, then ignoring it, first within the block and then using earlier blocks. The last comparison adds the two older within-block forecasts.

The initial local integer check covered 415 cases (69 original and 346 other repeats with current forecasts). That total excludes the 34 current-history abstentions. The [new public integer replay](pause_integer.py) checks all 449 windows after the outcome and interval screens. It uses the same input validation, candidate selection and eligibility as the decimal code. It separately reconstructs click times as integer ticks, searches them by bisection, computes exact rational means and compares outcomes, forecasts and abstentions. Agreement within 10⁻²⁰ covers a second clock calculation on the same marks. It does not independently verify the selection or the field observations.

S19A is the [Assayag, Gero, Paradise and Diamant table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from the Dominica Sperm Whale Project. For Jacobs et al. v2 and the attachment summary see [S06](../../SOURCES.md#s06-depth-and-posture) and [T-1632](../behaviour-labels/README.md). Sources and terms are unchanged. No source tables or audio are included in this addition.

### Checks added after review

Use the same D and interpreter. Both diffs should be empty. The [integer output](pause_integer.txt) checks 69 paired plus 380 other windows. The [continuation output](continuation.txt) uses only the 266 common repeats. It gives age bands, row overlap, no-click counts, date sensitivity, timing benchmarks and a date bootstrap. The age split uses only prior information. The continuing-row label uses later marks and is applied after forecasting.

```sh
for test in pause_integer continuation
do
    python3 -IB "experiments/third-entry/$test.py" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" > "$D/$test.txt" || exit 1
    diff -u "experiments/third-entry/$test.txt" "$D/$test.txt" || exit 1
done
```

[Review](https://github.com/DenisSergeevitch/whales2human/pull/4053#pullrequestreview-6523497725) · [Extension rules](continuation-plan.md) · [Calculation](continuation.py). The latest zero-age benchmark uses the one most recent eligible example. For the bootstrap use linearly interpolated percentiles of 50,000 samples of whole date means (seed 4053). The last five groups in the output were added after seeing the direct split.
