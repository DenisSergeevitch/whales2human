# Which recordings can show an older rhythm?

T02 [#1240](https://github.com/DenisSergeevitch/whales2human/pull/1240)
· @Nafarion with OpenAI Codex · 22 December 2026

Screened the [source ledger](../../SOURCES.md#which-recordings-overlap)
at `ab31854e2`, including entries below the credit instructions,
the [manifest](../inputs.sha256) and [recording rules](../README.md#which-recordings-count).
The 185 second-level headings include 178 starting with S, with
cross-references, methods and repeated IDs. They do not count datasets.
The screen used descriptions and existing audits for the full ledger.
We checked bytes and fields of the finalists below. No claim to have
downloaded every recording or ruled out new annotation of raw sound.

Require ordered social codas on one clock with per-click timing and
an assignment spanning **two A and two B starts**. Use full supplied
excerpts. Do not join across files. Labels must carry more information
than the timing rule under test. No independent pair identification
survived this audit. The [test](plan.md) is conditional on local labels.

## Scored views

One view per date in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and separate reannotations by [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
Field work by the Dominica Sperm Whale Project. Counts below precede
quality screens. Analysis uses REC, Whale, TsTo, nClicks and ICI fields.
The six S01 dates from April 2015 onward and alternate same-day tags
are excluded. Prior exposure includes [#1224](../onset-order/lead.md)
and [#272](../../theories/failed/duet-history.md).

| Date | View | S01 rows | S19A rows | Use |
| --- | --- | ---: | ---: | --- |
| 2014-04-16 | 106a | 107 | 105 | Development, alternate |
| 2014-04-24 | 114b | 50 | 50 | Development, alternate |
| 2014-04-29 | 119b | 94 | 94 | Development, alternate |
| 2015-03-02 | 061b | 1284 | 1270 | Development, alternate |
| 2015-03-19 | 078a | 185 | 182 | Development, alternate |
| 2015-03-26 | 085a | 436 | 427 | Development, alternate |
| 2015-03-31 | 090a | 334 | 333 | Development, alternate |
| 2016-04-12 | 103a | — | 134 | Later, previously studied |

S19A has 3,933 file rows vs 3,840 in S01. Use the #1224 reader,
including collapsing zero intervals in the alternate view. Omit
sw061b002_14375, sw085a001_1109 and sw085a002_9376 (239 rows in
total) because declared marks are incomplete. Never add these alternate
views to the primary sample. The same wearer appears on 078a and 085a.
S81A, S91B, SP1, S-B25, S06 tag movement and S07 crops cannot create
independent replications of the same events.

[Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../../SOURCES.md#s04-may-recordings)
supply 27 selected May worksheets, after the launch list excluded
three overlapping views. For 2018-05-20 take 140a sheets 2, 3, 15, 16
and 140b sheets 11–14 and 25. For 2018-05-23 take 143a sheets 1–7
and 9. Check all hashes. Eight blank-role sheets lose 243 rows.
Exclude disputed 140b_27 and 143a_8 (116 rows) following #272.
The remaining 399 rows include single-role sheets. The clock is the
first sheet's click timestamps. Focal zero can group several whales.
These are two separate date checks on known material.

## Exclusions

- Inspected pinned CSV headers and row counts. The historical S01
  DominicaCodas table (8,719), [Pacific S02](../../SOURCES.md#s02-pacific-codas)
  (24,237) and [Galápagos S03](../../SOURCES.md#s03-galapagos-codas)
  (687) lack the required within-recording start clock. Preserve
  uncertain dates in the exclusion. After scoring, also verified the
  [S28V](../../SOURCES.md#s28v-caribbean-repertoires) FULL and
  [S782M](../../SOURCES.md#s782m-mediterranean-dialects) headers against
  their ledger digests. Social unit and file fields cannot reconstruct
  the ordered pair. Neither file informed prediction.
- [Birth S05](../../SOURCES.md#s05-birth-encounter) has 5,731 rows
  in 17 segments on 2023-07-08. SegmentWhale is recoverable from order
  and timing ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)).
  [S62R](../../SOURCES.md#s62r-remote-codas) remote openings and
  [inferred listeners](../../theories/current/remote-join.md) lack
  persistent assignment of both roles. No score on constructed identities.
- S272S provides selected transitions. Mauritius S506M lacks caller
  alignment. S1133G has [tentative overlapping groups](../../theories/failed/long-partner.md).
  S130 sparring, S147M field accounts and S249M pulse measurements
  supply no verified four-start coda stream for this target.
- For S08, S09, S07 and historical localizations see the
  [recording search](../lead-runs/search.md). Other audio, array,
  clip and survey entries need new source assignment or boundaries.
  Feeding buzzes, search trains, dive tracks, deployment inventories,
  model summaries, methods and contextual studies lack the required
  role-labelled social coda histories. No negative labels from gaps
  in coverage.

See [source credits and terms](../../SOURCES.md). S01's repository
and S04's worksheets have no clear separate table license. S19A's
repository license is Apache 2.0, separate dataset terms unclear.
No originals redistributed. Follow the [replay](../README.md#older-rhythm)
for the pinned analysis inputs.
