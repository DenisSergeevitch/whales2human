# T-3022 · Replaying a within-wearer comparison

[Result](../../theories/current/within-wearer.md) · [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022) · @weals-theater with OpenAI Codex

1. [First plan](https://github.com/weals-theater/whales2human/blob/e44cc40ce93bd8b2a11d9c9b6159501c94d7179c/experiments/within-wearer/plan.md) after the parent scores and
   an inventory of IDs, history and exposure support. Before the new
   outcome comparison. No independent or reserved dates.
2. [Witness tracking](https://github.com/weals-theater/whales2human/blob/3d8f6a171e2d7ad68420d2141081bf04b5c97fea/experiments/within-wearer/carry-plan.md)
   after the four-cell and chronological results.
3. [Clock and common-weight check](https://github.com/weals-theater/whales2human/blob/65d4e362332a0e1e6e67a930dc8e4638f7e9ee7b/experiments/within-wearer/carry-plan.md)
   after seeing the 163 and 29 links. Both additions are exploratory.
   Neither can change the primary rule.

## Material and credit

Keep original files in D outside the checkout. Obtain them from the
source links. The programs check SHA-256 at use.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant. Retagged deployment table
  on Dominica Sperm Whale Project (DSWP) recordings. Revision aab40e2.
  `S19A/dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Clicks, roles, IDs, local slots, bouts and pulse measurements.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba
  and Jacob Andreas with Project CETI and DSWP, revision 7228c8e.
  `S01/DominicaCodas.csv`, SHA-256
  `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
  Dates and ID cross-check only. The same original encounters.
* [S04](../../SOURCES.md#s04-may-recordings) · Guy Gubnitsky, Yaly
  Mevorach, Shane Gero, David F. Gruber and Roee Diamant. DSWP and
  R/V Balaena fieldwork, Gero and Mevorach collection and annotation,
  Gubnitsky and Diamant detector work. The 27 [launch XLS](../inputs.sha256)
  in `S04`. No extra views and no audio decoding. Both 140 tags on
  20 May 2018, 143a on 23 May 2018. Excerpts are not separate dates.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen. Mendeley Data v2, CC BY 4.0.
  Use the checked-in [T-1632](../behaviour-labels/README.md) derivatives
  by @yesetsissenov, not another observation of the animals.
  `deployments.csv` SHA-256
  `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`
  and `bouts.csv`
  `faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7`
  after CRLF normalization. No new sensor processing.

The ledger records no separate data licence for the external tables.
S19A has conflicting code licence references and S04's article licence
does not confer rights to the external files. Link only. No recordings,
individual event times or raw annotations are redistributed.

## Commands from the root

Python 3.12.16 with xlrd 2.0.1 available in the interpreter environment.
Keep assertions enabled. Set D to the private input directory.

```bash
set -eo pipefail
E=experiments/within-wearer
for name in identity score check carry trace
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

[score.py](score.py) uses the [early](../lead_placebo.py) and
[May](../lead_placebo_may.py) T-865 readers and interval builder
by @YevgeniyMovsesov. The prefix check adapts our
[#3008 code](https://github.com/weals-theater/whales2human/blob/c5b10a97d45615fba6e5c1979273eff4fd14db91/experiments/restart-clock/score.py).
No dependency on unmerged work. Compare complete and truncated mark
lists at E with the archived cohort masks fixed. The exact comparisons
use integer ticks and rational weights.

| Output | What it checks |
| --- | --- |
| [identity](identity.txt) | Pre-score inventory before the cluster-history rule. An inclusive off edge gives the same count, with zero exact ties. Of 978 named in-window origins, 928 have S01 links. Count A pairs with multiplicity. |
| [score](score.txt) | Unit lines show hits/known/unknown in low without X, low with X, high without X, high with X order. Summary rows give strata, dates, IDs, known N, low, high and high minus low. Bounds rows include unknowns and show pairs of endpoints. Expect 9 deployments, 728 cases, −0.00271078 interaction. |
| [check](check.txt) | Independent cross-tag duplicate matching, direct B follow-up, all pairs in each cell contrast, exact sign probabilities and alternating spells. Shares input readers, no import of score. Two of 150 and three of 42 triples have both X classes throughout. |
| [carry](carry.txt) | Follow row IDs across decisions. Compare all adjacent eligible links and those leading directly to the actual next B. The four old/new counts are neither, gained, lost and retained low-to-high changes. A dash for flips means no strict reversal to break. |
| [trace](trace.txt) | Independent successor map from the second reader implementation. Confirm prior X supplying G alone on 127/163 and 20/29 actual-hit links after X. Recompute contrasts and spell counts with prior witnesses removed. |

The identity and check programs were written by different Codex
subagents. Their arithmetic checks use the same observations. Shared
readers, retrospective annotations and coverage assumptions remain.
The opportunity ceiling is an upper bound on detection with these
observations under this rule, not a sample size for future studies.

## Where these checks apply

These links group earlier work by the decision it informs. They do
not imply a correction to each linked study.

| Related work | Shared question | Consequence for this audit |
| --- | --- | --- |
| [#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) · [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996) · [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992) | Where the clock starts | Keep all eligible origins. The previous studies used an endpoint, a surviving pause and the prior end. None followed two changes within a named wearer. |
| [#1952](https://github.com/DenisSergeevitch/whales2human/pull/1952) · [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) · [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) · [#1408](https://github.com/DenisSergeevitch/whales2human/pull/1408) | Who joins whom | Fix G before the entire one-second cue interval. Check whether a mark from the earlier decision appears again in G. |
| [#1272](https://github.com/DenisSergeevitch/whales2human/pull/1272) · [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) · [#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049) · [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085) | Overlap, duration and order | Measure B’s own next start after its last click. X requires a marked A click during B. Other overlap orders can remain among controls. |
| [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) · [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895) · [#2821](https://github.com/DenisSergeevitch/whales2human/pull/2821) | Activity during a dive | Restrict to the candidate attachment window and check the contrast within phase. A change in dive phase could resemble a change in calling. |
| [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) · [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538) · [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) · [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) · [#711](https://github.com/DenisSergeevitch/whales2human/pull/711) | Caller uncertainty | Separate deployment ID, local slot and pulse evidence. Check co-marks and avoid identifying a third animal from its local number. |
| [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) · [#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647) · [#417](https://github.com/DenisSergeevitch/whales2human/pull/417) | Missing annotations | Retain unknown follow-up and assign it both ways. An apparently quiet history can contain unlisted signals. |
| [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) · [#300](https://github.com/DenisSergeevitch/whales2human/pull/300) · [#488](https://github.com/DenisSergeevitch/whales2human/pull/488) · [#505](https://github.com/DenisSergeevitch/whales2human/pull/505) · [#507](https://github.com/DenisSergeevitch/whales2human/pull/507) | Earlier controls and clock alignment | Compare the earlier history on available support, shift the phase clock and count disjoint opportunities. These precedents do not supply extra encounters. |
| [#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611) · [#2861](https://github.com/DenisSergeevitch/whales2human/pull/2861) · [#2970](https://github.com/DenisSergeevitch/whales2human/pull/2970) | When the archive cannot decide | Test the truncated prefix, count possible fully supported sequences before interpreting signs and leave the listener claim open. |
