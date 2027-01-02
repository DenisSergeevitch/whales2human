# T-5708 · Station-level heterogeneity of coda click-count in S01-Dominica (OPEN — exploratory)

> **Framing (2027-01-02, review @DenisSergeevitch):** the `sw106` contrast is a **single selected date** — 2014-04-16 — carrying **two different tags** (`sw106a` FRUIT and `sw106b` SOURSOP; [`experiments/same-call/output.txt`](../../experiments/same-call/output.txt) lines 4 and 20). It is not a random sample of stations, and the `Whale` column is a within-recording role local to each deployment (AGENTS.md: «A role number is local to a deployment»), so no identity control is claimed below.

- **Status:** `OPEN` — exploratory observation on the reused `S01` table. Not a pre-registered forecast; no listener claim; the annotation-artifact reading below is a hypothesis with internal evidence, not a finding.
- **PR:** [#5708](https://github.com/DenisSergeevitch/whales2human/pull/5708)
- **Frozen plan:** [`experiments/sw106-station-nclicks/plan.md`](../../experiments/sw106-station-nclicks/plan.md)
- **Verifier:** [`check.py`](../../experiments/sw106-station-nclicks/check.py) (`CHECK_PASS`; exact two-sided Fisher by `math.comb`, permutation by `random` with a fixed seed, chi-square and two-sample KS by scipy 1.18.1, stdlib fallbacks printed when scipy is absent; since the 2027-01-02 review the script also self-checks the equal-count `TsTo` deciles, the station-rank p, the tag-level split and the known-faults tag-off counts)
- **Dataset & earlier looks:** Reused `S01` (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, 3,840 rows; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier click-count work on the Dominica family exists — T-4792 / T-4794 / T-4866 (S19A 5-click ICI-vs-duration), T-4185 (S02 click-count-vs-mean-ICI) — but none compares the click-count *distribution* across recording stations. @SeiOkami's [#4967](https://github.com/DenisSergeevitch/whales2human/pull/4967) already dropped `sw106a` from its development dates without naming a click-count reason; this page supplies that reason.

## Plain-language summary

On the pinned S01-Dominica dialogue table, the share of 5-click codas is **38.9%** on 2014-04-16 (`sw106`, 68 of 175 rows: FRUIT 43/107 = 40.2%, SOURSOP 25/68 = 36.8%) against **78.6%** at the other twelve stations (2,881 of 3,665). Row-level tests on this contrast: exact two-sided Fisher **p = 3.1254e-28** (odds ratio 0.173), station × 5-click chi-square **p = 3.049e-65** on 12 degrees of freedom, two-sample KS **p = 8.668e-08**, and a 20,000-draw row permutation that places the observed share below every random 175-row subset (0/20,000). **These p-values assume independent rows, which the data violate** — codas are clustered by date, by tag and by station, and zero of 20,000 draws does not imply p = 0. The structure-preserving headline is the station rank: `sw106` is the unambiguous minimum of the thirteen stations (next lowest is `sw115` at 64.4%, a 25-point gap), one-sided rank p = 1/13 = **0.077**, two-sided 0.154. Both tags on 2014-04-16 are low (40.2% and 36.8%), which points at a session/date-level effect rather than one whale.

Three rival explanations were examined after the 2027-01-02 review; one is withdrawn, one is left open, one holds only with a caveat:

1. **Whale identity — withdrawn as a control (review point 2).** The `Whale` column is a within-recording role number, local to each deployment (AGENTS.md: «A role number is local to a deployment»; role sets differ across REC codes — `sw097` carries roles 1–2 only, `sw061` roles 1–9). Comparing «role 1 at sw106» against «role 1 elsewhere» therefore compares different individuals: the earlier per-role Fisher p-values (W1 47.06% vs 83.80%, p = 1.022e-13; W2 23.19% vs 74.46%, p = 5.120e-18; W3 58.82% vs 78.71%, p = 0.0697, n.s. at n = 17) are descriptive role-label contrasts, not identity controls. Name-level matching exists in the same-call output (FORK spans 3 dates, TBB 3, JOCASTA 2, LAIUS 2), but every cross-date name sits on a high-share date (74.6–96.1%); none on 2014-04-16. S01 itself carries no name column, so a real identity test needs the S19A/S06 views.
2. **Time within recording — left open (review points 3–4).** An equal-count decile binning of `TsTo` across all stations now runs inside `check.py` and is self-checked: shares run 64.1–88.0% with the highest-`TsTo` decile at 82.3% — non-monotone, so a simple late-in-recording drift does not explain `sw106`. But the within-date time effect is not flat where it can be checked: within `sw106a` role 1, the 25 rows at or before the known-faults tag-off threshold (30,625 s; [`tools/known-faults.csv`](../../tools/known-faults.csv) line 18: 25 of the 50 wearer codas stand after it) are 28.0% 5-click (7/25), while the 25 rows after it are 60.0% (15/25). Threshold sensitivity is negligible (30,633/30,655 s → 25/24 rows). This reversal is reported as an open within-date effect, not explained away.
3. **A simple 5→4 click drop.** If `sw106`'s 4-click codas were truncated 5-click codas, their duration should sit at or below the 5-click codas. It sits *above* them: median duration 1.063 s for 4-click against 0.805 s for 5-click at `sw106` — the opposite of the usual more-clicks-longer order, and opposite to `sw061` where 4-click and 5-click medians are equal (0.944 vs 0.946 s). The first inter-click interval is tighter within `sw106` than between its own 4- and 5-click codas (5-click median ICI1 = 0.23156 s against 0.362 s for its 4-click codas), but the earlier claim that this was «tighter than at any other station» was wrong (review point 5): three stations sit below it — `sw097` 0.08655 s (n = 37), `sw091` 0.08861 s (n = 216), `sw115` 0.09965 s (n = 29) — and `sw106` is the 4th-lowest of 13.

## What the numbers do and do not show

The 2014-04-16 contrast is real on this table — both tags are low, and `sw106` is the minimum of thirteen stations — but its *cause* is open, and the row-level p-values overstate the evidence under date/tag clustering. The inverted duration order at `sw106` is consistent with a detection or annotation difference at that station — for example a click-count threshold that splits long codas differently, or a different annotator — but it is equally consistent with a genuinely different local repertoire or session condition. One station of thirteen cannot settle a species claim, and the missing-annotation-is-not-silence rule applies: `sw106` may simply be a noisier or shorter-coverage site.

## Why this matters for the cross-ocean question

The aggregate "77% of Dominica codas are 5-click" is a pooled average over thirteen stations whose 5-click shares run from 38.9% to 96.1%. If any ocean catalogue contains a station-level anomaly like `sw106`, a cross-ocean comparison of the 5-click mode shape would be comparing a mixture, not a stereotype. The cross-ocean test must therefore be run *within station*, not only on pooled codas. This page is the S01 half of that caution.

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** `sw106` is a genuinely different acoustic site (shallower, noisier, different clan in residence), so its click-count distribution reflects different whales or different propagation, not an annotation artifact.
- **Next decisive test:** cross-check the 2014-04-16 pair against the S06 depth/posture table — S19A is a *reannotation of shared recordings*, not an independent collection ([`tools/encounters.csv`](../../tools/encounters.csv) shows `S01:106a/b`, `S19A:106a/b` and `S06:106a/b` all on 2014-04-16; AGENTS.md: «A new filename or annotation team alone cannot establish independence»). If the low 5-click share collapses once depth, focal role and tag attachment are held fixed in S06, the artifact reading wins; if it persists, the site/session reading wins. A name-based identity mapping across the cross-date names (FORK, TBB) is a secondary test. A second station with the same inverted duration order would raise this from observation to pattern. The S19A OSF download remains blocked (HTTP 500 on all routes); the cross-ocean within-station test stays frozen until it serves files.

## Review response (2027-01-02 · @DenisSergeevitch)

All seven review points were independently verified against the pinned S01 table (SHA-256 `1856c8bf…15da2`) before the revision:

| # | Review point | Verdict | Where fixed |
| --- | --- | --- | --- |
| 1 | `sw106a`/`sw106b` are different tags (FRUIT/SOURSOP) on one date | Confirmed exactly (`same-call/output.txt`:4,20) | Title framing; summary; tag split self-checked in `check.py` |
| 2 | `Whale` role is deployment-local → no identity control | Confirmed (role sets differ per REC code) | Claim 1 withdrawn; S19A reframed as reannotation |
| 3 | `coda-after-tag-off`: 25 of 50 wearer codas after 30,625 s; 7/25 5-click | Confirmed exactly; the 7/25 pre-threshold count derived below | Claim 2; four tag-off self-checks in `check.py` |
| 4 | `check.py` parsed `TsTo` without binning | Confirmed; the decile claim was arithmetically correct (64.1–88.0%, top 82.3%) but uncovered | Equal-count decile block implemented + self-checked |
| 5 | «Tighter than any other station» ICI1 claim false | Confirmed false (three stations lower) | Claim 3 corrected |
| 6 | 43/107 and 25/68 reproduction | Confirmed exact tag split of 68/175 | Tag split added to page + `check.py` |
| 7 | 0/20,000 does not imply p = 0; row draws break groups | Confirmed methodologically | Station-rank p = 1/13 as structure-preserving headline; row-level p-values labeled independence-assuming |

## Reproduction

```bash
D="$S01_DIR"   # directory holding sperm-whale-dialogues.csv, SHA-256 1856c8bf…15da2
python3 -I experiments/sw106-station-nclicks/check.py --data-dir "$D"
```

Expected tail: `CHECK_PASS`. The script verifies the input SHA-256 first and refuses to score a table that differs from the pin. Exact Fisher p-values are computed with `math.comb` over the full hypergeometric (no scipy required for the headline numbers); scipy 1.18.1 supplies the chi-square and KS p-values, with an asymptotic fallback printed when scipy is absent.