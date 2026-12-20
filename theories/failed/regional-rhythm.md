# A regional rhythm was easy to recognize but hard to use as a cue

T-204 · @Waland2 with OpenAI Codex · [#204](https://github.com/DenisSergeevitch/whales2human/pull/204) ·
[Plan](../../experiments/regional-rhythm-plan.md) · [Replay](../../experiments/README.md#regional-rhythm)

**Retire the rule that doubles the odds of a match.** On seven dates off
Dominica, the next recorded call of the presumed tag wearer B had the
distinctive rhythm after 59 of 63 such openings by another voice A.
**All 59 continued B's previous rhythm.** On three later dates 12/12
matched. Just one of those 12 was a change, and its source assignment
is uncertain. The evidence for an individual response remains open.

## How regional is this rhythm?

[Gero, Whitehead and Rendell](../../SOURCES.md#s82r-recording-identifiers)
describe the Eastern Caribbean 1+1+3 coda. At click five we can already
test a broader pattern. Each of the first two gaps must exceed both
remaining gaps, and together they must last at least 1.4 times as long.
Unlike [W03](../../discoveries/paired-starts.md), we allow any pace and
further clicks. This measures resemblance. It cannot assign a clan.

| Archive | Exactly five | Average across dates | Five or more |
| --- | ---: | ---: | ---: |
| [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), Dominica 2005–12 | 1,756/3,390 (51.8%) | 54.2% on 79 dates | 2,048/4,380 |
| [Hersh et al., S02](../../SOURCES.md#s02-pacific-codas), Pacific | 73/7,005 (1.0%) | 2.1% on 218 dates | 313/16,663 |

The gap clears ten percentage points both ways. Removing one date at
a time gives 53.6–54.9% versus 1.9–2.1% for five clicks. The Pacific
counts by archive clan are REG 6/4,385, PO 0/609, SH 40/589, RI 10/287,
PALI 11/312, FP 5/551, SI 1/136 and unassigned 0/136. All five-click
records have dates. Eight longer Pacific records lack a day. Archive
selection, teams and eras differ. These are descriptive references
only. We have no Pacific recipient comparison.

## What could be predicted at the fifth click?

Within one recording, take the first A fifth after B starts. Require A
to have begun after B started and B to have started within 20 s. Exclude
B still calling or a B mark in the last 300 ms. Predict the rhythm of
B's immediate next **marked** start 0.1–10 s later. Fewer than five
clicks count as lacking the pattern. Missing follow-up stays unscored.
This does not test the decision to call.

The history forecast knows B's last pattern, count and span, elapsed
time, how often both roles started or used the pattern recently and
A's span to five. When A has the pattern, change probability *p* to
*2p/(1+p)*. Otherwise leave it alone. Fit on the other development
dates, then all seven for the three later dates. Lower squared
probability error (Brier) is better. Each date carries equal weight.

| Date | B pattern after A pattern | After other A | History | Double odds |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/1 | 1/5 | .185930 | .219409 |
| 2014-04-24 | 10/10 | — | .000646 | .000166 |
| 2014-04-29 | 1/1 | — | .002081 | .000545 |
| 2015-03-02 | 21/24 | 3/4 | .058504 | .064692 |
| 2015-03-19 | 10/10 | 1/1 | .008949 | .006436 |
| 2015-03-26 | 17/17 | 4/12 | .072232 | .071302 |
| 2015-03-31 | — | 1/1 | .011255 | .011255 |
| **Development** | **59/63** | **10/23** | **.048514** | **.053401** |
| 2016-04-12 | — | 0/2 | .349544 | .349544 |
| 2018-05-20 | 9/9 | 3/11 | .090494 | .089214 |
| 2018-05-23 | 3/3 | 5/7 | .257893 | .250319 |
| **Transfer** | **12/12** | **8/20** | **.232644** | **.229692** |

Both sets met the count floors. The [initial rule](https://github.com/Waland2/whales2human/blob/beea0ff4e25c0715264b868790e37006b0d78412/experiments/regional-rhythm-plan.md)
failed on development. It needed a saving of .002 in **both** sets
plus stability and timing specificity. On flagged cases alone the
errors went .058448 → .092069 and .157394 → .143348. Fitting the
cue weight instead gave .051447 and .216545 overall. Assigning 75%
to B repeating gave .079507 and **.129167**.

* Removing each date from the mean gave savings of −.006120 to
  −.000121 and +.000640 to +.004427. Refitting without March 26,
  the largest group, gave −.005543 and +.004208. Pooling cases
  gave −.003642 and +.003167.
* Requiring 0.5 s lead gave −.004890 and +.003308. Keeping only
  targets with at least five clicks gave −.000104 and +.003181.
  No A and target had all four opening gaps within 2 ms.
* Rotating A's pattern labels within recordings preserved the baseline
  and local runs. Only three recordings (19 cases) and two (9 cases)
  allowed changes. Add-one upper tails from 999 draws were .910 and
  .885. Enumerating every shift afterward gave **198/216 and 16/18**
  doing at least as well. Most flags were fixed by the recording.

## What drives the reversal?

The most costly miss, [S01](../../SOURCES.md#s01-dominica-dialogues)
rows 3201 → 3202 → 3203, moved .547 to .707 before a four-click
target. A began at 30,876 s, **after** the W02 suspected release
at 30,655 s on 106a. Three nominal wearer cases lie beyond that limit.
They cannot support wearer attribution. Preserve the original role
score above. On the 83 remaining triples, refitting history alone gave
.022830 → .022801. Adding [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
depth, pitch and prior changes gave .022755 → .022428. Both savings
fall below .002. Even with motion, dropping one date gives only
+.000112 to +.000832. Another miss on March 2, rows 1240 → 1241 →
1242, moved .334 to .500 yet B kept the other class 7.91 s later.

After development we counted cases where copying A and repeating B
disagree. B repeated in **11/11** across five dates and **7/10** on
two later dates. Keeping the first disagreement per recording gave
8/8 and 3/5. Separately excluding any overlapping calls gave 8/8
and 7/10. Those perfect development counts did not carry over.

On May 23, [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
`sw143a_Coda_4`, rows **3 → 5 → 4** in time order, B switched into
the pattern 691 ms after A's fifth click. The forecast rose from
.039 to .076. This single case supplies **77%** of the date-weighted
saving. Omitting it after scoring leaves .208016 → .207323, a saving
of .000693. All 11 other flagged matches repeated B.

### Can we separate the voices?

* [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  provided a second labeling of the same development recordings.
  Eighty triples matched uniquely on tag, timing, gaps and focal status.
  Their original predictions scored .069078 → .077817. Thirteen
  incomplete audit rows were unusable. Median pulse spacings **within**
  clicks grouped the two B calls apart from A in 36 triples, including
  only two disagreements. Those 36 scored .158235 → .157210. Two
  favored separating the earlier B instead, zero the later B, 35 were
  unclear and seven lacked measurements. This audit uses later clicks.
* After transfer we applied the [T-108](early-entry.md) waveform
  comparison to the first two clicks of each call in all 30 May
  triples. Only `sw140b_Coda_25` rows 5 → 6 → 7 passed. B repeated
  against A. In the May switch, within-call similarity reached at least
  .814. A matched the earlier and later B at .676 and .638, both above
  the .55 ceiling, and the two B calls reached only .544 against .65
  required. This leaves the assignments unresolved. Orientation, echoes
  and propagation can change waveforms. The recorder cannot establish
  direct paths or what B heard.

## Coverage and next test

Use [T-108's views](early-entry.md#coverage) with S01 role 1 or the
focal label as B. A pools other labels. Exclude 577 alternate S01
views after screening 90 disputed wearer credits across tags. Skip
the six spent dates. Use sw103a from S19A and 17 of 27 launch sheets
from S04, excluding ten disputed or incompletely labeled sheets
(359 calls). No cross-tag May gap duplicates of ≥4 clicks remained.
These are reused observations. A recording ID need not be an encounter.

| Selection in order | Development | Transfer |
| --- | ---: | ---: |
| Recording IDs or sheets / codas / marks | 101 / 2,453 / 13,891 | 31 / 533 / 2,902 |
| B starts | 860 | 275 |
| No intervening A fifth | 433 | 170 |
| Wrong order or too old | 166 | 42 |
| Recent B mark / B still calling | 91 / 4 | 14 / 2 |
| Contested history / cue | 47 | 6 |
| Missing or late / too soon | 22 / 3 | 8 / 1 |
| Contested target | 8 | 0 |
| Scored forecasts / recording IDs | 86 / 30 | 32 / 12 |
| Distinct codas / marks in triples | 223 / 1,301 | 84 / 505 |

Roles, disputed credits, competing marks within 2 ms and continued
calls are retrospective screens. Annotation can create or miss
apparent interactions. Codex designed the test and independently
rebuilt consecutive B pairs with decimal timestamps, solved the
ridge equations separately and checked every May comparison by
direct lag search. All 118 triples, three probabilities per triple
(within 10⁻⁸), archive counts and waveform scores (four decimals)
agreed. This checks arithmetic on the same data.

The next test needs new synchronized tags in more than one region,
independent locations and enough disagreements in both directions
on several dates. Compare local rhythms at matched pace and movement
before asking whether a whale adopts a pattern it was not already using.
