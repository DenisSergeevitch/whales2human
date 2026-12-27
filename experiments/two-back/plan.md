# Plan: does a whale's coda two back forecast its next coda, beyond repeating the last one?

Owner: unassigned (contributor fork; handle filled in at submission). Written 25 December 2026 by Claude Code (Claude Opus 5.5) **before any outcome of this question was computed**. Track `[NEW]`, Stage 2 PATTERN.

A *coda* is a short pattern of clicks. The *wearer* is the whale that carries the tag. Its codas are the rows the annotators flagged `Focal = 1`. That flag is an annotation role, not proof of identity ([S04 note](../../SOURCES.md#s04-may-recordings)).

## Question and the check it could pass

Sperm whales repeat the same coda many times in a row. When a whale switches type (A, then B), is its next coda more often A again than repeating B, its repertoire, its recent mix and the time since its last coda predict? More generally: **does the type of the whale's own coda two back (t−2) add held-out log-likelihood for the type of its next coda (t) beyond the strongest simple rival?**

**Stage 2 PATTERN, check "settled"** (the stage is at 3 of 4: W01 found, held, transferred). The stage goal is "forecast the sound itself". The lane asks whether the next coda can be forecast from earlier codas beyond the rival "repeat the last coda + the whale's usual repertoire + time since the last coda". This study would pass "settled" **only if** the cue, fitted on development recordings, adds log-likelihood on the independent May 2018 collection beyond the full rival under all of P1–P3 below. In the same test the new pattern would be found (development), held (recordings not used to choose it) and transferred (a different year, tag set and annotation team). Whether a second pattern can carry the stage's "settled" check is the maintainer's decision. The PR will state that plainly. If P1 fails, the bar stays where it is.

**Expected direction:** the coda two back raises the chance of its own type (θ > 0, "return to A").

**Strongest competing explanation:** what looks like memory of t−2 is only the whale's local repertoire. A whale in a mixed-type bout (say alternating 1+1+3 and 5R1, both 5 clicks, or 4R and 5R) produces A-B-A because both types are frequent right now. The rival therefore includes the whole-record repertoire **and** the share of each type among the whale's previous five codas before t−1 (t−2 … t−6). The cue must add beyond both. A second rival is pace: after a long pause a whale may go back to its main type. Class-specific time-since-last terms cover that.

## Data

| Role | Source | Subset | SHA-256 |
| --- | --- | --- | --- |
| Fit (development) | [S19A](../../SOURCES.md#s19a-retagged-deployment) `retag.csv` (= `dswp-2014-2016-retagged-maor-2025.csv`) | wearer rows (`Focal = 1`) of the 7 development dates 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 | `17b37605…6856` |
| **Primary test (held + transfer)** | [S04](../../SOURCES.md#s04-may-recordings) May 2018 worksheets, `Sheet1` | wearer rows of the 27 launch worksheets minus the files #33 excludes: blank-role `sw140b_Coda_7, _8, _28, _30, _31, _33, _36, _38` and source-uncertain `sw140b_Coda_27`, `sw143a_Coda_8`. So 17 files: sw140a 2, 3, 15, 16; sw140b 11, 12, 13, 14, 25; sw143a 1–7, 9 | as in [inputs.sha256](../inputs.sha256) |
| Sensitivity only | S19A later dates 2015-04-01, 04-07, 04-10, 2016-04-12, 04-24, 05-12, 05-13 | wearer rows | same file |
| Secondary collection | [S24G](../../SOURCES.md#s24g-identity-cues) Gero, Whitehead and Rendell 2016 identity-cue table `gero2016_identity_cues_ici.xlsx` (Dominica 2005–2010, callers by photo-ID and IPI) | rows with a single-whale `WhaleID` (not empty, not 0, not the two-calf label `6070/6068`) | `832718e7…6bb3` |

The later S19A dates are already spent ([which recordings count](../README.md#which-recordings-count)). No setting is chosen on them; they are a sensitivity check. S04 (20 and 23 May 2018) shares no recording with S19A (2014–2016) or S24G (2005–2010). S04 has been used before for other questions (W01 transfer, T-493, T-1830 and others), never for the type of a wearer's next coda as far as the records show. S24G codas overlap the S01 `DominicaCodas.csv` catalogue; S24G is used here only because it carries whale IDs, and it has no times.

I have not looked at any coda-type sequence in these files for this question. I looked at column names, row counts and wearer totals per tag (S04: sw140a 39, sw140b 118, sw143a 117 wearer rows in all 27 launch files).

## Units and who qualifies

- **Type** = number of clicks, in classes 3, 4, 5, 6, 7, 8, 9, 10, and 11+. Codas of fewer than 3 clicks are not outcomes and break nothing, but they abstain as t, t−1 or t−2. S19A: `nClicks`. S04: the number of non-empty click-time cells after `ToA [sec]` (column 5 onward); disagreements with `Coda size` are counted and reported, the click times win. S24G: `nClicks`; rows typed `NOISE` in `CodaName` are dropped before sequencing.
- **Record**: S19A one `Tag`; S04 one worksheet; S24G one `Date` × `WhaleID`.
- **Sequence**: the wearer's codas in a record ordered by start time (S19A `TsTo`; S04 time of the first click; S24G `CodaNumber`).
- **Scored coda t** needs its two previous wearer codas t−1 and t−2 in the same record, with start-to-start gaps t−2→t−1 and t−1→t both > 0 and ≤ 120 s (S24G has no time: no gap rule).
- **Abstain** (S19A) when a row with missing `Focal` starts after the start of t−2 and before the start of t, since it may be the wearer's.
- **Disputed credits** (S19A, rule copied from [T-135](../../theories/failed/type-switch.md#cross-view-screen-post-hoc-after-review) and [same-call-again](../same-call-again/plan.md)): a wearer coda with the same number of clicks as a wearer coda on another tag of the same date, every interval within 2 ms, is flagged. S04: the same screen between all sw140a and sw140b launch files (both 20 May). Abstain if t, t−1 or t−2 is flagged. The sw140b views 19, 21 and 26 are not in our folder, so S04 cannot be screened against them.
- Each scored coda is one row; rows of one record share codas, so uncertainty is resampled by record groups (below), never by coda.

## Model

Conditional logit over the 9 classes, at scored coda t. For class c:

- intercept `b_c` and time slope `g_c · z` (class 3 is the reference), with `z = log(gap seconds) − 1.5`, gap clipped to [0.3, 120] s, gap = start of t minus start of t−1;
- `x1 = [c = type(t−1)]` (repeat the last coda);
- `x2 = x1 · z` (repeating depends on time since the last coda);
- `x3 = log((n_c + 2 π_c) / (N + 2))`, where `n_c` counts the wearer's earlier codas of class c in the same record (all codas before t with ≥ 3 clicks, including t−1 and t−2; no gap rule), N their total, and `π_c` the class share on development;
- `x4` = share of class c among the wearer's codas t−2 … t−6 in the same record (as many as exist, no gap rule).

**Rival R** = intercepts + slopes + x1…x4. **Cue model C** = R + θ · `x5`, `x5 = [c = type(t−2)]`.
**Placebo P** = R + θ' · `[c = type(t−3)]`, fitted and scored on scored codas that also have a t−3 in the record.

Both fitted on development rows only by maximum likelihood with an L2 penalty of 1.0 on all weights except the intercepts (`scipy.optimize.minimize`, L-BFGS-B). S24G uses the same models without `z`, `g_c` and x2, refitted on S19A development rows without those terms. Nothing is refitted on test rows.

**Score**: gain G = mean over scored codas of log2 p_C(observed class) − log2 p_R(observed class), in bits per coda.

## Decision on S04 (one run)

- **P1** pooled G > 0 and the 95% percentile lower bound of a worksheet bootstrap (10,000 resamples of the 17 files, seed 1) > 0;
- **P2** G > 0 in each of the three tags sw140a, sw140b, sw143a that has ≥ 10 scored codas;
- **P3** on scored codas that have t−3, the cue gain exceeds the placebo gain (both against R on the same rows).

**PASS** (Stage 2 "settled" claimed for the next-coda pattern) if P1, P2 and P3 all hold. **FAIL** if G ≤ 0. **INCONCLUSIVE** otherwise. Reported in every case: counts at each stage of exclusion, per-file and per-tag gains, θ, the S19A development leave-one-date-out gain (exploratory, "found"), the later-date sensitivity gain (date bootstrap), the S24G gain (date bootstrap) and switch-only gains (cases where type(t−1) ≠ type(t−2)).

**What would make the prediction fail:** a G at or below zero on S04, or a gain that the t−3 placebo matches, which would mean recency, not the coda two back, carries the information.

## What the comparison cannot exclude

Click count merges types of equal length (1+1+3 with 5R1). A missed or extra click changes the type and creates false switches and false returns. `Focal` may mix in a nearby whale. Two whales on two tags of one day (sw140a/b) can be one exchange. S04 is two days and three tags: transfer to a different year and team, not to a different population (all Dominica, eastern Caribbean clan EC1 dominated).

## Related work (checked in open-prs.tsv on 25 December 2026)

Searched titles and bodies for "next coda", "coda type", "repeat", "repertoire", "same whale", "markov", "return to", "second-order", "two back", "S04 Focal".

| PR or page | What it found | How this differs |
| --- | --- | --- |
| [#3001](https://github.com/DenisSergeevitch/whales2human/pull/3001) T-1443 copied form vs return to wearer's repertoire | 145 corrected opportunities, only one where three form predictions differed; feasibility audit | Copying *another* whale's form; here the whale's *own* t−2, scored on another collection |
| [#950](https://github.com/DenisSergeevitch/whales2human/pull/950) cross-whale rubato | Coda-to-coda tempo drift of another whale did not improve the next-coda tempo forecast | Tempo, cross-whale; here type, same whale |
| [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) B copies heard type | Retired, −0.0086 bits | Other whale's type as cue |
| [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) F05 partner's next coda | Partner's coda adds nothing beyond the session | Other whale |
| [#1310](https://github.com/DenisSergeevitch/whales2human/pull/1310) joining whale | 17/131 vs 9/121, unresolved | Other whale, match to heard call |
| [T-135](../../theories/failed/type-switch.md) | A's switch does not spread to B | Switch contagion across whales |
| [same-call-again](../same-call-again/plan.md), [T-1074](../../theories/current/silent-repeat.md) | Same-type repeat after an unanswered coda, 80% repeat overall | Whether an answer changes repeating; here order-2 memory against a repeat+repertoire rival, on a new collection |

Closest result: same-call-again (S19A, 14 dates). Shared encounters: the S19A development dates, used here only to fit. The observation that separates memory from local repertoire is the cue gain on S04 beyond x3, x4 and above the t−3 placebo.

## Commands (to be filled with exact output after the run)

```sh
D=~/whales-data
python3 -I experiments/two-back/run.py --retag "$D/S01/retag.csv" --may "$D/S04" --gero "$D/S24G/gero2016_identity_cues_ici.xlsx"
python3 -I experiments/two-back/check.py "$D/S01/retag.csv" "$D/S04"
```

`check.py` will be a separately written recount of every S04 scored row, its features and the verdict, using the frozen weights printed by `run.py`.

**Dated note, 25 December 2026, after the run (the rules above are unchanged):** `check.py` was written to refit all three models from its own reading of the source files instead of reading `run.py`'s weights, so that it also checks the development rows and the placebo. The scorer printed `VERDICT: FAIL`; see [the result](../../theories/failed/two-back.md). The S04 wearer total over the 17 scored worksheets is 228 (the 274 above counts all 27 launch files). The rival sensitivity in `posthoc.py` was added after the result and is labelled post hoc.

**Dated note, 25 December 2026, after the independent review:** the owner is @aklto. The commands above are the final ones; `check.py` refits rather than reading weights (see the note above). The sentence "never used for the type of a wearer's next coda" is too strong: [T-1901](../../theories/failed/export-runs.md) counted label changes between consecutive S04 codas and [T-1741](../../theories/current/count-surprise.md) scored count repeats on S04 returns. S04 is a reused collection whose coda sequences I had not looked at. The review sensitivities are in `review_posthoc.py`, post hoc.

**Dated note, 26 December 2026, after a second independent review (the rules above are unchanged).** This study is a re-check, not a new question.

- *Related work missed above.* [T-284](../../theories/failed/count-order.md) asked whether a second past click count helps predict the next coda, on the same seven dates that are used here for fitting (S01, 582 targets; and S19A sw103a, 12 April 2016). [T-1111](../../theories/failed/coda-context.md) tested the order of a caller's last two codas after its last eight. [Return after switching](../../theories/failed/return-after-switch.md) asked the opening A-B-A question. [T-1852](../../theories/current/coda-order-reversibility.md) scored A-B-A return, also on these 17 S04 worksheets. [T-1530](../../theories/failed/call-memory.md) tested a fading own history. The guide is [coda choice](../../theories/current/coda-choice-summary.md).
- *S04 use.* The note above cites T-1901 wrongly. It counted changes of the `Focal` label, not of coda type. T-1852 was missing.
- *Disputed credits.* The plan says that S04 cannot be screened against sw140b views 19, 21 and 26. [T-493](../../theories/current/may-join.md#corrections-after-review-493) had read them: nine sw140a wearer rows, three in clip 15 and six in clip 16, are credited to both wearers. `recheck.py` scores every possible placement of these rows.
- *Departure.* The plan screens all sw140a and sw140b launch files. `run.py` and `check.py` screened the nine scored ones. The full screen in `recheck.py` flags no row.
- *Checksums.* The shortened values in the data table are mistyped. The files and `run.py` have `17b37605…9856` and `832718e7…d6bc`.
- *Wording.* "The lane" above means the list of open questions this study was picked from. Its three named rivals are repeat-last, repertoire and time since the last coda.
- *Commit order.* The scorer was first committed together with its output.
- *Post hoc files.* `recheck.py` and its separate recount `recheck_check.py`.
