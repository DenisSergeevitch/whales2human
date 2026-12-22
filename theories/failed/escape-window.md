# Does a record third pause predict another record?

T-942 · [#942](https://github.com/DenisSergeevitch/whales2human/pull/942)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan before external scoring](https://github.com/weals-theater/whales2human/commit/210a00cad641c64a6a4dd6c64b1cdc79d1571090)
· [Replay](../../experiments/README.md#another-record-gap)
· [Independent calculation](../../experiments/escape_window_check.py)

**Retire broad transfer.** Adding a flag for the longest pause coming
third improved the forecast of a still longer one in only one of four
external comparisons after allowing for interval order and curvature.
For just the next pause, all four improved against that same history.
A simple rank table beat both forecasts trained on Dominica in this
one-opportunity test.

## Why the question changed

The [timing screen](https://github.com/weals-theater/whales2human/tree/2aecef71c55ded4e5d9725d2acae5d9941510f69/experiments/call-probes/intervals)
selected this comparison across Dominica and Pacific. At click four
call the three intervals A,B,C in seconds. Does C exceeding both
earlier intervals predict another gap strictly above their maximum
including C, up to click eight or the end? This is a within-call
forecast conditional on a fifth mark. It cannot identify a listener.
[#928](https://github.com/DenisSergeevitch/whales2human/pull/928)
compared where the sixth mark falls relative to two clocks.

The initial history contains log A,B,C and their log total, plus the
three sorted gaps divided by total. In both original directions adding
the flag helped. With the squares of the seven features and signs of
A−B, B−C and C−A included, both improvements disappeared.

| Training → test | Initial | + flag | Stronger | + flag |
|---|---:|---:|---:|---:|
| Pacific → Dominica | .197714 | .188624 | .161151 | .174039 |
| Dominica → Pacific | .322985 | .282404 | .288518 | .288525 |

Rank is the number of earlier intervals strictly shorter than C.
The flag is exactly rank two. Compare a lookup table of training
record frequencies at each rank. The flag makes a combination of
known comparisons easier for a linear model to use. It adds no
measurement. A second concern is opportunity. A long coda can
offer four chances to exceed the opening, a five-click one only one.

## Cases

Use [Sharma et al. S01 DominicaCodas](../../SOURCES.md#s01-dominica-dialogues)
and [Hersh et al. S02 Pacific v2](../../SOURCES.md#s02-pacific-codas)
as separate training sources. Test on [Hersh et al. S782M Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects)
and [Beguš S03 Galápagos](../../SOURCES.md#s03-galapagos-codas).
All catalogues have appeared in prior work. Neither external set
shared dates with the training catalogues. S02 also includes
Galápagos. Separate dates do not establish different individuals.

| Source | Rows | Invalid date | Too short | Invalid gaps | Singleton | Kept | Dates | C record | Later record |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 8,719 | 0 | 936 | 5 | 0 | 7,778 | 94 | 826 | 1,147 |
| S02 | 24,237 | 36 | 7,546 | 0 | 5 | 16,650 | 229 | 6,357 | 9,748 |
| S782M | 5,291 | 0 | 3,965 | 1 | 12 | 1,313 | 55 | 994 | 1,169 |
| S03 | 687 | 0 | 302 | 0 | 0 | 385 | 23 | 265 | 279 |

Require positive finite intervals through the endpoint using exact
source decimals. Take contiguous intervals on S03 and reported counts
elsewhere. Drop dates with fewer than two eligible calls. Fit ridge
10 with training scaling and a free intercept. Score clipped
probabilities by Brier loss, averaging cases within dates and dates
equally. Compare the training prevalence and a control rotating the
flag by half the test date's cases, rounded down in source row order.
All predictors are available at mark four. Lower is better.

## External comparisons

| Window | Train → test | n | History | + flag | Constant | Rotation | Rank |
|---|---|---:|---:|---:|---:|---:|---:|
| Tail | S01 → S782M | 1313 | .310985 | .313621 | .634792 | .313382 | .213692 |
| Tail | S01 → S03 | 385 | .324953 | .325849 | .546973 | .325284 | .240421 |
| Tail | S02 → S782M | 1313 | .111177 | .107329 | .194147 | .112190 | .127342 |
| Tail | S02 → S03 | 385 | .179913 | .180967 | .215438 | .180069 | .199865 |
| Next | S01 → S782M | 1313 | .349363 | .341432 | .609664 | .348077 | .239133 |
| Next | S01 → S03 | 385 | .315550 | .312106 | .488312 | .317269 | .241110 |
| Next | S02 → S782M | 1313 | .156100 | .152295 | .290505 | .162841 | .179627 |
| Next | S02 → S03 | 385 | .217972 | .216254 | .269669 | .220770 | .218013 |
| Five | S01 → S782M | 549 | .277800 | .280459 | .715406 | .280346 | .227874 |
| Five | S01 → S03 | 177 | .271384 | .273280 | .484439 | .272854 | .248550 |
| Five | S02 → S782M | 549 | .183187 | .179000 | .369448 | .181970 | .210669 |
| Five | S02 → S03 | 177 | .259871 | .258358 | .292467 | .257441 | .235769 |

Tail is the primary comparison through at most mark eight. The
standardized flag slope trained on S01 was −.008616, opposite the
prediction, versus +.068096 on S02. Gain is history loss minus loss
with the flag. Resample fixed scored dates 9,999 times, seed 42941.
Omissions remove one test date at a time.

| Tail comparison | Dates won | Gain | Central 95% | Omission range |
|---|---:|---:|---:|---:|
| S01 → S782M | 7/55 | −.002637 | −.003324 to −.001835 | −.002867 to −.002552 |
| S01 → S03 | 8/23 | −.000896 | −.002256 to +.000418 | −.001220 to −.000634 |
| S02 → S782M | 41/55 | +.003849 | +.001812 to +.006084 | +.003259 to +.004124 |
| S02 → S03 | 8/23 | −.001054 | −.004034 to +.002116 | −.001808 to −.000342 |

Even in the favorable S02 to S782M comparison, line 140 on 31 July
2004 had a later record and the flag lowered the probability from
.652290 to .592019. On S03 line 485, 22 March 2023, no later record
occurred. The same model raised the forecast from .314194 to .449449.

Next uses only the first four gaps for eligibility and for prediction
and outcome together. This restores four S01 cases. There were
1,055 records in 1,313 S782M calls and 234 in 385 S03 calls. For S02
to S03 the gain was .001718 (−.001364 to +.004994), below 1%.
Five restricts training and testing to exactly five marked clicks,
retrospectively. S03 must have no further marked gap. This leaves
6,382 and 6,983 training cases and 483 records among 549 S782M calls,
99 among 177 S03 calls. The S02 to S03 gain over history survives,
but rotation and rank both win there.

## Other ways of reaching a boundary

Keep the primary tail window. Three related cues had passed the
original history comparison in both directions without beating all
controls. Check them against the same stronger history.

- Tie predicts an exact match to any opening gap when the opening
  already contains a tie. Score clipped Brier.
- Outside predicts the fraction strictly outside the opening range
  from (|B−C|−|B−A|) divided by the opening span.
- Inside predicts how many consecutive future intervals stay strictly
  inside before a boundary or the end. Use negative absolute log
  ratio of A and C. Score Outside and Inside by mean absolute error
  and use the training median as constant.

| Target | Train → test | History | + cue | Constant | Rotation |
|---|---|---:|---:|---:|---:|
| Tie | S01 → S782M | .011601 | .011938 | .009697 | .011940 |
| Tie | S01 → S03 | .003738 | .003564 | .000377 | .003564 |
| Tie | S02 → S782M | .012131 | .011678 | .015770 | .011644 |
| Tie | S02 → S03 | .002526 | .002167 | .007784 | .002167 |
| Outside | S01 → S782M | .392095 | .379960 | .144795 | .380858 |
| Outside | S01 → S03 | .411498 | .405481 | .272013 | .405449 |
| Outside | S02 → S782M | .269193 | .259499 | .144795 | .266534 |
| Outside | S02 → S03 | .342238 | .347709 | .272013 | .353965 |
| Inside | S01 → S782M | .810298 | .784898 | .243222 | .841317 |
| Inside | S01 → S03 | .733692 | .712605 | .424466 | .767523 |
| Inside | S02 → S782M | .499810 | .503971 | .243222 | .536485 |
| Inside | S02 → S03 | .561544 | .555031 | .424466 | .569808 |

**Retire Outside and Inside for general transfer.** The median
beat them in all four external tests. **Tie remains open for lack
of support.** The Mediterranean sample had three opening ties and
two later matches. Galápagos had none of either. Catalogue rounding
can dominate this test. We required 30 cases, five dates, eight
nonmodal cues and eight cases per binary class on each side.

A separate reader, integer comparisons and raw-unit QR verified
153,941 case comparisons across 36 transfers. The largest absolute
prediction discrepancy was below 2 × 10⁻¹¹. The transfers reuse
calls. There is no multiplicity adjustment. To check the promising
Pacific to Mediterranean result, fix the next interval on new dates
and compare against rank frequencies before interpreting any gain.
