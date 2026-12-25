# Overlap audit on 21 December 2026

Compared main at 9fd51e0, the most recently updated 100 open and 100 merged
PRs, then targeted body searches including orientation, OTAB, magnetic field,
mounting, tag position, rotation and the paired channel names. After a refresh,
308 distinct records were screened across the searches. This is a bounded
check of searchable descriptions and the linked main results. Unpublished
work and text confined to other diffs may be missed.

| PR and status when checked | Source overlap and question | Metric and control |
|---|---|---|
| [13](../../theories/failed/recipient-turn.md), [39](../../theories/current/fourth-turn.md), merged | Early S06 and 103a, S01 or S19A. Does tempo anticipate rotation? | 10 or 5 s net direction error against prior movement, shifts or matching |
| [90](../../theories/failed/alignment.md), merged | Three paired S06 dates plus 091. Do body axes converge? | Joint angle change, history and single-wearer decomposition, assumes stable orientation |
| [427](https://github.com/DenisSergeevitch/whales2human/pull/427), open | 21 S06 files with S19A. Do pitch delays recur in a magnetic projection? | Joint cycle delay against matched times and prior-only calibration |
| [453](https://github.com/DenisSergeevitch/whales2human/pull/453), open | 12 S06 tags, S19A. Does pitch convention alter turn-path forecasts? | Reconstruction of Aw and Mw, predicted rates versus earlier matches and persistence |
| [531](https://github.com/DenisSergeevitch/whales2human/pull/531), open | 14 S06 tags. Is quiet pressure a release indicator? | Later depth crossings after flat pressure, prior ascent and earlier controls |
| [551](https://github.com/DenisSergeevitch/whales2human/pull/551), [567](https://github.com/DenisSergeevitch/whales2human/pull/567), open | Reused early S06 wearer tags, 103a for 567. Do turns depend on acoustic timing? | Within-exchange net rates or bank and turn coincidence versus earlier windows, history and time controls |
| [758](https://github.com/DenisSergeevitch/whales2human/pull/758), open | Ten S06 dates. Do earlier starts predict properties of the next sensor-frame rotation? | Combined A/M direction, cancellation and retention versus history, persistence and shifted runs |
| [800](https://github.com/DenisSergeevitch/whales2human/pull/800), [849](https://github.com/DenisSergeevitch/whales2human/pull/849), open | Turn after annotated openings on S06, or feasibility on five reused dates | Five-second direction forecast with activity controls, or fixed section margins without a motion test |
| [828](https://github.com/DenisSergeevitch/whales2human/pull/828), [845](https://github.com/DenisSergeevitch/whales2human/pull/845), [848](https://github.com/DenisSergeevitch/whales2human/pull/848), open | Historical Dominica or Hellenic repertoires | Type coverage with one vs two reference dates and recording-name constraints |
| T-904 · [#904](https://github.com/DenisSergeevitch/whales2human/pull/904) | S06 alone, 27 files. When does the applied conversion vary, and how selective is a blind persistence flag? | Same-time paired copies, fixed vs stale conversion, sharp unaltered movement, pressure reversals and whole-date sensitivity |

No inference that the forecasts above are invalid. Our 10 and 39 s comparisons
use different endpoints and windows from those PRs. No other branches were used.
