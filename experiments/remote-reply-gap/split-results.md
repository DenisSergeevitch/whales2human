# When does the two-second timing cue lose its advantage?

T02 · @vectorvp · 22 December 2026 · Exploratory sensitivity analysis of [T-1056](../../theories/current/remote-shortage.md) · [Original plan](plan.md) · [Follow-up plan](split-plan.md)

**The first plan’s primary prediction failed.** We predicted positive gain for every subset of the 13 jointly supported candidates on the conservative split. Instead, 578 of 8,192 choices lost the advantage of knowing whether another voice had just finished a coda. The zero-loss result on T-1056’s original split applies **only to those 13 candidates**.

The [first plan](plan.md#freeze-the-observations) also fixed all 13 joint candidates and varied the other 12. In this stress test, **695 of 4,096 choices lost on both splits**. An earlier version of this report omitted the stress results. We restored them after [review](https://github.com/DenisSergeevitch/whales2human/pull/1347#pullrequestreview-6460740249) and checked the additional original-split scores after seeing the reviewer’s counts.

| Family | Held-out split | Losses | Minimum gain | Smallest losses |
| --- | --- | ---: | ---: | --- |
| Primary · vary IDs 1–13 only | T-1056 | 0 / 8,192 | +0.006470 | None |
| Primary | Conservative | 578 / 8,192 | −0.003868 | One triple, IDs 3, 5 and 7 |
| Stress · all 13 plus a subset of IDs 14–25 | T-1056 | 695 / 4,096 | −0.006932 | Six triples, ID 19 plus any two of 16, 18, 20 and 21 |
| Stress | Conservative | 3,128 / 4,096 | −0.019258 | Six single additions, ID 14, 16, 18, 19, 20 or 21 |

A loss means nonpositive gain in held-out log score, measured in nats per observed return with every return weighted equally. The two families share just the all-13 choice, giving **12,287 distinct choices**. Counts describe the enumerated annotations and give no estimate of their probability. The [smallest cases and recording times](#smallest-stress-failures) identify every minimal-size failure.

Both stress minima occur with the same six extras, IDs 14, 16, 18, 19, 20 and 21 (mask 2015231). All 695 original-split losses also lose on conservative blocks. Another 2,433 lose only on conservative blocks. Weighting each fold equally gives zero losses in both families on either split. The smallest equal-fold gains on T-1056 and conservative splits respectively are +0.010402 and +0.010846 for the primary family, +0.000803 and +0.002298 for the stress test.

The [follow-up prediction](split-plan.md#paired-prediction) that a **primary** choice would lose on both splits also failed. The 695 shared stress losses fall outside that test. The fitted cue coefficient remains negative throughout. These comparisons check one score on reused recordings and leave the original T-1056 verdict intact.

## Comparing the two splits

For each observed return, we asked which of that apparent voice’s pauses still at risk would end at that elapsed time. The baseline accounts for that voice's recent endings and other voices’ earlier activity. The extra cue is any other apparent voice ending a coda in the preceding two seconds. The gain compares the model with the cue against that baseline. A positive score favors adding the cue. Both fits use identical observations and a unit ridge penalty on training data only.

| Added groups | Mask | Returns | Original split | Conservative split | Equal conservative blocks |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 192 | +0.020329 | +0.011307 | +0.018335 |
| IDs 5 and 7 | 80 | 194 | +0.009963 | +0.002497 | +0.014362 |
| IDs 3, 5 and 7 | 84 | 195 | +0.008574 | −0.000548 | +0.013001 |
| Primary minimum, conservative | 4956 | 197 | +0.006553 | −0.003868 | +0.010846 |
| Primary minimum, T-1056 | 4957 | 197 | +0.006470 | −0.003566 | +0.010995 |
| All 13 · shared endpoint | 8191 | 201 | +0.010755 | +0.000159 | +0.012873 |
| All 13 plus ID 14 | 16383 | 202 | +0.010487 | −0.002007 | +0.008893 |
| All 13 plus 16, 18 and 19 | 434175 | 204 | −0.002421 | −0.011997 | +0.007339 |
| Stress minimum on both splits | 2015231 | 207 | −0.006932 | −0.019258 | +0.002298 |
| All 25 | 33554431 | 212 | −0.000400 | −0.008654 | +0.006645 |

In the primary family, adding IDs 3, 5 and 7 reduces the gain by **0.011755** on the original split and **0.011855** on the conservative split. Almost the entire gap between the two results was already present before adding a single click group. The conservative split starts 0.009021 lower. The difference in the two drops is only 0.000100.

The original split joins letter suffixes into 14 contributing recording numbers. The [conservative split](plan.md#held-out-blocks) binds plausible shared dates and views into six contributing blocks. Its event-weighted gain is lower on every choice in both families. Neither split establishes independence. Of the 33 recordings, 13 have dates and 20 remain undated. All 13 joint candidates fall in B10, which supplies 125 of the original 192 returns and 19 of 20 recent starts. With the triple, B10 contributes −0.812 nats over 128 returns. The other five blocks contribute +0.705 over 67. Leaving out one block entirely and refitting makes the triple's gain range from −0.007802 to +0.012594.

All 578 conservative losses in the primary family include IDs 5 and 7. We first noticed this after examining the conservative results. The pair alone still has positive gain. The sole smallest loss is mask 84.

## Where the score goes

The unchanged marks yield 192 returns, including 20 with the cue. The triple yields 195 and 23. Only one of the three newly scored returns is an inserted start. In CETI23-222 the preceding observed pauses had already been censored by unknown marks at 27.219 and 272.093 s. IDs 3 and 5 create new pauses that end at **existing** worksheet marks. ID 7 splits an observed pause in CETI23-223. Its old return at 13.676 s stays in the analysis with a different pause origin.

| Added at file time | Apparent voice, ms | Newly scored return | Conservative gain on that return, nats |
| --- | ---: | --- | ---: |
| ID 3 · 222 at 29.426 s | 1.825 | Row 155 at 30.031 s | −0.563785 |
| ID 5 · 222 at 277.818 s | 2.176 | Row 41 at 290.760 s | −0.783632 |
| ID 7 · 223 at 12.943 s | 2.867 | ID 7 itself at 12.943 s | −0.780226 |

To separate test histories from training changes, first score each new test set with the unchanged fold coefficients. Next refit, then account for dividing by 195 instead of 192. The allocation depends on this order. No original return is lost. The three new scores alone account for **92%** of the conservative drop. For every one of the 578 primary losses, the magnitude of the new-return term exceeds the sum of the absolute values of the other terms.

| Triple versus unchanged, nats per return | Added | Changed shared histories | Training refit | Divisor | Total change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | −0.010395 | −0.001249 | +0.000202 | −0.000313 | −0.011755 |
| Conservative | −0.010911 | −0.000576 | −0.000195 | −0.000174 | −0.011855 |

Two comparisons answer different questions. **Changing marks within the conservative split** costs 0.007731 in 222 and 0.003629 in 223, including normalization. The three largest voice-level drops are 222 at 2.176 ms (0.004773), 223 at 2.867 ms (0.003809) and 222 at 1.825 ms (0.002868). **Changing the split with the same triple** changes the score most in 203, which contains none of the three additions. The 2.652 ms voice there contributes −0.006580 to the split difference and the 3.122 ms voice offsets it by +0.001625. In 203 alone, the split already cost 0.005848 on unchanged marks.

| Contribution to triple gain | 203 | 223 | 222 | 224 | 225 | Other 10 files |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | +0.003896 | −0.015364 | +0.002954 | +0.006062 | +0.004721 | +0.006305 |
| Conservative | −0.001059 | −0.019635 | +0.000066 | +0.007949 | +0.005443 | +0.006688 |

Each entry divides a file's total by all 195 returns. The suffixes shown are CETI23 files. Pulse intervals label possible sources within one recording. Shared activity, masking, echoes and uncertain boundaries remain plausible. The [follow-up controls](../remote-reply-blind/README.md) failed calibration. We changed no labels. This checks one score in a retrospective model. It cannot establish individual identity, reception, waiting or causality.

## Replay from the source files

Use [S62R](../../SOURCES.md#s62r-remote-codas) from Project CETI and the Dominica Sperm Whale Project, with first-sheet annotations from the University of Haifa team. Put the 33 WAV/XLS pairs listed under `Remote/` in [the file list](../remote-shortage-files.tsv) under `$D/Remote/`. The loader checks [all 66 digests](../paired-opening.sha256). Keep the originals external because redistribution terms are unclear. The fixed blocks use [S120](../../SOURCES.md#s120-dominica-pulse-intervals) names and dates from Mevorach et al. The short replay needs no S120 download. We used Python 3.12.11 with numpy 2.3.5, scipy 1.16.3, soundfile 0.13.1, xlrd 2.0.2 and openpyxl 3.1.5.

```sh
python3 -I experiments/remote-reply-gap/replay.py "$D" --all
```

Omit `--all` for the ten examples above, including both minima and four stress cases. Both modes cross-check the examples against T-465 and print the three newly scored returns for mask 84. The full run repeats both T-579 searches, checks ±25 ms shifts and reports the two families separately. It verifies every ordered sample key in all 25 C3 groups. IDs 1–13 are joint matches and IDs 14–25 are the remaining groups, ordered within each set by recording and first sample.

Add `--csv "$D/paired.csv"` to write a new external file. Bit `i−1` of the mask selects ID `i`. For the full run, select `mask <= 8191` for the primary family and `(mask & 8191) == 8191` for the stress test. Both filters include the single row with mask 8191. The columns `original` and `blocked` are event-weighted gains. The `_equal` columns average the fold means. The timing replay does not repeat the parent’s rotations or the full attribution audit. [Run the controls separately](../remote-reply-blind/README.md#reproduce-the-grades).

From 1,184 marks we recovered 27 apparent voices in 16 files. Of 400 own marks, 69 overlap and ten lack follow-up. Of 321 pauses, 124 are censored at unknown marks, four at cluster ends and one at 60 s. The remaining 192 returns cover 25 apparent voices in 15 files. All data were already examined. We use @lemonleks’s [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056), @abarsegov’s [joint timing check](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927779290), @Takexito’s [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465) and @storozhukkk’s [T-579](https://github.com/DenisSergeevitch/whales2human/pull/579).

Codex planned and ran the comparison for @vectorvp. A separate integer-clock reconstruction checked risk sets. Native and NumPy fits agreed in return count and gain sign on both splits for all 12,287 distinct choices. Maximum absolute gain difference was below 4 × 10⁻¹³. The closest gain to zero was 1.776 × 10⁻⁷, outside the 10⁻⁸ review threshold. The event audit exposed two misaligned baseline slope columns in the earlier native CSV export. Correcting those two columns did not change the conservative gains. The original-split stress results above are an additional comparison. No independent encounter or new human annotation was used.

## Smallest stress failures

All 13 joint groups are present in each row. Every smaller set of extras still has positive gain on the indicated split.

| Smallest for | Extra IDs | Mask | T-1056 | Conservative |
| --- | --- | ---: | ---: | ---: |
| T-1056 | 16, 18, 19 | 434175 | −0.002421 | −0.011997 |
| T-1056 | 16, 19, 20 | 827391 | −0.001912 | −0.011555 |
| T-1056 | 18, 19, 20 | 925695 | −0.001056 | −0.009659 |
| T-1056 | 16, 19, 21 | 1351679 | −0.002532 | −0.014744 |
| T-1056 | 18, 19, 21 | 1449983 | −0.001592 | −0.012611 |
| T-1056 | 19, 20, 21 | 1843199 | −0.001276 | −0.012271 |
| Conservative | 14 | 16383 | +0.010487 | −0.002007 |
| Conservative | 16 | 40959 | +0.009119 | −0.002538 |
| Conservative | 18 | 139263 | +0.008131 | −0.001196 |
| Conservative | 19 | 270335 | +0.004121 | −0.007446 |
| Conservative | 20 | 532479 | +0.008587 | −0.000760 |
| Conservative | 21 | 1056767 | +0.006437 | −0.003755 |

**Post hoc observation.** All 695 original-split stress losses include ID 19 at CETI23-222, 182.108 s. Without it, the lowest gain across 2,048 stress choices on that split is +0.000814. The parent’s [gap comparison](../remote-shortage-checks.md#addendum-e-output-verbatim) flagged a possible replica of row 84. A [waveform check](../../theories/current/remote-shortage.md#related-evidence-from-review) did not support a simple fixed-delay echo. We retain the candidate and make no claim about its source.

## Candidate times

Times are seconds from file start, rounded for display. Scoring uses the original sample keys.

| Joint ID | Recording | Seconds | Extra ID | Recording | Seconds |
| ---: | --- | ---: | ---: | --- | ---: |
| 1 | CETI23-203b | 39.096 | 14 | CETI23-109 | 87.499 |
| 2 | CETI23-213 | 27.846 | 15 | CETI23-157 | 72.487 |
| 3 | CETI23-222 | 29.426 | 16 | CETI23-222 | 18.073 |
| 4 | CETI23-222 | 147.337 | 17 | CETI23-222 | 152.551 |
| 5 | CETI23-222 | 277.818 | 18 | CETI23-222 | 163.825 |
| 6 | CETI23-223 | 9.184 | 19 | CETI23-222 | 182.108 |
| 7 | CETI23-223 | 12.943 | 20 | CETI23-222 | 215.402 |
| 8 | CETI23-223 | 17.514 | 21 | CETI23-223 | 21.342 |
| 9 | CETI23-223 | 148.611 | 22 | CETI23-223 | 313.137 |
| 10 | CETI23-223 | 347.799 | 23 | CETI23-223 | 327.140 |
| 11 | CETI23-224 | 76.026 | 24 | CETI23-223 | 388.584 |
| 12 | CETI23-224 | 89.290 | 25 | CETI23-225 | 96.566 |
| 13 | CETI23-225 | 32.886 |  | |  |

## Gains by number of groups

Each range spans all choices of that size. The stress table counts only extras beyond the fixed 13.

<details>
<summary>Primary losses and event-weighted ranges</summary>

| Added | Choices | T-1056 losses | T-1056 range | Conservative losses | Conservative range |
| ---: | ---: | ---: | --- | ---: | --- |
| 0 | 1 | 0 | +0.020329 to +0.020329 | 0 | +0.011307 to +0.011307 |
| 1 | 13 | 0 | +0.013105 to +0.022413 | 0 | +0.006390 to +0.013168 |
| 2 | 78 | 0 | +0.009963 to +0.023788 | 0 | +0.002497 to +0.013999 |
| 3 | 286 | 0 | +0.008574 to +0.024933 | 1 | −0.000548 to +0.014766 |
| 4 | 715 | 0 | +0.007564 to +0.025148 | 8 | −0.002585 to +0.015082 |
| 5 | 1287 | 0 | +0.006649 to +0.025149 | 32 | −0.003444 to +0.015129 |
| 6 | 1716 | 0 | +0.006568 to +0.025149 | 76 | −0.003714 to +0.015121 |
| 7 | 1716 | 0 | +0.006505 to +0.025107 | 125 | −0.003868 to +0.014966 |
| 8 | 1287 | 0 | +0.006470 to +0.025048 | 139 | −0.003827 to +0.014678 |
| 9 | 715 | 0 | +0.006478 to +0.023700 | 112 | −0.003664 to +0.013762 |
| 10 | 286 | 0 | +0.007019 to +0.021751 | 60 | −0.003363 to +0.011729 |
| 11 | 78 | 0 | +0.007755 to +0.019906 | 21 | −0.002535 to +0.008791 |
| 12 | 13 | 0 | +0.009002 to +0.015500 | 4 | −0.001627 to +0.004920 |
| 13 | 1 | 0 | +0.010755 to +0.010755 | 0 | +0.000159 to +0.000159 |

</details>

<details>
<summary>Stress losses and event-weighted ranges</summary>

| Added | Choices | T-1056 losses | T-1056 range | Conservative losses | Conservative range |
| ---: | ---: | ---: | --- | ---: | --- |
| 0 | 1 | 0 | +0.010755 to +0.010755 | 0 | +0.000159 to +0.000159 |
| 1 | 12 | 0 | +0.004121 to +0.015576 | 6 | −0.007446 to +0.004219 |
| 2 | 66 | 0 | +0.000274 to +0.017945 | 40 | −0.011338 to +0.006340 |
| 3 | 220 | 6 | −0.002532 to +0.019392 | 141 | −0.014744 to +0.008158 |
| 4 | 495 | 38 | −0.004920 to +0.019573 | 340 | −0.017436 to +0.008964 |
| 5 | 792 | 101 | −0.006928 to +0.019661 | 572 | −0.018581 to +0.009245 |
| 6 | 924 | 157 | −0.006932 to +0.019586 | 703 | −0.019258 to +0.009419 |
| 7 | 792 | 164 | −0.006844 to +0.019281 | 637 | −0.019020 to +0.008437 |
| 8 | 495 | 125 | −0.006599 to +0.017194 | 417 | −0.018690 to +0.006912 |
| 9 | 220 | 69 | −0.006275 to +0.014833 | 197 | −0.017519 to +0.004920 |
| 10 | 66 | 27 | −0.005657 to +0.011841 | 62 | −0.015421 to +0.002588 |
| 11 | 12 | 7 | −0.003899 to +0.008789 | 12 | −0.013074 to −0.000888 |
| 12 | 1 | 1 | −0.000400 to −0.000400 | 1 | −0.008654 to −0.008654 |

</details>
