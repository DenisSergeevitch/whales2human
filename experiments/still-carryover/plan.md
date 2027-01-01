# Can earlier calls already be in the movement forecast?

1 January 2027 · T-5072 · @AlexandrYZ with OpenAI Codex · base 47591619f2

Closest is [#5159](../../theories/failed/still-bouts.md) on exactly the same 38 still-tag forecasts over six Dominica dates below. If the projected trend already includes part of a descent driven by earlier calls, subtracting that part and adding the unfinished descent should beat both trend alone and the same calculation using wearer-labelled history.

This is an exploratory forecast audit. We saw the parent's losses, dates, cases and related work before choosing it. No reserved encounters, training, new listeners or progress check. It can resolve whether the failure of a constant step extends to a rule that can even **reverse** the adjustment in dense exchanges. [#5410](../still-reference/) changes matched references, [#5417](../rise-prefix/) inspects earlier movement and [#5532](https://github.com/DenisSergeevitch/whales2human/pull/5532) checks call order. Here the change is to the forecast on fixed cases. Reviewed LOG, SOURCES, 276 open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) including the January register. No new synchronized cohort identified for this test. See the [movement guide](../../theories/current/listener-summary.md).

## Frozen inputs and opportunities

Use all and only role 0 case rows in [result.txt](../still-bouts/result.txt) from @stanislavliepa, with printed trend b and change y in metres (deeper positive). Use [verify.txt](../still-bouts/verify.txt) for an independent list. These fixed summaries are the movement input. No MAT replay or re-pairing. Under [parent rules 2–3](../still-bouts/plan.md#rules), 30 s of covered prior depth within 10–400 m and 2 m range, then first eligible end per label per tag and at least 60 s since last selection, with covered next 30 s. The parent checks attachment, pressure faults, sample rates and skips. No use of angles, surface labels or absolute clocks.

| Deployment date | S19A tag suffix and S06 view (number of targets) |
| --- | --- |
| 2014-04-29 | 119a (1), 119b (1) |
| 2015-03-02 | 061b (7) |
| 2015-03-19 | 078a (3), 078b (1), 078c (1) |
| 2015-03-26 | 085a (15) |
| 2015-03-31 | 090a (4), 090b (2) |
| 2015-04-10 | 100b (3) |

All reused, grouped by deployment date including simultaneous views. Ignore printed dates, S01 copies, other tags and all other days. [Original files and hashes](../still-bouts/README.md#inputs). Read the linked [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Freeze all repository inputs at base above. Join by CSV line (header 1), require same Tag and Focal. Use exact decimals TsTo + Duration, no offset. At listed end t assume the complete row and earlier ends are available. Abstain if [deployment limits](../behaviour-labels/deployments.csv) do not cover t−60 through t+30 (on inclusive, off exclusive), or 078c reaches 16346 s. A missing join or changed digest stops scoring.

Focal 0 suggests another caller A, 1 the tag wearer B whose depth is measured. [Labels may reflect level](../../theories/current/caller-label-summary.md). No inter-tag matching, individual tracing, raw sound, validated arrival, delay bound or proof B heard A. This is a prediction from listings on one recorder. A gap may be missing annotation. Count every earlier end s with t−60 < s < t, on the same Tag, nClicks ≥ 3, Focal 0 for primary, 1 for decoy. Include unselected rows regardless of movement and bout. Never use a later mark. Only the index row counts at t.

## Rule and ways to lose

Project b = depth(t) − depth(t−30) forward to predict y = depth(t+30) − depth(t). Suppose each other-labelled end adds h = 2 m uniformly over 30 s and then holds that increment. Both constants come from #5159. Superpose increments, assume no additional future cues. For each earlier end take its 30 s interval starting at s. Sum seconds overlapping [t−30,t] as P and [t,t+30] as F. Earlier calls contribute hP/30 to b but hF/30 to the next change. Forecast b + hC with C = 1 + (F−P)/30. For the decoy replace earlier calls only, keeping the current trigger. Also compare #5159 (C=1) and a saturation challenge in which simultaneous effects never stack (C=1 minus the fraction of the preceding 30 s covered by the union of earlier other intervals, since the next interval is fully covered). No earlier call gives C=1 for all. Two earlier other ends at ages 30 and 45 s give C=−0.5 versus saturation 0 and decoy 1 if no wearer marks. Check these and invariance to future and tied rows.

Primary score is reduction in absolute error versus b. Average equally within tag, then tags within date, then dates. Show every case, dates and all single-date omissions as sensitivity, including loss of 26 March. Under 20 cases or four dates is inconclusive. At that floor nonpositive mean gain fails. A candidate must beat trend and decoy overall and under every date omission, and beat both on a sensitivity run dropping targets and history marks listed in [suspect rows](../s19a-rows/rows.csv) or either line column of [shared clicks](../../tools/shared-clicks.csv) or [duplicate views](../../tools/coda-pairs.csv) for S19A, with the same floor and no replacement. Otherwise unresolved. This checks a specified predictor, with no inference of an absent response.

Challenge the fixed size without fitting a new forecast. Bound best possible improvement on these outcomes for **any** common h ≥ 0, separately for additive and saturation. Absolute loss is convex and piecewise linear. Evaluate zero and every positive breakpoint (y−b)/C for nonzero C, reporting the smallest minimizer. Compare the right derivative at zero and repeat by date omission. Hindsight only. Independently recompute primary coefficients, losses and bound from line locators. Run from root with Python 3.9+ standard library:

```sh
python3 -I experiments/still-carryover/score.py "$CSV"
python3 -I experiments/still-carryover/check.py "$CSV"
```
