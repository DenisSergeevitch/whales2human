# Can three clicks recover a name on another whale's recorder?

[T-166 · #166](https://github.com/DenisSergeevitch/whales2human/pull/166) · [T02](../current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

**Retire this identification rule.** When the reference library
lacked the caller's name, the rule issued 43 false names in 79
development series. Averaging 0/16 and 43/63 equally by date gives
34.1%, above the planned 10% limit. All 43 errors involve one focal
label, Pinchy, on one day. The label is a proxy for the caller.
Evidence about recognizing returning animals was too sparse for
a verdict. The result limits a particular use of pulse spacing.
It cannot tell us whether whales recognize each other.

[Original plan](../../experiments/remote-voice-plan.md) ·
[Additional checks](../../experiments/remote-voice-check.md) ·
[Commands and row key](../../experiments/README.md#remote-voice-test)

## A name that cannot win

A click contains several pulses. Take the median of the first three
clicks' internal pulse intervals (IPI) in a series. At click three
compare this number with one reference value per named animal,
trained on other dates. Name the nearest whale if its reference is
within .05 ms and **every other** reference is at least .10 ms away.
Otherwise say unknown. We adapted the tolerances in
[Gero, Whitehead and Rendell](../../SOURCES.md#s82r-recording-identifiers).
They used photo-identified animals present at the encounter and a
different way of measuring the reference. We considered every name
enrolled from earlier recordings or other development dates.

Here is why the later miss needs care. In the library built from the
seven development dates, TBB and Tweak were only **.00833 ms**
apart. Even a measurement at the edge of TBB's .05 ms band is at
most .05833 ms from Tweak. It cannot satisfy the .10 ms condition.

After scoring, we checked the endpoints of every acceptance and
exclusion interval. Only two of eight names, Atwood and Fork,
could ever be returned. Fruit and Soursop were .00833 ms apart,
Jocasta and Pinchy .01250 ms apart. Those pairs and TBB and Tweak
account for all six unreachable names. All 19 later known series
were credited to TBB. Even perfect measurements could not have
recovered that name with this rule.

## What reached the other tag?

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
provide tag roles, click times and pulse measurements. Verify a
focal name against [Beguš et al., S58B](../../SOURCES.md#s58b-spectral-labels)
by coda number. Match its copy on another tag by length, gaps
**between** clicks and the clock offset from other series. Unlike
[#158](https://github.com/DenisSergeevitch/whales2human/pull/158),
we never require pulse agreement to admit a match. See also
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
on signature stability and [#85](https://github.com/DenisSergeevitch/whales2human/pull/85)
on disagreement between recorders.

The recognizer sees only the remote IPI and library. Both animals
carried tags so we could check the result. A focal credit is a
proxy. The catalogs share field observations and upstream assignment
could itself use pulse information. No waveform or direct-path
verification here. Full timing, the other recorder and its name
are retrospective checks. We cannot claim a live test on untagged
whales, or infer what a recipient heard.

| Checked date | Correct / enrolled | Wrong / absent | Names issued | Abstained |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | — | 0/16 | 0 | 16 |
| 2015-03-19 | 0/5 | — | 0 | 5 |
| 2015-03-31 | 9/13 | 43/63 | 52 | 24 |
| **Development** | **9/18** | **43/79** | **52** | **45** |
| 2015-04-01, historical replay | 0/19 | 9/16 | 9 | 26 |

Only **9 of 52** issued names were right in development. All 18
known queries were Fork. The absent group contained TBB and Pinchy.
Pinchy's 43 false names were Jocasta 35 times and Fork eight times.
Fork wore the receiving tag, so even ruling out its wearer would
leave at least the 35 other errors. On April 1 all nine names
assigned to Sam were Atwood.

All four examples passed the tighter timing check. The gap differences
measure agreement between recordings. Caller labels come from the
focal rows.

| Date in 2015 | Remote / focal rows | Largest gap difference | Focal label | Nearest name | Decision |
| --- | --- | ---: | --- | --- | --- |
| March 19 · [#158 case](https://github.com/DenisSergeevitch/whales2human/pull/158) | 1478 / 1350 | .1245 ms | Fork | Fork | Unknown |
| March 31 | 2152 / 2440 | .1335 ms | Fork | Fork | Fork |
| March 31 | 2463 / 2176 | .0834 ms | Pinchy | Jocasta | Jocasta |
| April 1 | 2700 / 2609 | .1457 ms | TBB | Tweak | Unknown |

## Could a different recorder explain all the errors?

Hold out one entire development date at a time. Enroll a name
using the median of date medians, requiring five valid series per
contributing date. Compare the same rows below. Balanced accuracy
averages recovery and correct rejection, each averaged over dates
where defined. Totals and date averages have different weights.

| Development comparison | Correct / enrolled | Wrong / absent | Balanced accuracy |
| --- | ---: | ---: | ---: |
| Three clicks | 9/18 | 43/79 | .5024 |
| Tighter timing match | 8/14 | 19/39 | .4991 |
| Nearest, no rejection threshold | 17/18 | 78/79 | .4847 |
| First click only | 11/18 | 40/79 | .5528 |
| Same series on source tag | 13/18 | 49/79 | .5821 |
| Always unknown | 0/18 | 0/79 | .5000 |
| Earlier dates only | 9/13 | 43/84 | .7324 |

Switching recorders changed 32/97 development decisions and 6/35
later decisions. Even the source view misnamed 49/79 strangers.
Removing the true name from known queries gave 0/18 false names
in development and 1/19 later. That artificial test alone would
have missed the problem with real absent callers. Using only
earlier dates changes which cases count as known and puts five
more abstentions into the absent group on a separate date.

On the later replay, nearest got 2/19 and misnamed 16/16. One
click gave 0/19 and 7/16, source view 0/19 and 13/16, and tighter
matching 0/13 and 5/8. The planned rule's balanced accuracy was
.2188. In the separate all-focal check the original classifier
recovered 212/297 and misnamed 138/658 in development, then 0/87
and 77/137 later. Focal checks include the source copies and are
never added to the remote totals.

Only the development absent group cleared the planned floor of
10 queries, two identities and two dates. Removing one date or
one name gave false rates from 0 to 68.3% in development. Leaving
one date out gave recall from 0 to 69.2% and balanced accuracy
from .332 to .676. All later links were on one date. These
sensitivities show how little independent evidence there is.

## Check on two photographed animals off Italy

After seeing the tag results, we [specified](../../experiments/remote-voice-check.md)
a separate test on [Pace et al., S166I](../../SOURCES.md#s166i-italian-photo-identification).
The authors report 15 selected usual clicks per animal per year.
Train on 2004 for 2005 and on 2004–05 for 2006. Use a single click
or the median of each of the 455 possible unordered triples per
animal-year. The triples reuse 15 clicks. They are not observed
codas or independent trials.

The reference gaps between Norma and Brunone were .020 and .045 ms.
Both are below .05 ms. As for TBB, **neither name could win**.
The original rule abstained on all 60 held-out clicks and all
1,820 triples. Forcing a choice and removing one name provide
different views of the overlap.

| Target | Nearest correct, single / 15 | Nearest correct, triples / 455 | Wrong after removal, single / 15 | Wrong after removal, triples / 455 |
| --- | ---: | ---: | ---: | ---: |
| 2005 Norma | 5 | 110 | 3 | 133 |
| 2005 Brunone | 14 | 455 | 4 | 70 |
| 2006 Norma | 1 | 0 | 0 | 0 |
| 2006 Brunone | 15 | 455 | 0 | 0 |

Nearest recovered 35/60 single clicks and 1,020/1,820 triples
versus 50% for a uniform guess. All 2006 triples went to Brunone.
The poster associates the measurements with photo-identified animals.
Its selected clicks, annual time scale and two individuals make this
a check of the rule, not replication of the tag study.

## Sample and verification

| Selection | Development | Later |
| --- | ---: | ---: |
| Dates with links / available | 3/7 | 1/7 |
| Reported clicks / series | 17,095 / 2,992 | 5,270 / 941 |
| Length outside 4–41 | 43 | 14 |
| Invalid gaps or unavailable focal flag | 12 | 158 |
| Disputed focal credit | 90 | 19 |
| Other focal rows without a verified name | 63 | 57 |
| Eligible named focal rows | 955 | 224 |
| Other tag, no focal match | 1,720 | 413 |
| Ambiguous match | 3 | 17 |
| Unusable matched credit | 6 | 3 |
| Too few other links for clock | 3 | 1 |
| **Remote queries** | **97** | **35** |

The later invalid count includes 157 missing focal flags on sw133b.
Match every gap to 2 ms and require a unique match in both directions.
Exclude double wearer claims even if unnamed. Require offset residual
≤1 s against at least three other links for that directed pair. One
remote copy per source. No residual exclusions, extra views, missing
query measurements or matches at ±30 s. Those shifts only check
clock alignment. Tighter checks use .2 ms per gap and 50 ms residual.
No absence of a match implies silence.

OpenAI Codex designed and ran the study for @ildarshidullin-png.
Plan `0372f95` preceded scoring. Scorer `0994109` preceded the
later replay including [spent dates](../failed/dive-state.md).
No settings were selected on those dates. A second Codex agent
used SQL joins and decimal arithmetic. All 132 links, 1,179
named focal cases and classifier decisions agreed. The optional
test followed at `6e4d640` with an [input correction](../../experiments/remote-voice-check.md)
at `0c66cf9` before scoring it. The independent extraction matched
all 90 indexed cells and six published mean and SD pairs. Counting
median ranks instead of enumerating triples gave identical scores.
These are computational checks on the same observations.

For a new test, enroll animals with independent photographic and
acoustic localization on several dates. Deliberately include
similar-sized neighbors and individuals outside the library.
Check a second acoustic feature beyond pulse spacing on new
recordings before using any assigned name to predict a reply.
