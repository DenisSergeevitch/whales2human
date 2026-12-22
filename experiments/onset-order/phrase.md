# Does counting repeats predict the end of a shared rhythm?

**No reliable gain.** Both tracks kept the same opening in 27 of 47
forecasts. Only twice did both move to the other named rhythm. Each
time, the training dates contained no such move. Counting prior rounds
helped against one timing baseline, but the gain reversed on removing
a two-forecast day. A simple frequency forecast also did slightly better.

@Nafarion with OpenAI Codex · [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224)
· [Plan](phrase-plan.md) frozen at `4790bcc29` before this score ·
[Replay](../README.md#onset-order-at-click-four). This explores the
[runs already seen](advance.md) in the same encounters. It cannot
confirm a linguistic phrase or independently replicate W03.

## What ends, and when?

Use the [same decision at A's fifth click](advance-plan.md). A is the
latest marked series, B the latest preceding different role with a
visible fifth mark. Require matching openings, either regular (R) or
two long gaps then two short (S), using [W03](../../discoveries/paired-starts.md)
on the first five marks. Extra clicks are allowed. Roles refer to
annotations on one recorder. The clock starts at A5, including when
another mark from A or B could follow.

Look back one start per role at a time within the excerpt, each within
16 seconds of its successor. Count another round if both previous
openings were complete before either current start, clean within 2 ms
and of the same form. Truncation at A5 preserved the counts. This gives
a minimum observed run. **24 of 30 single-round forecasts** had unknown
earlier history. Only six had a verified preceding difference.

Take each role's first new marked start within eight seconds. When
either opening differs, time the break from A5 to the first such start.
Both new starts must be observed, but they need not be simultaneous.
If both switch from R to S or S to R, also time the later start.
O denotes any other complete opening. Two O labels need not match.
The [three-return follow-up](lead.md) traces the one-sided breaks
below and separately starts the clock before either outcome is known.

| Next openings | From R/R | From S/S | Total |
| --- | ---: | ---: | ---: |
| Both keep their form | 12 | 15 | 27 |
| One keeps it | 6 | 8 | 14 |
| Both change to O | 1 | 3 | 4 |
| Both take the other named form | 2 | 0 | 2 |

The two R/R → S/S cases were the known March 26 examples. After
row 1783 the new starts came 2.086 and 2.322 s later, after 1916
they came 2.551 and 2.690 s later. A5 is an annotation landmark.
These delays do not measure the interval between emissions at the whales.

## Timing on the next return

| Observed run | Scored | Break by 2 s | By 4 s | By 6 s | By 8 s | Median delay among breaks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One round visible | 30 | 5 | 12 | 14 | 14 | 2.565 s |
| Two or more | 17 | 1 | 5 | 5 | 6 | 3.109 s |
| Total | 47 | 6 | 17 | 19 | 20 | |

Breaks by observed length 1 through 6 were 14/30, 3/10, 2/4,
0/1, 0/1 and 1/1. The same row sometimes counted from more than one
decision. These 47 different target pairs contain 81 distinct rows.
For example, four decisions point to the same changed row 1784.
Keeping the earliest forecast for each distinct first changed row gives
5, 13, 14 and 15 cumulative changes out of 15. This retrospective
check conditions on change. It cannot forecast when silence starts.

## What could be predicted in advance?

Fit on the other dates, smoothing each current form and start-separation
cell (≤250 ms or farther) with four observations' weight from all
training rows. After two or more rounds, move 20% of repeat probability
to the training distribution of breaks. Score break probability at
eight seconds, its cumulative probabilities at all four horizons
and the three outcomes (repeat, named switch, other break).
Average squared errors within date and then equally across dates.
For timing, average the four horizons. For outcomes, sum the three
class losses. Lower is better.

| Forecast | Break | Timing | Three outcomes |
| --- | ---: | ---: | ---: |
| Current form and separation | .270969 | .219174 | .602213 |
| Raise break probability after repeats | .259309 | .210215 | .577400 |
| Raise repeat probability instead | .281678 | .225515 | .621166 |
| Always repeat | .457065 | .318478 | .914130 |
| Training frequencies alone, post hoc | .254269 | .208554 | .545819 |

The proposed rule predicted the most likely class correctly 20/47
times, the same count as context alone. Always predicting repetition
got 27/47 right. Both switch probabilities were zero because their
entire date was held out and no other date contained a named switch.
A run count cannot teach this model an unseen destination.

| Date | Scored | Breaks after ≥2 rounds | Timing error, context → updated |
| --- | ---: | ---: | ---: |
| 2015-03-02 · 061b | 23 | 3/8 | .27046 → .26436 |
| 2015-03-19 · 078a | 2 | 1/1 | .27107 → .22000 |
| 2015-03-26 · 085a | 20 | 2/8 | .17934 → .20068 |
| 2015-03-31 · 090a | 2 | 0/0 | .15582 → .15582 |

Only one flagged observation on March 19 drives the sign. From 1296/1295
one role changed after 2.976 s. The estimated four-second probability
rose from .246 to .348. Removing that day and refitting turns the
overall timing gain of .00896 into a loss of .00464. Removing March 2,
the largest day, leaves a gain of .01046. Equal-date scores give each
two-example day as much weight as March 2.

Of eight REC-by-form blocks, mixed blocks contained 43 scores.
Rotating repeat flags gave upper tail .313 (9,999 draws plus observed,
cyclic exchangeability assumed). Holding 078a and 085a out together,
to account for the [repeated wearer noted in review](https://github.com/DenisSergeevitch/whales2human/pull/1224#pullrequestreview-6457298868),
left .00559 timing gain. They share FORK according to the
[source ledger](../../SOURCES.md#which-recordings-overlap).
With just close starts, the gain was −.00582 on 14 scores. With
an observed preceding round it was +.03008 on 23, with ≥250 ms lead
+.00609 on 42, and after shifting non-role-1 marks −2/+2 ms
+.00387/+.00358 on 46/54. These shifts test selection sensitivity,
not travel time. The rule failed the omission, close-start and rotation
conditions. Only two named switches on one day preclude a destination claim.

## Coverage and changed boundaries

The seven [S01](../../SOURCES.md#s01-dominica-dialogues) development
views yielded 73 matched decisions from 831 [prior opportunities](advance.md).
Of 27 R/R, four lacked timely returns and two had incomplete openings.
Of 46 S/S, 12 lacked returns, seven had competing marks and one was
incomplete. No ties. That leaves seven scored excerpts on four dates,
none on 106a, 114b or 119b. Of 49 single-round and 24 repeated decisions,
19 and seven respectively were censored. Assigning all unknowns either
way bounds the break fractions by 14–33/49 and 6–13/24. Missing returns
do not establish an ending. S05 labels [can reset](../../theories/failed/third-click.md)
and no spent dates were used.

[S19A](../../SOURCES.md#s19a-retagged-deployment) 103a had no eligible
matched openings. Reannotating the seven development views gave 44
scores, .22996 → .22203 timing error against .21500 for frequencies
alone. On the same March 26 target 1917/1918 the preceding count went
from one to six in the alternative grouping (1884/1885). Both histories
had an unknown left boundary. This is the [same audio](advance.md#does-the-same-fifth-mark-survive-a-different-grouping).
The alternate reader first stopped on row 396 (54 clicks, only 40 gap
columns). We capped stored intervals at 40, collapsed zeros and repeated
without the three incomplete excerpts (rows 396, 1637, 1802).
Timing gain fell to .00443 on 38 scores. Neither replay adds encounters.

An independent SQL selection and exact-fraction calculation reproduced
the main 47 scores by length, both switch times and the Brier errors
at all horizons. A decisive test needs continuous recordings of
independently localized pairs, verified phrase onsets, prior movement
and multiple switches in each direction on separate dates. Track a
single forecast per pending change to avoid counting one return repeatedly.
