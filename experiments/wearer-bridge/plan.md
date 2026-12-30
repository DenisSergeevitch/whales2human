# Does an excluded deployment still connect forecast folds?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

Closest is [T-1443 after #2709](../../theories/failed/wearer-heard-type.md#corrected-input-and-a-limit-on-copying), on exactly the same 14 Dominica dates. If deleting single-call sw114a before building folds disconnects SOPH's dates and matters to the forecast, putting back **only its metadata** will join two scored folds and change the fitted probability of at least one observed return. If the link is redundant or the training cells never interact, one of those checks fails.

I read the [choice guide](../../theories/current/coda-choice-summary.md), published counts and scores (145 of 155, eight groups, −.00207 bits per return), [original plan](../wearer-heard-type-plan.md), [correction](../heard-type-audit/plan.md), code, [ledger](../../SOURCES.md#which-recordings-overlap) and focal ID metadata before planning. No new scores yet. [#3993](https://github.com/DenisSergeevitch/whales2human/pull/3993) tests another selection and contrast. Here the question is what “held out together” covers. Distinct from [fixed counts](../../theories/failed/wearer-heard-type.md#holding-both-click-counts-fixed) and [how long a copying decision lasts](../../theories/failed/wearer-heard-type.md#when-the-decision-lasts). No fresh data, power claim, biological null or progress check. No change to a copying limit inferred from a different statistic.

## Inventory before filtering

[Assayag, Gero, Paradise & Diamant (2026), DSWP recordings, S19A](../../SOURCES.md#s19a-retagged-deployment), pinned CSV SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate dataset terms unclear, link only. Use all rows to map each tag to one ISO date in [the register](../../tools/encounters.csv), translating Hebrew March and May to 03 and 05. Stop for partial dates, inconsistent mapping or conflicting IDNs. Join whole dates sharing a Focal=1 IDN other than missing, 0 or 9999, transitively. These are confirmed table links only. Never infer identity from a role, IPI or an outside mark. Use neither S01 nor S06 events as additional observations. Keep all their views and excerpts together.

Hold each line out against the rest, including dates with zero cases. Codes are the register's dm suffixes.

- 106 (2014-04-16)
- 114 (2014-04-24), 100 (2015-04-10), 133 and 134 (2016-05-12 and 13) via SOPH 5979 (114a/100b), JOCASTA 5987 (114b/133a), LAIUS 5981 (100a/134a)
- 119 (2014-04-29), 091 and 097 (2015-04-01 and 07) via TBB 5759
- 061 (2015-03-02)
- 078, 085, 090 (2015-03-19, 26, 31) via FORK 5151
- 103 (2016-04-12), 103a UNID. Retain separately only to compare the same cases
- 115 (2016-04-24)

Compare leave-one-date-out, #2709 (drop 114a and blank-Focal 133b **before** linking), and complete inventory. Count test cases with a training date linked in the complete graph, and separately with their own **scored** wearer in training. Losing a bridge need not mean seeing the same scored animal twice. Compare both fitted probabilities on each case at absolute tolerance 1e−12 and decompose the change in gain by date. Expect less gain if related training histories helped. Zero or positive change refutes that direction. Retain even tiny changes. A categorical consequence needs a change of sign or frozen decision.

Repeat the complete graph dropping all cases of unknown wearers (103a, 133b), then separately assigning 103a to each other component in turn as a stress test. 133b has no focal labels and no targets. As a shared social context check on known wearers, also connect dates sharing any focal Unit except blank/ZZZ. This cannot exclude unknown companions or account for all bout state.

## Exact replay of the [corrected selector](../heard-type-audit/audit.py)

Keep Focal 1.0 (wearer B) and 0.0 (putative A), except 114a and 133b. Within tag sort by TsTo, stable in file order. End = start + Duration, seconds on that tag, no clock shift. For consecutive B marks P then X with 1 ≤ start X − end P ≤ 20, choose H, the last A by start strictly after end P and ending by start X − .5. Skip if none or any A starts before X and ends after X − .5. Require all three guy_coda_type labels. Classes are 1+1+3, 5R1, 4R2, 10i, 5R2, remainder. At X onset predict X class using P or P and H. This conditions on listed returns, including retrospective roles and segmentation. Do not feed X's class, duration, later marks or later exclusions into this prediction. As a check mutate the current target and later cue with training fixed. Physical arrival, independent voices, echoes, missing surface annotations and actual hearing are unresolved.

Apply [attachment estimates](../behaviour-labels/deployments.csv) (SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee). Require P start ≥ on and X end ≤ off for that year/tag. Reject if P or X matches a focal row on another tag that day or H matches a same-tag focal within 2 s of its start. Match = equal click count and every corresponding ICI through min(count−1,40) within .002 s. Reproduce this historical screen unchanged. Separately drop cases where P or X also has a focal counterpart in [the paired views](../../tools/coda-pairs.md) or P start through X end spans a [clock break](../../tools/known-faults.md) (091a 6432, 078c 16346, inclusive). No cross-tag clock comparison, notebook, audio, pulse inference or correction of individual click labels. Other duplicate clicks, gaps, uncertain attachment and competing sources limit interpretation to annotations.

## Score and falsification

Fit from the remaining cases only. For each class c, M0 = (n(P,c)+1)/(n(P)+6), M1 = (n(P,H,c)+5 M0)/(n(P,H)+5). Average log2(M1(X)/M0(X)) over returns, also equally over nonempty folds. Give component scores and range after deleting each whole component and refitting. Report changed cases and both losses. Check the original and complete splits with #2709's rule. Shuffle H within tag in sorted tag/time order 2,000 times (Python Random 20261222, fresh copy per draw, refit), p = (1 + number at least observed)/2001. Negative control on both sides restricted to cases with a typed first A starting in (X start, X start + 10 s], refit replacing H by this later type versus actual H. Fail if pooled gain ≤ 0 or p > .20. Support requires positive gain, p ≤ .05, positive gain in at least two thirds of folds with ≥20 cases and beating that placebo. Otherwise inconclusive. This shuffle may disrupt local bouts.

Run `python3 -I experiments/wearer-bridge/check.py "$CSV"` on the external pinned file. Require #2709's published counts and rounded score before interpreting comparisons. Independently rebuild the fold membership and losses using a second calculation. Retain every failure and name any disagreement.
