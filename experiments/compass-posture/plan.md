# Both angle faults repaired together: three heading-dependent studies rerun

@Introvert7x with an agent · January 2027 · audit of records, no new claim about whales
Cross-links: [T-2104 compass repair](../../discoveries/compass-repair.md), [compass audit T-2118](../compass-audit/README.md), [posture audit T-2669](../posture-audit/README.md), [affected uses](../affected-uses/README.md)

## Why

The [compass audit](../compass-audit/README.md) reran published programs with the compass repaired and left the drifting posture and the depth faults as published. The [posture audit](../posture-audit/README.md) did the reverse, and its limits section names the gap: of the 39 pages with a tested command that read the heading of `sw14_106b`, `sw14_114b` or `sw14_119b`, **"Nobody has repaired both faults together."** Meanwhile [tools/s06.py](../../tools/s06.py) (T-2428) repairs all four known fault kinds in one reader, and its page asks a new study to say in its plan which repairs it uses. The [affected-uses ledger](../affected-uses/README.md) invites a note when a study is checked.

This reruns three heading-dependent studies through that reader with **both** angle faults repaired at once — compass and posture — and reports each study's own decision number under six modes:

| Mode | `S06_REPAIR` | `S06_COMPASS` |
| --- | --- | --- |
| published | `none` | – |
| compass-acc | `compass` | `acc` (the reader's default blame) |
| compass-mag | `compass` | `mag` |
| posture | `posture` | – |
| both-acc | `compass,posture` | `acc` |
| both-mag | `compass,posture` | `mag` |

Depth faults and tag ends stay as published in every mode, as both audits kept them, so a change between modes has one cause. The posture repair turns all five fields together (the reader's posture mode); [tools/s06.md](../../tools/s06.md) verified it equals `turned.py whole` on eight published commands, one of them `turn-reversal-placebo/score.py` itself.

## The three studies and their rules, fixed before any run

| Study | Command | Tags read | Faulty among them |
| --- | --- | --- | --- |
| T-1938 [caller's own turn](../../theories/current/caller-own-turn.md), development dates | `experiments/caller_own_turn.py --retag $D/S01/retag.csv --tags $D/S06 --dev` | 106a/b, 114a/b, 119a/b, 061b, 078a/b/c, 085a, 090a/b | 106b, 114b, 119b |
| T-800 [intervening rhythm](../../theories/failed/intervening.md), both panels | `experiments/intervening.py $D --panel early --details` and `--panel later --details` | early 106a, 114b, 119a, 061b, 078a; later adds 085a, 090a | 114b |
| T-103 [placebo audit](../../theories/failed/turn-reversal-placebo.md) | `experiments/turn-reversal-placebo/score.py $D/retag.csv $D/S06` | 119b, 061b, 078a, 085a, 090b, 106a, 114b | 119b, 114b |

Their frozen decision rules, as the pages state them:

- **T-1938, development date.** The cue C1 frozen on the seven development dates must gain above 0 there; the plan keeps the cue even below 0 and asks that it be reported (the page says so after both single repairs). Published **+0.1291**; compass audit: **−0.5576** under either blamed sensor, verdict unchanged. Posture-only and combined values do not exist yet. The `--held` command needs ten tags this run does not hold, so it is out of scope.
- **T-800.** The first plan required **at least 2% lower error in both panels** (early and later), a positive interaction and successful controls. Published **−3.31% early, −2.88% later**, retired. Compass audit: **−7.01 / −3.23**, retired. Posture audit: **+0.57 / −3.55**, retired. Combined does not exist yet.
- **T-103 placebo.** The frozen outcome support requires **at least 10 reversals of each outcome on both sides**; below that the gate stays inconclusive. Published: 77 matched pairs over five dates, **7 real and 16 pseudo reversals**, equal-date saving −0.001229, contrast +0.000135, inconclusive. Posture audit: 6 real and 12 pseudo, same verdict. **No compass value exists for this program in either audit**; it is not in either command list.

Why these three: every S06 file they read is held locally and hash-checked below; all three stand in the posture audit's `old_heading` list; none is in [compass-repair/replays.csv](../compass-repair/replays.csv); and T-103 placebo fills a command both audits missed.

## Reproduction targets

The `published` mode must print the page numbers above before any repaired number is read. If one does not, the run stops and the difference is reported without interpreting the repaired modes.

## Inputs, verified before any run

- [S06](../../SOURCES.md#s06-depth-and-posture) v2 (Jacobs et al., Mendeley Data v2, 6 February 2024, CC BY 4.0): the 13 `prh` files of the three studies, SHA-256 checked against [experiments/inputs.sha256](../inputs.sha256) and the programs' own pins. `sw14_114aprh10.mat` was fetched from the Elsevier host SOURCES.md documents (file id `87bdfe13-8dc0-432e-b42e-3bb074bdac2e`); its hash `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51` equals the pin in `caller_own_turn.py` and in `inputs.sha256`.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, revision `aab40e2`), `retag.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, verified. The same file serves as `retagged/codas.csv` for `intervening.py` (its pin is in [pulse_turn_5s.sha256](../pulse_turn_5s.sha256)).
- All inputs stay outside the checkout, in a local directory `$D` named on the command line. No source row, sample or trace is published; the programs print counts, scores and locators only.

## What would count as a result

- A **verdict change** under `both-*` against `published`, by a study's own rule. Expected: none of the three flips — T-800 is retired under each single repair already (its later panel loses in all of them), T-1938's development cue is reported-negative under the compass repair whichever sensor is blamed, and the placebo gate is already below its support. The combined runs say whether the two corrections pile up, cancel, or leave the answer where each alone left it.
- **New numbers**: the combined decision value of each study, and the first compass-only values of T-103 placebo, which no audit has printed.
- A **reproduction failure**: reported as such, without reading the repaired numbers.

## Power and uncertainty

These are audits of records, not new claims about whales, and the samples are small: 13 tags over seven development dates (T-1938), 24 trials per panel (T-800), 77 matched pairs over five dates (T-103 placebo). Where the single repairs have been measured they move the decision numbers by more than one date's spread (for instance T-1938's cue gain crosses zero between +0.13 and −0.56 on the compass repair alone), so the combined runs are informative about which correction binds and whether the two interact; they cannot establish an effect. The posture repair jumps where a repaired stay begins or ends; a window that crosses such a jump carries the audit's known caveat, and the six verdicts that changed under posture alone were re-run without those windows. No progress-bar check is claimed: this touches no discovery row.

## Stopping rule

One round, six modes, four commands, 24 runs. If a verdict changes, the page owner is told and the change is recorded in the three ledgers ([DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md), [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md)) and as rows in [affected-uses/notes.csv](../affected-uses/notes.csv); no theory page is edited by this PR beyond the records it must update. If nothing changes, the numbers still go into `notes.csv` and the summary table, as the affected-uses page invites.