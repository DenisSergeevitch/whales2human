# T-161 · Does a long run of codas invite a long run in reply?

**No, for runs of annotated roles.** A run of codas by one annotated role did not help forecast how many codas the next annotated role would make before giving way. Adding A's run length made the forecast worse on 5 of 7 development dates. The date-mean saving was **−0.00077** in squared log error (the baseline error was 0.11053). That is below the shuffle median and gives a within-segment shuffle p of **.915**. A role is an annotation label local to one tag, not an identified whale. The labels can disagree across tags: for example S01 rows 2092 and 2093 (sw090a, role 1) are the same codas that the simultaneous sw090b tag also credits to its own wearer, and [S19A](../../SOURCES.md#s19a-retagged-deployment) marks both views focal for two different whales. The within-segment 10 ms conflict check sees only one tag and cannot resolve such competing focal assignments (see [Who was counted](#who-was-counted)). So this tests runs of labels, not runs by individual whales. The planned transfer encounter could not test the idea: A's run was a single coda in 906 of its 909 cases. This failed exploratory forecast is from [S01](../../SOURCES.md#s01-dominica-dialogues) development dates. It is not a biological replication.

@Takexito · [PR #161](https://github.com/DenisSergeevitch/whales2human/pull/161) · [Plan, frozen before scoring](../../experiments/turn-length-plan.md) · [analysis](../../experiments/turn_length.py) · [independent recount](../../experiments/turn_length_check.py) · [replay](../../experiments/README.md#turn-length).

## The question

A **turn** is an uninterrupted run of annotated codas from one local role in one annotated segment. When role A has just finished a run of `L_A` codas and role B starts, predict `L_B`, the number of codas B will make before another role starts. The prediction is made at B's first start. A's last coda must have **ended** by then.

- **Hypothesis:** longer runs by A are followed by longer runs by B.
- **Strongest rival:** shared state. Both runs track the local exchange mode (chorusing, number of voices, annotation density) without A informing B.
- **Baseline:** B's previous closed run, the mean of earlier closed runs in the segment (excluding A's) and the number of codas that ended in the previous 60 s.
- **Cue model:** the baseline plus `log L_A`.
- **Fitting and scoring:** ordinary least squares on `log L_B`, leaving one date out.

**Coverage.** A turn counts only when it is closed: every internal gap and both boundaries are at most 10 s, and another role's coda is marked on each side. An open run has unknown length. It is excluded and never coded as a short run.

## Who was counted

There was one tag per development date (sw14_106a, 114b, 119a, sw15_061b, 078a, 085a and 090a) and 52 annotated segments. Each candidate is listed under the first rule it failed.

| Candidates | Retained | No earlier turn | Attribution conflict (<10 ms) | A open | A still calling at B's start | Target open | No closed earlier B run |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,641 | **686** | 103 | 60 | 111 | 573 | 49 | 59 |

*Review correction (PR #161).* The plan requires B's previous run to have **ended** before `t0`. The earlier version of the code only required it to be closed, so a closed B run that was still calling at `t0` could have been used (and, if it was the only earlier closed run, the local mean would have divided by zero). Both scripts now skip such runs and use B's most recent closed run that ended before `t0`. The condition never applied here: the script's audit count is 0 on S01 and S05, and every number on this page is unchanged.

*Label audit (post hoc, after review of PR #161; changes no score).* The headline previously read "No. A whale's run of codas did not help forecast how many codas the next whale would make". It is narrowed to annotated roles. Matching each development coda to S19A (same recording, onset within 1 ms) and to its view on the simultaneous tag (same click count, every interval within 0.5 ms, a shared clock offset) finds **43** of 2,491 development codas that two tags each credit to their own wearer (S19A focal on both views, different IDN): 35 on 2014-04-29 and 8 on 2015-03-31, including rows 2092 and 2093. Only **3** of the 686 retained targets (all 2015-03-31) have such a coda in A's or B's run, so the forecast numbers cannot be driven by these cases, but the audit only finds conflicts that S19A records; it cannot show that the remaining labels are separate whales. [Audit script](../../experiments/turn_length_labels.py).

## Result by date

| Date | Targets | Segments | Mean `L_A` | Mean `L_B` | `L_B` = 1 | B ≥ 2 after A = 1 | B ≥ 2 after A ≥ 2 | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 22 | 4 | 1.182 | 1.318 | .818 | 3/19 | 1/3 | +.00005 |
| 2014-04-24 | 14 | 1 | 1.071 | 1.000 | 1.000 | 0/13 | 0/1 | +.00029 |
| 2014-04-29 | 7 | 2 | 1.143 | 1.286 | .714 | 2/6 | 0/1 | −.00110 |
| 2015-03-02 | 422 | 14 | 1.190 | 1.218 | .882 | 45/373 | 5/49 | −.00109 |
| 2015-03-19 | 48 | 4 | 1.312 | 1.125 | .896 | 2/38 | 3/10 | −.00137 |
| 2015-03-26 | 111 | 15 | 1.243 | 1.252 | .847 | 17/97 | 0/14 | −.00193 |
| 2015-03-31 | 62 | 12 | 1.129 | 1.258 | .839 | 7/55 | 3/7 | −.00024 |
| **All** | **686** | 52 | | | | **76/601 (12.6%)** | **12/85 (14.1%)** | **−.00077** date-mean, 2/7 positive |

**Planned checks.**

- **Within-segment shuffle** of `L_A` (1,000 refits): median −.00017, 95th percentile +.00132, p = .915.
- **Dominant date.** 2015-03-02 holds 422 of the 686 targets. With it dropped from training and evaluation and the model refit, the saving is −.00327 (3/6 positive).
- **Future placebo.** This uses A's *next* closed run, a deliberate look-ahead, on 641 targets. It saved +.00038, while the cue on the same targets saved −.00082. A slight placebo edge is *consistent with* slowly varying shared state. It cannot identify a cause.
- **Sensitivity** (pre-registered, not used for the verdict):

  | Variant | Targets | Saving | Dates positive |
  | --- | ---: | ---: | ---: |
  | 5 s limit | 617 | −.00008 | 2/7 |
  | 20 s limit | 715 | +.00015 | 4/7 |
  | Overlapping handovers allowed | 807 | −.00026 | 4/7 |

  The count error (MAE) was .3012 with the baseline and .3017 with the cue.

**Uncertainty.** This was added after scoring and is shown for information only; it does not enter the verdict. In the full fit, the coefficient on `log L_A` is +.022.

- *Earlier version.* A 2,000-resample bootstrap over the 52 segments gave a 95% interval of −.062 to +.157. From this the earlier version of this page concluded that doubling A's run would raise B's expected run length by at most about 12% (2^0.157 ≈ 1.115). That interval ignored the fact that the segments sit inside seven recording dates, and 14 of them (422 targets) come from 2015-03-02. It understated the uncertainty, and the bound is withdrawn. Its wording was also on the wrong scale (see **Scale** below).
- *Corrected (post hoc, after review of PR #161).* Resampling the seven dates with replacement (2,000 resamples) gives **−.071 to +.321**. Resampling dates and then segments within each drawn date gives **−.103 to +.347**. Refitting without each date in turn gives coefficients from −.014 (without 2015-03-19) to +.088 (without 2015-03-02). With only seven clusters, a percentile bootstrap is itself rough, so read these as approximate. **Scale.** The model is least squares on `log L_B`. A coefficient therefore describes the fitted *geometric-mean* run length of B, holding the baseline features fixed. It does not describe the arithmetic expected count: a change in the spread of `L_B` can raise the mean count while leaving the mean of `log L_B` unchanged. On that geometric-mean scale, the upper end of +.347 corresponds to a factor of about 1.27 per doubling of A's run (2^0.347). The data therefore cannot exclude a geometric-mean effect of roughly that size, or a negative one. No interval for the expected count is given. For counts, see only the descriptive `B ≥ 2` split in the table above (12.6% after a single coda by A, 14.1% after two or more). The forecast failure above stands. What fails is the claim of a tight upper bound. 601 of the 686 A runs are a single coda, so there is little variation in `L_A` to estimate from.

## Counterexamples

Row numbers include the header of the S01 CSV.

- **Row 1760, sw085a.** Role 1 made 11 codas in a row. Role 2 answered with a single coda, then role 1 resumed.
- **Rows 1030 and 1039, sw061b.** Role 3's single coda was followed by 9 from role 2. Role 3 then answered those 9 with just one coda. The long run was answered by the shortest possible run.
- **Row 291, sw061b.** A run of 2 was followed by 7. This was the largest single gain for the cue in the whole set.

## Transfer encounter

The model was frozen on the seven dates and scored once on [S05](../../SOURCES.md#s05-birth-encounter), 17 segments of one encounter on 8 July 2023.

- 3,022 candidates = 909 retained + 2,113 excluded: 17 no earlier turn, 839 conflict, 59 A open, 1,134 A still calling, 47 target open and 17 no earlier B run.
- The cue lost on **all 17 segments**, with a segment-mean saving of −.00246.
- **This does not test the hypothesis.** We record the transfer as **uninformative**, not as a failed transfer, and draw no conclusion about who called. B was always `SegmentWhale` 1, and A was a single coda from another label in 906 of 909 cases, so the cue has almost no variation. The reason is mechanical. As shown in [#159](https://github.com/DenisSergeevitch/whales2human/pull/159), the S05 labels follow from timing alone: within each recording, take codas by start (ties by row order); a coda is label 1 when no earlier coda is still active, otherwise it is the largest active label plus one. This rule reproduces all **5,731** labels in the 17 recordings (post hoc check, [audit script](../../experiments/turn_length_labels.py); an end exactly at a later start counts as active). Label 1 therefore means "started when no annotated coda was active", not a particular whale. Our eligibility rule requires A to have ended before B starts, so B is almost forced to be label 1 (it was in all 909 targets), and a higher label can only be a coda that began during another one. The 839 conflicts (two labels starting within 10 ms) are simultaneous starts that the rule numbers 1 and 2. S05 is therefore not evidence about speakers or turn-taking in either direction.
- *Earlier version of this paragraph.* It added that "the labels behave like a primary track with short insertions rather than like separate turn-taking whales". That reading is withdrawn: it treated a timing rule as a description of callers.

## Limits

- **Roles.** They are local to a tag or segment, and roles other than 1 can pool animals. Nothing shows that B heard A.
- **Annotation coverage.** The data are partial annotations. A missed coda inside a gap of 10 s or less would still merge or split runs. The rule only removes runs with longer gaps.
- **Selection.** Eligibility requires the target run to be closed. That makes the outcome measurable, but the selection uses information after `t0`. It applies equally to both models.
- **Overlapping handovers.** A third of candidates (573) were excluded because B started while A was still calling. That is consistent with the chorusing reported in #104. Allowing them did not change the conclusion.
- **Dominant date.** One date carries most of the data. These recordings are heavily reused, so this is exploratory evidence on development dates. The six later dates were spent by [F04](dive-state.md) and were not scored.

**Next test.** Use a recording with independently assigned callers (direction or paired tags) where both whales produce runs of several codas, with documented annotation coverage across whole bouts.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
