# Do longer gaps in another call predict longer gaps in the return?

T-967 · [#967](https://github.com/DenisSergeevitch/whales2human/pull/967) · @weals-theater with OpenAI Codex · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/4f8434d92899234dc378b35134ca989f56f771e4) · [Replay](../../experiments/README.md#intervals-outside-the-usual-range)
· [Second implementation](../../experiments/gap_domains_check.py)

**The earlier gain for gaps above the previous maximum reversed on both May dates.** That was the only one of 17 profiles to beat
every control on the earlier dates with a positive slope. Even there
the reduction in absolute error against history was .000394, or
about 0.2%. The plan required 1%. All 17 transfers fail.

## The comparison

Take three consecutive marked calls in one recording. P and B have
the same wearer credit, with a call A by another local role between
them. At A's annotated end ask whether the gap lengths in A compared
with P predict the gap lengths of B compared with P. Use every gap,
ignoring order. [#954](https://github.com/DenisSergeevitch/whales2human/pull/954) instead asked how much time a final
quarter occupies. We have seen all these dates.

For the primary comparison take every possible pair of a gap in A
and one in P. Score +1 if A's gap is longer, −1 if shorter and zero
for a tie. Average within this turn. Predict the same score for B
against P. P is a shared reference. Simply forecasting zero is
already a strong rival. Equal date mean absolute error fell from
.245010 to .237633, behind zero at .193019. The paired 95% gain
interval against history was −.000751 to +.015873 and against zero
was −.075195 to −.017898. On 16 April 2014, S19A lines 3324–3326,
the observed score was .25. History forecast .151 and adding the
other call moved that down to .035.

## Coverage

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
supplies earlier rows. Keep the tag with the most usable identified
wearer calls per date, breaking ties alphabetically. Keep recording
keys with a suffix. Screen conflicting focal credits on other tags.
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) supplies
27 May sheets. Skip disputed sw140b sheet 27 and sw143a sheet 8.
Veto all competing cross-tag copies in May. For both checks a copy
has the same length and each gap differs by less than 2 ms.

Sort by onset within a recording including competitors. Keep distinct
onsets, at least three marks per call, opening intervals ≥10 ms,
P ending before A begins, B starting ≥50 ms after A ends, adjacent
onsets at most 30 s apart and at least two triples per scored date.
The gates depend on later annotations. This conditions on an observed
return with usable timing and makes no prediction of silence.
A is role 2 in S19A and the nonfocal flag in May. Roles can pool
different whales. Microphone time, overlapping arrivals, missed
marks and shared activity preclude a listener interpretation.

Of 2,646 adjacent triples, 112 were on disputed sheets,
118 failed quality or copy checks, 2,027 failed role checks,
148 failed previous-call timing and 126 failed the end gate,
in that order. That left 115 triples in 50 recordings across 14
dates, with 303 distinct source rows. The 81 earlier triples cover
12 dates. May 20 and 23 add 18 and 16 triples. Keeping the earliest
opportunities without any reused row leaves 61, 13 and 11.

## Tests and losses

Train on all earlier dates except the date being scored, never on
May. Compare history H with H plus the cue A against P. H includes
log counts of gaps, log total, log first and last gap, mean and
population SD of log gaps for P and A, both log delays from P start
and end to A start, and the same profile of P against itself and A
against itself. Use seconds. Standardize on training data, ridge 10,
free intercept, unclipped absolute loss. Also compare training median,
the value for P against itself and replacing only A in the added
feature with every other A on that date, averaging losses. This
diagnostic can break associations with the fixed history.

Rows follow [definitions 1–17](../../experiments/gap-domains-plan.md).
Numbers in different rows measure different quantities. Earlier
losses weight dates equally. Wins count dates beating H. May columns
give H minus augmented error, positive when the cue helps.

| Profile | H | Added | Median | Self | Replaced | Wins /12 | May 20 | May 23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sign | 0.245010 | 0.237633 | 0.193019 | 0.193019 | 0.257507 | 7 | -0.018787 | -0.032013 |
| median | 0.129544 | 0.127281 | 0.080234 | 0.078315 | 0.132078 | 7 | -0.000306 | -0.003975 |
| rms | 0.218632 | 0.227845 | 0.262065 | 0.120138 | 0.220050 | 4 | +0.003633 | -0.010120 |
| positive | 0.056340 | 0.056471 | 0.073307 | 0.038119 | 0.057329 | 5 | -0.000645 | +0.001085 |
| negative | 0.154146 | 0.152568 | 0.124290 | 0.081609 | 0.151593 | 3 | +0.002111 | +0.008782 |
| typical | 0.097187 | 0.097638 | 0.142260 | 0.055455 | 0.096863 | 4 | +0.000449 | +0.000318 |
| variation | 0.166032 | 0.168104 | 0.197666 | 0.089299 | 0.168136 | 4 | -0.008368 | +0.001984 |
| to-prior | 0.133085 | 0.137189 | 0.075827 | 0.099199 | 0.132849 | 4 | +0.004622 | +0.002409 |
| to-new | 0.042232 | 0.042703 | 0.035277 | 0.055194 | 0.043270 | 7 | -0.000163 | -0.000666 |
| far-new | 0.464134 | 0.481196 | 0.256678 | 0.294208 | 0.466536 | 5 | -0.007326 | -0.028617 |
| far-prior | 0.100186 | 0.107733 | 0.081610 | 0.115415 | 0.115417 | 6 | -0.000229 | -0.024103 |
| above | 0.193649 | 0.193255 | 0.201175 | 0.209381 | 0.207109 | 9 | -0.003341 | -0.002447 |
| below | 0.163224 | 0.163866 | 0.174861 | 0.150000 | 0.163836 | 8 | +0.002406 | -0.008938 |
| inside | 0.212569 | 0.216960 | 0.199260 | 0.272440 | 0.212087 | 6 | -0.017329 | +0.011982 |
| span | 0.176998 | 0.181366 | 0.180572 | 0.237372 | 0.181846 | 7 | -0.003685 | -0.004778 |
| transport | 0.174445 | 0.176478 | 0.108094 | 0.132142 | 0.173688 | 5 | +0.001339 | +0.004654 |
| quadratic | 0.258003 | 0.266566 | 0.161922 | 0.190983 | 0.259444 | 4 | +0.001856 | +0.011028 |

For **above**, predict the fraction of B gaps longer than *every*
P gap from the corresponding fraction in A. Nine dates improved.
The 95% gain interval against H was −.014700 to +.012413, with
leave-one-scored-date means from −.001755 to +.005256. On S19A
lines 64–66 the target was zero and the estimate rose from .145
to .272. On May 20 error rose from .161326 to .164667 and on
May 23 from .195734 to .198181. Without reuse the same two May
losses rose from .150112 to .154978 and .211810 to .227733.

The single May 23 gain across controls for **positive** missed
the 1% requirement and failed on May 20. Without reused rows,
**below** cleared the point criterion on May 20 and **inside**
on May 23. Neither won on both dates. The 9,999 date resamples
(seed 4401) and omissions hold predictions fixed. A single May
date supplies no between-date interval. These correlated comparisons
were part of a 50-question search without multiplicity adjustment.

Codex checked all profile calculations by alternate identities and
all fits by augmented least squares. A separate reader reconstructed
each source triple, recomputed the mean sign and above-range scores
directly and checked all five day losses via dual ridge to within
2 × 10⁻¹⁴, under both reuse rules. No new encounters or source
assignments follow. For a new test, freeze the range forecast
before examining a separate deployment with known roles, control
for that wearer's recent calls and compare against no change again.
