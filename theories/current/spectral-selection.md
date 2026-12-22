# When a missing spectral label changes the denominator

[T-58](spectral-entry.md) follow-up to [T-168](https://github.com/DenisSergeevitch/whales2human/pull/168) · @Grisha-Pochuev · exploratory audit of previously studied records. [Plan and replay](../../experiments/runs/2026-12-20-spectral-selection/RUN.md).

**One more tagged reply was recorded than could be scored.** In 28 marked replies with the caller's category and the recipient's preceding category known, 27 manually classified replies repeated the recipient's own category. The remaining reply was real in the annotations but had no manual *a* or *i* label; its automated clicks also disagreed. So **27–28 of 28**, not necessarily 28 of 28, were repeats. The original **27/27 among classified replies** was correct. These are acoustic categories, not translations. There is no new listening or behavioral experiment.

## Recover the missing denominator

The [original method and plan](https://github.com/Takexito/whales2human/tree/524eb3400e2da82253eb87843a57ba74b4b1710a) start from the *labelled* next coda b of a second tag wearer B. We start instead from every marked wearer coda b on their eight simultaneous-tag pair combinations, in both directions, then join the spectra. A is the last completed coda from the other tag wearer before b starts, within 10 s; p is B's earlier coda completed before A began, within 60 s. B must not already be speaking across A. We keep the original clock/click-fingerprint and double-credit rules. These are retrospective event opportunities, not all trials at which A could have predicted a future response. The tags and annotated wearers are source proxies, not proof of audibility.

Of 772 pair-direction endpoint candidates (not 772 independent sounds), 275 were on combinations without an accepted clock, 337 lacked a recent A, 121 had B active, four lacked history, and two had disputed dual attribution. Of **33** surviving timing motifs, five lack an A or p category; all five are on 2014-04-29. Of the remaining **28**, 27 have a binary manual outcome. All 28 have distinct B endpoint IDs; for these 28, each of a,p,b is named as a focal animal by S58B, with names consistent with S19A, the names of p and b identical, and the two animals different. The other five do not pass that stronger cross-source named-wearer check.

| Date | Timing motifs | A,p labelled | Possible own-category matches | Observed copies of A when A differed from p |
|---|---:|---:|---:|---:|
| 2014-04-29 | 5 | 0 | not estimable on known context | no known disagreement |
| 2015-03-31 | 2 | 2 | 2/2 | no disagreement |
| 2015-04-01 (spent) | 26 | 26 | 25–26/26 | 0/15 |
| **All** | **33** | **28** | **27–28/28** | **0/15** |

The previously unscored example is S19A rows **2616** (A), **2705** (p), **2708** (b). The two known labels agreed, so the missing outcome cannot favor either deterministic predictor over the other. The automated coda label was ambiguous, not a replacement. Removing more recent A starts before b leaves 26–27/27 own repeats and 0/14 copies on disagreements. Requiring a one-second lag gives 14–15/15 and 0/8. B's earlier and next marks belong to the same REC in all 33 motifs. Recording IDs and found marks do not certify continuous detection: missing marks or missing follow-up never enter as biological silence. No response frequency or no-response probabilities are estimated.

## Could missing categories reverse which simple rule matches more recorded replies?

The two rules are just **copy p** and **copy A**. In the fully classified 27, they match 27 versus 12; the 15 disagreements are from two exchanges on the spent day. All other completions are sensitivity tests, not imputations of animal behavior. Some of the missing codas appear in more than one motif, so assigning each row independently is not valid. Give each of the eight distinct unknown codas one consistent category wherever it recurs; minimize and maximize the two scores **together**. The results are exact extrema over the assignments, not sampling-confidence intervals.

| Dates (timing-defined sample, including unknown contexts) | Motifs | Possible own matches minus caller matches |
|---|---:|---:|
| 2014-04-29 | 5 | −2 to +5 |
| 2015-03-31 | 2 | 0 |
| 2015-04-01 | 26 | +15 |
| **All dates** | **33** | **+13 to +20** |
| **Without 2015-04-01** | **7** | **−2 to +5** |

The extrema agree under a binary *a/i* completion and when unspecified additional spectral categories are permitted. Across all 33, own matches range from 28 to 33, caller matches from 12 to 18; subtracting their separate minima or maxima need not give the joint range. For an undefined measurement that has no underlying acoustic category even in principle, the meaningful statement is the **observed** count, not a completed forecast. The known-context result is robust to the one missing endpoint. Whether either rule wins across independent dates remains unanswered. These are two persistence/copying rules, **not** a comparison between every possible model with versus without caller information.

## A second table is not a second field test

We screened the [S58B within-whale coarticulation table and dictionary](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) as a candidate for independent validation. Both endpoints of every one of its **1,097 pairs** already join to S19A by coda ID: 1,139 distinct calls, all agreeing on focal name. Only five of 13 underlying recording days in this table include more than one tagged and named wearer, all in the T-168 list. It does not add a single independent endpoint for this cross-table check. The file also selects consecutive within-whale calls; it cannot establish time with no response.

A literal join or split by its printed deployment date is unsafe: 815 of 1,139 endpoint dates agree exactly with the S19A day and 324 match only after exchanging month and day. S19A's day matches the tag's day-of-year number for every matched ID. In the one deployment **sw061b**, 219 calls have the March 2 date and 140 the February 3 date in the auxiliary table. A literal date split would separate parts of one deployment, not create an independent test date. The tag-on and coda-start times of day match within 1 ms for all 1,111 endpoints with S19A tag-on times; for 28 that time is missing. Do not globally swap all dates: resolve by coda ID and verified tag/day first. This is a warning for future cross-table analyses; T-168 used tag identities and did **not** create this split. No claim about how the inconsistent dates originated.

## What would actually advance the question?

An untouched, independently synchronized encounter with identified A and B, distinctly labelled prior B and caller A, a separately measured next B category and recording-coverage records. Collecting another table over the same calls, or adding more agreements where A=p, cannot test which rule is better. The counts above are descriptive of marked observations and repeated exchanges, not belief that B heard, imitated or interpreted a call.

Original timing/field work: [Assayag, Gero, Paradise and Diamant; Dominica Sperm Whale Project (S19A)](../../SOURCES.md#s19a-retagged-deployment). Spectral annotations and auxiliary table: [Beguš, Dąbkowski, Sprouse, Gruber and Gero (S58B)](../../SOURCES.md#s58b-spectral-labels). Source-specific terms retain priority; no third-party tables, clicks, recordings or notebooks are distributed.
