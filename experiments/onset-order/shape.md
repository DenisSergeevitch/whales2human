# Why did both series shorten in 32 of 40 pairs?

[PR #1224](https://github.com/DenisSergeevitch/whales2human/pull/1224) ·
@Nafarion with Codex · [Plan](shape-plan.md) frozen at `3243cfc2e`
after seeing the [original outcomes](../../theories/failed/onset-order.md).
[Reproduce](../README.md#onset-order-at-click-four) · exploratory.

**Two things account for much of the count.** Each series very often
shortened, so most of the overlap was inevitable. For large changes a
familiar pattern stood out. In 15 of 17 pairs with a drop of at least
20% in both series, both followed the same two-long, two-short rhythm.
This says little about how the animals came to use that rhythm.

## How much overlap was possible?

We reused the 40 pairs where both directions scored on the seven S01
development dates. This selects 80 calls with two relatively even initial
gaps, starts 10–250 ms apart, two marked fourth clicks and limited
interference. Each row appears once. Shorter means the third gap was
below the mean of the first two in that row. Even a tiny decrease counts.
Ordering refers to arrivals at one recorder. These are selected local
role labels. They do not establish two independently identified whales.

| Date and view | Pairs | Earlier shorter | Later shorter | Both | Both ≥20% shorter | Both ≥20% and both split fives |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 · 061b | 21 | 15 | 16 | 13 | 10 | 9 |
| 2015-03-19 · 078a | 2 | 2 | 2 | 2 | 0 | 0 |
| 2015-03-26 · 085a | 11 | 11 | 11 | 11 | 7 | 6 |
| 2015-03-31 · 090a | 6 | 6 | 6 | 6 | 0 | 0 |
| S01 | 40 | 34 | 35 | 32 | 17 | 15 |
| 2016-04-12 · S19A 103a separately | 5 | 2 | 1 | 1 | 0 | 0 |

At least **29** pairs must overlap since 34 + 35 − 40 = 29. Randomly
reassigning the later results to earlier ones gives 34 × 35 / 40 =
**29.75** expected. That uses the observed rates. It cannot say why
the rates were high. More importantly, it mixes very different days.
All eight exceptions came from March 2. On each other date every
permutation gives exactly the observed count.

We kept the margins within each block and convolved the exact
hypergeometric count distributions. L means both opening gaps were
≥200 ms, O covers the rest. Classes retain earlier/later order.
The tail counts outcomes at least as large as observed.

| Block | Expected of 40 | Upper tail | Pairs in blocks with variable totals / dates | Expected for ≥20% | Upper tail for ≥20% |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 29.75 | .018 | 40 / 4 | 13.65 | .029 |
| Date | 30.43 | .115 | 21 / 1 | 15.10 | .127 |
| Date and opening classes | 30.73 | .199 | 21 / 1 | 17.02 | .669 |
| REC, ordered roles and classes | 32 | 1 | 0 / 0 | 17 | 1 |

Even for ≥20%, only two dates could vary within date and classes
(25 pairs), and none within the 26 most local blocks. Neither test
meets the three-date support rule. A forced match in the last row
is uninformative. These tails assume exchangeability inside blocks.
Repeat callers, serial dependence and selection of a striking result
make a pooled tail especially hard to interpret.

## What could the first two gaps explain?

We used [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
with exactly the [original tags, dates and exclusions](plan.md).
From 2,490 rows, 1,746 failed the opening requirement, one lacked a
usable fourth, 190 had another marked start within ±250 ms and 32 had
a competing mark within 2 ms. The remaining 521 reference calls lack a
nearby **annotated start**. An unmarked neighbor remains possible.

| Reference opening | Any shortening | ≥20% shorter |
| --- | ---: | ---: |
| L | 220/244 (90%) | 207/244 (85%) |
| O | 179/277 (65%) | 67/277 (24%) |

For each pair, exclude its entire date from that reference set. Multiply
the two empirical shortening rates assuming independent continuations.
Compare with squaring the rate ignoring opening class on the same dates.
This retrospective model conditions on both prefixes and continuations.
It does not use the completed call type. Brier error is squared probability
error averaged within then across dates, lower is better.

| Event and reference | Observed | Expected ignoring opening | Expected using opening | Brier before → after |
| --- | ---: | ---: | ---: | ---: |
| Any, class | 32/40 | 21.51 | 28.34 | .185 → .255 |
| Any, both gaps matched within factor 1.15 | 32/40 | 21.51 | 30.74 | .185 → .196 |
| Any, class on same date outside REC | 28/36 | 18.81 | 21.51 | .291 → .410 |
| ≥20%, class | 17/40 | 8.05 | 19.32 | .225 → .088 |
| Any, S19A 103a | 1/5 | 2.93 | 3.83 | .309 → .564 |
| ≥20%, S19A 103a | 0/5 | 1.38 | 3.08 | .076 → .423 |

**The simple model fails for any shortening.** It comes within ten
percentage points overall but makes individual predictions worse.
For March 2 it expected 17.60 versus 13 observed. On March 31 it
expected 2.32 versus six. The errors cancel in the total. Removing
each development date and refitting left Brier gains from −.0860 to
−.0028. The same-date check abstained on four pairs with fewer than
ten references for a member. On 103a the tighter match covered four
pairs (zero observed vs 2.90 expected).

**The size of the change matters.** For the planned 20% sensitivity
the class model improved Brier error on every contributing date,
with refitted deletion gains +.113 to +.152. Both L series shortened
by ≥20% in 16/23 LL pairs, compared with 1/6 mixed and 0/11 OO.
Yet all 11 OO pairs shortened at least a little. The median smaller
drop of the two was 33.8% for LL, 0.5% mixed and 8.8% OO.
The [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
check on a separate, previously studied day contradicted a broad
interpretation. Four of five pairs were LL and none shortened jointly
by ≥20%. No other S19A view was used.

The [W03 split five](../../discoveries/paired-starts.md) requires exactly
five clicks with two 200–320 ms gaps then two 100–200 ms gaps, the
first two totaling ≥1.4 times the last two. This **uses the answer**.
Its 15 matches describe the large drops and cannot serve as a forecast.
Rows 1917/1918 illustrate it. Rows 2304/2305 both shortened but failed
the joint 20% rule. Rows 430/431 both had L openings without shortening
together. The 40 pairs span 13 excerpts. Omitting the largest
(sw061b003) leaves 21/26. The original −2/+2 ms role shifts, rebuilding
selection, give 35/46 and 32/42. Excerpt deletion, median drops and the
intersection with completed types are post-score diagnostics.

The [preceding histories](advance.md) show that 11 of these 15 pairs
already had the split rhythm on both tracks. Only two followed two
regular prefixes, both on March 26.

## Could one fourth click help predict the other?

At B3, the first two B gaps and earlier arrivals were available on the
annotation clock. Of 147 original decisions, only **18** had a regular
A opening with a clean A4 at least 50 ms before B3. All 18 scored.
Truncating the marks at B3 preserved availability and direction. Among
the 32 joint cases, **22** lacked that much lead in either direction,
even before testing mark quality. This cutoff is a forecast convention,
not a bound on reaction time. It leaves earlier signals open.

Move B's own class probability one fifth of the way toward A's observed
shortening indicator. B shortened in 11/18 cases. Equal-date Brier error
fell from .29312 to .27949. But A shortened in 16/18, leaving only two
opposite cues, both on March 2. This misses both the 20-score and
five-per-cue floors. Omitting March 2 reversed the gain to −.00154.
No cue qualified on 103a. A deliberately unavailable control with A4
≥50 ms **after B4** also improved the score (.10448 to .07135 on 33
other S01 decisions, .44019 to .29959 on four on 103a). The subsets
differ. This illustrates how a gain can arise without a timely cue.

The cue test is **inconclusive**. The clock, unresolved movement,
possible echoes and role uncertainty from the original analysis remain.
[#384](../../theories/failed/third-gap.md) predicted the duration of
B's third gap. Here the outcome is whether it shortened. Unlike #307
and #776 we use neither return periods nor a predicted sex match.
The same archived encounters recur across tests. The SQL recount
reproduced the counts, main class estimates and Brier errors.

A decisive follow-up needs new dates with enough variation **inside**
each exchange. Use independently localized pairs with paired motion,
match each series' preceding rhythm and activity, and forecast the
later change before either fourth click. Then test the extra information
from a verified early fourth arrival on the same eligible histories.
