# Pacific coda types on held-out encounters: an uninformative re-check of Hear · transferred

Owner @aklto, with Claude Code (Opus 5.5). [Plan](plan.md), committed 3
minutes 49 seconds before the results commit (see [Timeline](#timeline)).
Data: [S02](../../SOURCES.md#s02-pacific-codas) (Hersh, Gero, Rendell,
Cantor, Weilgart and colleagues), SHA-256 `96bbf264…acf`, which matches
`experiments/inputs.sha256`.

**Planned verdict: BROKEN, and it stays recorded.** The #1948 template rule
scores 0.7515 on unseen Pacific encounter blocks, below the plan's 0.80
break line.

**Reading after independent review: the test was uninformative.** The
rule's own in-sample ceiling on S02 is 0.7836, below the 0.80 bar. That bar
was copied from #1948, where the same rule scored 0.9775 in-sample on
Dominica. It was never set against this rule's fit to S02. With perfect
transfer the rule would still score about 0.78 on held-out codas (0.7792 to
0.7809 on random coda folds that split encounters). The planned test would
therefore almost surely print BROKEN whether or not the types transfer. It
cannot separate "the types fail to transfer" from "this rule fits S02's
types poorly". 0.80 was not strictly out of reach: the in-sample
block-bootstrap interval is 0.7547–0.8096, and one fold's training set
scores 0.8052 on itself.

**Progress bar: unchanged.** The plan said BROKEN would lower Hear from 3 to
2 of 4, subject to the maintainer. We do not ask for that, and we propose no
qualified status either. Hear · transferred was granted on the published
catalogues. This test of one borrowed estimator against S02's own labels
could not tell its two explanations apart. This reading came after the
result and after review, and it is labelled as such. `assets/progress.json`
is not edited.

*Replaced:* "The planned break therefore says that this rule does not fit
how the S02 types are cut" and "cannot reach the break line even in-sample"
(this page, LOG.md and the PR text). Also replaced: the proposal that Hear
stay at 3 of 4 with a qualified status, and the headline reading of the
library-type 5-NN under the plan's thresholds (top of this page, "Effect on
the progress table", first-review point 3).

## Timeline

*Replaced:* "committed before any score of the planned split" (the first
line of this page and the PR text). The commits on 23 December (+04:00) are:

- the plan `571c59649` at 11:43:53;
- the results `103225fb6` at 11:47:42, which adds 554 lines of scripts (the
  scorer, the recount and the first post hoc script) and the 160-line result
  page;
- the first post hoc round after review `c762fe524` at 11:51:36.

History shows only that the plan was committed before the results commit.
The scripts were therefore largely written before or alongside the plan
commit. Whether any score of the planned split ran before the plan commit
cannot be shown. The plan's line "Written 2026-12-23 before any score of the
split below was run" is frozen and rests on our word alone. #1948's page
says the same of its own plan. The rule and the 0.80 bar were not tuned on
these data. Both were copied from the merged #1948 plan.

## What was tested

The Hear row counts **transferred** because published catalogues sort codas by
rhythm and tempo in both the Caribbean and the Pacific. #1948 froze one rule
(per-type mean template of rhythm = gap/duration and tempo = log duration,
scaled by the pooled within-type SD, nearest template wins). That rule held at
0.9128 on later Dominica tags. Its Pacific line, trained on years up to 1999
and tested on 2000 and later, gave 0.7376. That split also confounds clan with
year. Here the same rule is trained on four fifths of S02 **encounter blocks**
and scored on the held-out fifth. A block joins dates of one area that are no
more than 3 days apart, and any `grpvar` spanning two blocks. Blocks are dealt
into 5 folds in date order, so every period and every clan stays in training.
Every labelled coda is scored once. A coda whose label is missing from its
fold's library counts as a miss. The 808 S02 rows without `coda_type` (2 or
11–29 clicks) are not used.

## Counts

23,429 labelled codas, 256 dates, 251 `grpvar`, **123 blocks**, 23 areas.
There were no abstentions, because every click count had a library type. 568
codas carry a label outside their fold's library and count as misses.

| Fold | Codas | Blocks | Dates | Years | Accuracy |
| --- | ---: | ---: | ---: | --- | ---: |
| 0 | 4,494 | 25 | 62 | 1978–2014 | 0.6751 |
| 1 | 5,064 | 25 | 53 | 1985–2015 | 0.7840 |
| 2 | 5,287 | 25 | 52 | 1985–2017 | 0.7488 |
| 3 | 3,359 | 24 | 46 | 1985–2014 | 0.7782 |
| 4 | 5,225 | 24 | 44 | 1985–2014 | 0.7715 |

*Added post hoc after independent review* ([saved output](review2.txt)): the
folds are uneven by clan. PALI codas held out per fold are 0, 0, 1,602, 245
and 212. Fold 2 holds 78% of them and trains on only 457 PALI codas (PALI
scores 0.7104 there). SI has 795 of its 1,209 codas in fold 0, which trains
on 414 (SI scores 0.6164 there). The verdict does not depend on the deal.
With the block gap set anywhere from 0 to 365 days, the planned rule scores
0.7208–0.7596. Ten random deals of the 123 blocks give 0.7265–0.7497, and
folds built from `grpvar` alone give 0.7546. All are below 0.80.

## Result (planned)

| Rule | Accuracy (block bootstrap 95%) |
| --- | --- |
| Rhythm + tempo templates (planned rule) | **0.7515** (0.7261–0.7731) |
| Click count only | 0.1524. Gain +0.5992 (+0.5483 to +0.6398) |
| Rhythm only | 0.5407. Tempo adds +0.2108 (+0.1843 to +0.2416) |
| Tempo only | 0.3739 |
| Library labels only (22,861) | 0.7702 |

- P1 (≥ 0.90, 2.5th percentile ≥ 0.85): **fails**.
- P2 (gain over count ≥ 0.10, lower bound > 0): passes.
- P3 (tempo adds ≥ 0.02, lower bound > 0): passes.
- P4 (every clan group with ≥ 500 codas ≥ 0.80): **fails**. Only PO
  (0.8283) and REG (0.8072) reach it. FP 0.7211, PALI 0.7173, RI 0.7069,
  SH 0.7029, SI 0.6716 and the 600 codas without a clan 0.7017 do not. The
  "none" group mixes unlabelled rows and is not a clan. Over the 7 named clans
  the count is 2 of 7.
- Accuracy < 0.80, so the planned verdict is **BROKEN**.

*Noted after independent review:* the plan gives no tie rule for the
count-only baseline. The scorer gives a tie to the largest label string. One
(fold, click count) cell has a tie. Giving it to the smallest label instead
yields 0.1519, gain +0.5997 (lower +0.5487). P2 passes either way.

Other planned figures: without the largest block (CHL_N from 2000-04-09,
2,587 codas) accuracy is 0.7458. The median date scores 0.7500, and 18 of 256
dates score below 0.5. The margin share is 0.2605: 26% of codas have a
second-nearest template within a distance ratio of 0.8. The largest
confusions are 58→59 (133), 42→414 (132), 59→510 (130), 66→62 (112),
411→412 (105), 33→37 (103), 51→513 (99) and 313→36 (96). Most are neighbouring
types of one click count.

Secondary (planned, does not decide the verdict):

- **S1 leave-one-area-out:** 0.6501 pooled (count only 0.0720), and 0.7251 on
  library labels. Galápagos scores 0.5387 when trained on the other areas.
  2,005 of its 10,507 codas carry a type with fewer than 20 codas in the other
  areas, so that type is outside the library. Only 3 carry a type that no
  other area has at all. Other areas range from 0.1778 (EAS, 90 codas) to
  0.8439 (ESP, 237).
- **S2 year split, reproduction of #1948:** 0.7376 on 10,544 library-label
  codas. This reproduces #1948's figure exactly. All codas give 0.6202,
  against 0.1017 for click count.

Independent recount (`hear_transfer_recount.py`, a separate program that reads
the CSV with the csv module and rebuilds blocks, folds, templates and the
bootstrap): 123 blocks, the same fold accuracies, 0.7515 (lower 0.7261), gain
+0.5992 (lower +0.5483), tempo +0.2108 (lower +0.1843), the same clan figures,
`RECOUNT VERDICT: BROKEN`. *Noted after independent review:* its bootstrap
uses the same seed and resampling as the main scorer, so it checks the
arithmetic only. Other draws give 0.7256–0.7737 (three seeds, separately
written bootstrap in `hear_transfer_review2.py`), and the independent
reviewer's own code gave 0.7257–0.7736.

## Why the test could not decide (post hoc, after independent review)

From `hear_transfer_review2.py` ([saved output](review2.txt)):

| Planned rule scored on | Accuracy |
| --- | --- |
| All codas, trained on all codas (in-sample) | 0.7836 (block 95% 0.7547–0.8096) |
| Each fold's training set, scored on itself | 0.8052, 0.7852, 0.7831, 0.7807, 0.7748 |
| Random coda folds that split encounters, 5 seeds | 0.7792–0.7809 |
| Held-out encounter blocks (the planned test) | 0.7515 |

Random coda folds stand in for perfect transfer: test codas come from the
same encounters as training codas. Even there the rule scores about 0.78.
Held-out blocks cost about 2.9 points against that (3.2 against in-sample).
11% of block resamples of the in-sample hits reach 0.80. A held-out score
of 0.80 would have needed the rule to beat its own fit to S02. In #1948
the same rule scored 0.9775 in-sample on Dominica, so there the bar sat well
under the ceiling.

## Post hoc rule variants (all of them, no status)

None of these was in the plan. (b), (c), (d) and (e) were tried after the
verdict. (c′) was added after the first review, and (d′) after the
independent review. (d′) is the closest to the plan: the plan's features and
library, with 5-NN in place of templates. k = 5 was not varied. They are shown
together so that no single variant is read as the result. Same 5 block folds,
all labelled codas, out-of-library labels counted as misses where the rule
uses the library. Intervals: 9,999 block resamples, seed 5
([saved output](review2.txt)).

| Rule | All codas (block 95%) | Library labels | Named clans ≥ 0.80 | Lowest named clan |
| --- | --- | ---: | ---: | --- |
| Planned rule (frozen, for reference) | 0.7515 (0.7263–0.7732) | 0.7702 | 2 of 7 | SI 0.672 |
| (b) Template rule on absolute gaps | 0.6865 (0.6643–0.7061) | 0.7036 | 0 of 7 | SI 0.615 |
| (c) 5-NN, absolute gaps, all labels | 0.8830 (0.8658–0.8984) | 0.8893 | 7 of 7 | PALI 0.815 |
| (c′) 5-NN, absolute gaps, library types | 0.8678 (0.8519–0.8857) | 0.8894 | 7 of 7 | PALI 0.815 |
| (d) 5-NN, rhythm + log duration, all labels | 0.8538 (0.8318–0.8741) | 0.8615 | 6 of 7 | PALI 0.781 |
| (d′) 5-NN, rhythm + log duration, library types | 0.8407 (0.8215–0.8618) | 0.8616 | 6 of 7 | PALI 0.782 |
| (e) As (c), random coda folds | 0.9091 | | | |

All variants beat click count by at least +0.47 (lower bounds). None reaches
0.90. The two that reach 0.80 in every named clan, (c) and (c′), use absolute
gaps, a different feature from the plan's. The earlier rounds printed the
same accuracies, except (c) as 0.8829 in `hear_transfer_posthoc.py`: one or
two codas with tied distances. Their intervals used other resample counts
and seeds (for example (c) 0.8656–0.8986 from 1,999 resamples).

*Replaced:* two separate tables (first post hoc round and first review),
with (c) and then (c′) in bold as the headline figure.

Reading: S02's types were made by Hersh et al. 2022 (PNAS, Methods) with the
IDcall method. Codas with the same number of inter-click intervals were
classified into types with contaminated mixture models, for codas of 3–10
clicks. Each coda gets a probability of belonging to each type. One possible
reason the single-template rule fits S02 poorly is that a mixture can give
each type its own spread, whereas the frozen rule uses one pooled SD per
feature for each click count. That is an untested idea. Rules that follow the
training codas more closely recover the labels on unseen blocks at
0.84–0.88. Those rules were chosen after the result and are not a test of
transfer.

*Replaced:* "Those labels come from a clustering of the whole archive, and a
type there can be curved or several-lobed in gap space" and "So the Pacific
types are largely reproducible on new encounters from rhythm and tempo". The
paper does not say the typing was one run over the whole archive (the frozen
plan, line 145, says so), and the shape of the types was never examined.

## Post hoc checks after a blind review (not in the plan)

A reviewer subagent that had not seen our reasoning read the branch, reran
every command and matched every quoted number. It found nothing that changes
the planned verdict. Its points and our responses follow. All earlier output
is unchanged. The new checks are in `hear_transfer_review.py`. That
program reuses only the separately written recount code, not the main scorer
or the first post hoc script.

1. *The break tests the rule's fit, not transfer.* We agree. The in-sample
   ceiling now sits beside the verdict at the top of the page. *Replaced:*
   "we propose a qualified status, not a withdrawal". See
   [Why the test could not decide](#why-the-test-could-not-decide-post-hoc-after-independent-review).
2. *The recount covered only the primary.* Separate code (cKDTree 5-NN, csv
   reader) now recounts the in-sample ceiling, **0.7836**, and the 5-NN on
   absolute gaps, **0.8830** against 0.8829 (ties are broken by label in
   both, so one or two codas with equal distances differ). It also recounts
   S1, **0.6501**, and S2, **0.7376** on 10,544 library labels and 0.6202 on
   all codas. The bootstraps in this review script use new seeds.
3. *The 5-NN comparison was not like-for-like.* The first 5-NN trained on
   every label, while the planned rule used library types only. Restricted to
   library types it scores 0.8678; see the variants table above, which also
   holds the like-for-like version on the plan's own features (0.8407).
   *Replaced:* a separate table with 0.8678 in bold, and a status for this
   rule read off the plan's P1, P2 and P4.
4. *Blocks are not fully independent.* Clans and social units recur across
   blocks. An **area-cluster bootstrap** (resampling the 23 `loc` values)
   widens the planned rule's interval to 0.7209–0.7860. That interval is still
   wholly below 0.80, so the planned verdict does not depend on the block
   bootstrap. Same-unit leakage would inflate accuracy, not lower it. For the
   area-cluster intervals of the 5-NN rules, see `hear_transfer_review.py`
   output: 0.8689–0.9089 for (c) and 0.8567–0.8958 for (c′).
5. *Missing related PRs.* We add them below.
6. *The bar handling was inconsistent.* We now state one position in every
   record: planned verdict BROKEN, test uninformative, bar unchanged.
   *Replaced:* "Because the rule cannot reach the break line even in-sample,
   we propose Hear stays at 3 of 4 with a qualified status."
7. *Wording.* We now separate the 3.2-point and 2.6-point figures and note
   that "none" is not a clan.

## Independent review (second round, not in the plan)

An independent reviewer reran everything and matched every quoted figure. It
used its own scorer with graph-component blocks, its own templates and
another bootstrap seed. Its points concerned framing. Fixes, with new figures
from `hear_transfer_review2.py` ([saved output](review2.txt)):

1. *The test could not tell its explanations apart, and "cannot reach 0.80"
   overstates it.* Fixed: verdict reframed as an uninformative test, "would
   almost surely print BROKEN", bar unchanged, no qualified status.
2. *The post hoc 5-NN headline depended on a switch to absolute gaps.* Fixed:
   all variants in one table, including the plan's own features (0.8407,
   PALI 0.782, 6 of 7 clans), no headline status.
3. *Timeline rests on our word.* Fixed: [Timeline](#timeline).
4. *The source paper was described inaccurately.* Fixed from its Methods;
   the shape speculation is now marked as untested.
5. *"2,005 codas of types no other area has" was wrong (PR text).* Fixed: 3
   such codas; 2,005 have fewer than 20 codas elsewhere.
6. *Folds are uneven by clan.* Disclosed under [Counts](#counts) with the
   sensitivity figures.
7. *Related PRs not cited.* Added below: #2050, #2018, #2020 and T-1433.
8. *Minor.* Records now say "PR pending". The missing tie rule and the
   same-seed recount are noted under the planned result.

## Related work

Related PRs added after the first review (status on 25 December: #99 and
#67 open, #776 and #1980 merged). None of them scores type recovery on
held-out Pacific encounters:

- #99 (T-99): patterns at click four forecast coda length on held-out dates
  and years. A length or ending forecast, not type assignment.
- #776 (T-776): a four-click rhythm template classifies sex across families
  at 39%. A different label (sex) and population, with templates as the
  method.
- #67 (W04): the fourth-click rule by Pacific clan. Coverage-limited and about
  length, not types.
- #1980 (T-1980): whether clan-specific tempo from typed 3–10-click S02 calls
  predicts long untyped calls. It uses the labels as given.

Added after the independent review. #2050, #2018 and #2020 were opened after
this branch's commits and merged on 24 December:

- #2050 (T-1479): bounds on what S02's untyped calls could do to #1479's
  end-repeat excess. This re-check drops those 808 untyped rows and scores
  only typed codas, so it says nothing about how they would be typed.
- #2018 (T-2018): a within-coda tempo slope, forecast from the matched type
  across clans and years in S02. It bears on P3 (tempo adds +0.21 here).
  Both use labels made from the same intervals.
- #2020 (T-2020): nearly identical interval vectors cluster on the same date
  in S02, beyond a shuffle that keeps type and duration. It bears on (e):
  random coda folds put such same-date near-twins on both sides, which helps
  a nearest-neighbour rule. Block folds keep them together.
- Merged T-1433 (#1433, [page](../../theories/failed/coda-1433.md)): gap positions
  chosen on another catalogue, with S02 labels recovered on later dates by
  nearest per-label means on raw gaps. About 49% with all gaps, five and six
  clicks only, averaged by date. Different features, click counts and split.

## What this does and does not show

- It re-checks the **Pacific half** of Hear · transferred with the rule that
  held in the Caribbean. That rule scores 0.7515 on unseen Pacific
  encounters, but its ceiling on S02 is 0.7836, so the test was
  uninformative about transfer.
- Tempo matters in the Pacific too. Adding log duration to rhythm gains +0.21,
  so the status text's "and tempo" is supported.
- S02 labels come from one typing procedure (IDcall contaminated mixture
  models for each count of intervals, 3–10 clicks). Train and test labels
  are therefore not independent of each other. High agreement would only have
  shown that the partition is reproducible, not that the types are natural
  categories. The 26% margin share leaves the continuum rival open. This is
  the **settled** question and it is not tested here.
- Blocks are a proxy for encounters. The same group seen more than 3 days
  apart can sit in two folds, which would inflate accuracy. S1 (by area) is
  stricter and lower.
- It says nothing about who made each call, the other half of the Hear stage.

## Effect on the progress table

None. The planned verdict is BROKEN, and the plan pre-declared Hear 3 → 2
of 4, subject to the maintainer. *Revised after independent review:* the 0.80
bar sat above the rule's own in-sample ceiling on S02 (0.7836). So the test
could not separate a failure to transfer from a poor fit, and would almost
surely have printed BROKEN either way. **Transferred** was granted on the
published catalogues. A recount of the same recordings, with a test that
could not decide, leaves the bar where it is (AGENTS.md). We propose no
change to the Hear row and no qualified status. `assets/progress.json` is not
edited. The maintainer decides.

*Replaced:* "We therefore propose that Hear stay at 3 of 4 with a qualified
status", with the suggested status text quoting the post hoc 5-NN figure.

A decisive test would set its bar against the rule's ceiling in advance, or
freeze a nearest-neighbour or mixture rule. It would then score Pacific
encounters outside S02, or S02 types relabelled by a team blind to the
original typing.

## Reproduce

Set `D` to the folder holding `pacific_coda_data.csv`, a local copy of the
S02 file listed in [SOURCES.md](../../SOURCES.md#s02-pacific-codas).

```sh
python3 -I experiments/hear_transfer.py $D/pacific_coda_data.csv
python3 -I experiments/hear_transfer_recount.py $D/pacific_coda_data.csv
python3 -I experiments/hear_transfer_posthoc.py $D/pacific_coda_data.csv
python3 -I experiments/hear_transfer_review.py $D/pacific_coda_data.csv
python3 -I experiments/hear_transfer_review2.py $D/pacific_coda_data.csv
```

Expect `VERDICT (Hear . transferred re-check): BROKEN` at 0.7515, S1 0.6501,
S2 0.7376, then `RECOUNT VERDICT: BROKEN`, then the post hoc lines (a) 0.7836
to (e) 0.9091. The fourth command (post hoc after the first review) prints
R1 0.7836, then the rows 0.7515 / 0.8830 / 0.8678 with the intervals above,
2/7 and 7/7 named clans, S1 0.6501, and S2 0.7376 and 0.6202. The fifth (post
hoc after the independent review) prints [review2.txt](review2.txt): blocks
matching the frozen scorer, in-sample 0.7836 (0.7547–0.8096), the variants
table, GAL 3 and 2,005, the fold and sensitivity figures and the tie rule.
The fifth takes seconds; each of the others takes about a minute. No manual
step.
