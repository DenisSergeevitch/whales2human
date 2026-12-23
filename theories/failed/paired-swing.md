# Did the second whale swing farther after a shared coda?

T-429 · [#436](https://github.com/DenisSergeevitch/whales2human/pull/436)
· @vezmenov with OpenAI Codex for design, scoring and a second calculation
· [Plan](../../experiments/paired-swing-plan.md)
· [Reproduce](../../experiments/README.md#paired-swing)

**Retire the two-to-one forecast.** After a series attributed to A
and marked on both tags, B's swing increased more than at the nearby
comparison time in **24 of 50** earlier pairs of windows and **12 of
28** on 1 April. The forecast lost to even odds on both panels.

[@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found unusual movement even before a coda. In a
[recount](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7898856670)
using the same 36 calls after eight seconds of marked quiet, swing
outranked controls in 50.88% of comparisons within a minute and
68.61% farther away. Here we use nearby controls, measure a change
and match both animals' earlier movements. This is a different
sample. It allows calls close together and does not exclude future
replies. All dates had been studied. The April 2015 result was
computed separately after recording the earlier scores.

## From two clocks to one comparison

The [S19A annotations](../../SOURCES.md#s19a-retagged-deployment)
must give A a wearer credit and show the same series as a nonwearer
arrival on B. Require 3–41 clicks with positive intervals, same
count, every gap within 2 ms and both end and start offsets within
.5 s of [@Takexito's T-244 clocks](vowel-move.md). Use one-to-one
matches only. Discard possible double wearer credits, even away
from the offset. The clocks and role checks use full-record metadata.
The forecast assumes the matched series is identified. These are
recorded arrivals. An echo, wrong attribution or a whale ignoring
the sound is possible.

| Date | X / Y | Gap matches | Densest 3 s | Y minus X (s) | Within clock | Eligible A→B | Scored X→Y / Y→X |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 119a/b | 77 | 75 | −1870.1607 | 75 | 24 | 3 / 6 |
| 19 Mar 2015 | 078a/c | 9 | 9 | −2466.8383 | 9 | 8 | 3 / 1 |
| 31 Mar 2015 | 090a/b | 179 | 176 | −1449.7150 | 176 | 78 | 28 / 9 |
| 1 Apr 2015 | 091a/b | 88 | 60 | −2000.2020 | 60 | 48 | 14 / 14 |
| 12 May 2016 | 133a/b | 9 | 9 | −109.2380 | 9 | 0 | 0 / 0 |

The table shows recounted medians. Screening uses the published
three decimals. Of 329 clock matches, 167 failed the role requirement,
including all nine on the uncredited 133b pairing. Four more failed
the double-credit guard. There were no ambiguous links in the clock
windows. Of 158 eligible pairs, 67 issues were within eight seconds
of an earlier retained cue in that direction, 13 had no control
and none failed sensor coverage.

Use each tag's [S06](../../SOURCES.md#s06-depth-and-posture) clock.
Freeze A at its last click, B one second after the last arrival
on B. Swing is the angle in degrees between the body axis at the
start and end of eight seconds, computed from pitch and heading.
Predict that B's next swing minus its preceding swing will exceed
the corresponding difference at a matched time with probability
2/3. Use the same signed shift of 10–60 whole seconds on both
clocks. Require no marked coda overlapping the preceding three
seconds on either tag, similar depths and vertical directions,
then match on both recent swings and depth changes. The forecast
is a relative comparison conditional on a control. The control
may be later. It cannot serve as a live warning.

## Did the increase win?

Loss is the mean negative log probability, in nats. The even
forecast scores .693147 throughout. Dates get equal weight,
including the small 078 sample.

| Cases | Wins | Win share | Loss at 2/3 | Gain |
| --- | ---: | ---: | ---: | ---: |
| 119 | 6/9 | .66667 | .636514 | +.056633 |
| 078 | 2/4 | .50000 | .752039 | −.058892 |
| 090 | 16/37 | .43243 | .798873 | −.105726 |
| Earlier dates | 24/50 | .53303 | .729142 | −.035995 |
| Later 091 | 12/28 | .42857 | .801549 | −.108402 |

Omitting each early date costs .082309, .024546 or .001129 nats
respectively. This includes dropping the pair with the suspect
119b compass noted in #429. The exact sign-flip tail on date
win shares centered at .5 was .50 early and 1 on the single
later date. Both directions lost pooled over dates (20/48 and
16/30, equal-date gains −.089836 and −.090523). These are few
encounters with correlated windows.

The analogous change ending at issue won .33884 early and .50000
later. The raw next swing won .56006 and .28571. Matching on recent
swing affects the before comparison. At S19A lines 2609/2700 B went
from 4.41° to 12.03°, against 4.82° to 5.18° twelve seconds earlier.
On the very next case, 2611/2702, B fell from 12.03° to 8.57°,
against 11.94° to 12.24° eleven seconds earlier. The shared interval
illustrates the dependence.

## Trying to reverse the loss

| Selection | Early wins | Early gain | Later wins | Later gain |
| --- | ---: | ---: | ---: | ---: |
| Match only B's movement | 25/54 | −.122734 | 9/28 | −.182668 |
| Controls earlier only | 21/39 | +.056633 | 11/23 | −.073960 |
| Within 30 seconds | 25/46 | +.104493 | 12/28 | −.108402 |
| Disjoint B windows per direction | 7/19 | −.103324 | 5/10 | −.058892 |

Neither the .1 s clock screen nor requiring four clicks changed
the primary counts or scores. Earlier-only won 3/3 on 119 and
the shorter window won 3/3 on 078. Each tiny sample got a third
of the weight. Neither variant helped later. A diagnostic chosen
after the early scores held the cues fixed across primary, earlier,
shorter and earlier-within-30 s comparisons. The same 36 earlier
cues won 17, 20, 19 and 21 times, 16 in all four. Among 21 later
cues the counts were 9, 10, 9 and 11, seven in all four. A separate
implementation with decimal timing and unit-vector chord lengths
reconstructed all 78 selected shifts and outcomes.

After [independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/436#pullrequestreview-6434287920)
the double-credit guard now rejects nonpositive gaps before
considering even distant matches. Raw clock diagnostics still
count the original matches. The checker now also excludes blank
roles, requires a wearer credit on both deployments, and verifies
all three outcome columns and the date-weighted scores. Neither
the selected cases nor the primary logs changed.

Median absolute control distances were 19.5 and 18.5 s. No exact
control center repeated in a direction, but 36 and 24 comparisons
had overlapping or touching B windows within the pair or with
earlier selections. Just 11/50 earlier and 0/28 later control
centers fell between the first marked start and last marked end
of the cue's B recording label. Of those 11, seven followed the
cue. These brackets do not establish annotation coverage. A
comparison without a mark may contain calls.

For a new test seek continuously annotated sound on both wearers
with independently synchronized clocks, stable headings and enough
isolated bouts for non-overlapping comparisons. No conclusion about
perception or a general absence of responses follows here.
