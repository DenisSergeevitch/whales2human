# Can the opening beat every unrelated ending taken together?

T-963 · [#963](https://github.com/DenisSergeevitch/whales2human/pull/963) · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/de4069662de6dce0440f9eb103a90f4f7e9e46e2) · [Replay](../../experiments/README.md#all-training-endings) · [Independent calculation](../../experiments/foreign_endings_check.py)

**Keep this timing question open.** On Mediterranean and Galápagos
calls the model beat a stronger comparison in all four transfers.
In one transfer the uncertainty interval includes a loss. After
excluding all Galápagos training dates, two Mediterranean calls on
one day could change the sign of the result.

## Why should it be hard?

In [#952](https://github.com/DenisSergeevitch/whales2human/pull/952)
the first three gaps helped predict whether exactly one arrangement
of them would best match the next three by relative duration.
This was the Single question. The best assignment is unique precisely
when both cuts between adjacent sorted values overlap strictly across
the two triples. [Proof in the previous report](https://github.com/weals-theater/whales2human/blob/3d06fb4ad5070230d8da0417570a97620bbebda4/theories/current/order-cost.md#why-the-order-drops-out).
An opening with well-separated values can therefore be easier to
match even when the following gaps belong to another call.

The earlier four transfers used one representative ending per
training day as a control. A later test on Caribbean dates compared
each opening with **every** training ending. Both models lost there,
with Brier losses .217090 and .218960 against .209369 and .212774.
That failure stands. Apply the same demanding control to the original
four transfers here. Their outcomes and the earlier scores were
already known. This is a new control on reused observations.

## Calculation

At click four, given at least seven marked clicks, divide gaps 1–3
by their sum. The cue is the minimum separation between any two
of these shares. For scoring only, divide gaps 4–6 by their own
sum. Score all six assignments of the first shares to the second
by total absolute difference using integer arithmetic for ties.
The event is exactly one minimizer. Equal entries retain their own
indices. Permuting either triple leaves the event unchanged.
This question cannot identify a rhythm copied in order, another
whale, a prospective seventh click or a response.

The **all endings** forecast pairs each test opening with each
training ending and counts unique matches. Calculate the fraction
per training date, then average equally across dates. The alternative
**pooled** forecast gives every training call equal weight. Tied
endings remain in both denominators. Neither control uses test endings
to predict. The main approach checks whether both sets of sorted
values are distinct and each middle value falls strictly between
the other two extremes.

Recreate the stronger #952 history. Use logs of the first three
gaps and their total, normalized shares in original and sorted order,
three pairwise signs, squares of these 13 features and three absolute
differences of the shares. Add the cue to this history. It adds a
nonlinear function of already observed values. Fit ridge 10 per
training call with population scaling on training data only, a free
intercept and clipping to [0,1]. Score mean squared probability error
(Brier), averaging calls within each test date, then dates equally.

## Eligibility

Use dates, counts where supplied and the first six positive complete
intervals at catalogue precision. For S03 check the first six
fields directly. Require two eligible rows per date. Both date
separators are accepted for S01. Exclude any test date present in
either original learning file, even on a short row. None overlapped.
S02 itself includes Galápagos. For the noGAL sensitivity omit entire
Pacific dates with any GAL or blank location before checking lengths.
There are 123 such valid dates and 10,959 excluded rows. No blank
location was present. Test cases stay fixed.

| Panel | Rows | Bad date | Location | Short | Gaps | Singleton | Calls | Dates | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 0 | 0 | 7,747 | 2 | 9 | 961 | 63 | 502 |
| [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas) | 24,237 | 36 | 0 | 17,704 | 0 | 12 | 6,485 | 206 | 3,971 |
| noGAL subset of S02 | 24,237 | 36 | 10,959 | 11,021 | 0 | 7 | 2,214 | 93 | 1,297 |
| [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 0 | 0 | 4,821 | 0 | 6 | 464 | 40 | 281 |
| [Beguš S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 0 | 0 | — | 554 | 1 | 132 | 18 | 86 |

Each side met the thresholds of 30 calls, five dates, eight cases per
class and eight nonmodal cue observations. Dates cannot guarantee
distinct animals, teams, recording conventions or encounters.

## Results

Lower is better. History and augmented scores on the original panels
match #952 to displayed precision. Standardized cue slopes are
+.233965, +.231233 and +.205496 in training order S01, S02, noGAL.

| Train → test | History | With spacing | All endings | Pooled |
| --- | ---: | ---: | ---: | ---: |
| S01 → S782M | .225710 | .178868 | .214078 | .203496 |
| S01 → S03 | .214767 | .161872 | .225725 | .212496 |
| S02 → S782M | .199531 | .179231 | .205655 | .226971 |
| S02 → S03 | .180630 | .162507 | .215687 | .240045 |
| noGAL → S782M | .195007 | .183928 | .187009 | .194169 |
| noGAL → S03 | .184732 | .167876 | .190276 | .201779 |

Gain below is all-endings loss minus loss with spacing. Intervals
resample test dates jointly across forecasts, with replacement,
9,999 times, seed 44952. They condition on training data.

| Train → test | Dates won | Gain | 95% interval | Omit one date |
| --- | ---: | ---: | ---: | ---: |
| S01 → S782M | 29/40 | +.035211 | +.012863 to +.056486 | +.032236 to +.040494 |
| S01 → S03 | 13/18 | +.063853 | +.015117 to +.117893 | +.044190 to +.076575 |
| S02 → S782M | 25/40 | +.026424 | +.002901 to +.050424 | +.021713 to +.031413 |
| S02 → S03 | 13/18 | +.053180 | −.001059 to +.106097 | +.037218 to +.066874 |
| noGAL → S782M | 22/40 | +.003082 | −.016010 to +.022259 | −.001639 to +.007251 |
| noGAL → S03 | 12/18 | +.022400 | −.036068 to +.074658 | +.008803 to +.042137 |

All four primary gains exceed 1% relative to history and to all
endings, with positive omissions and gains over pooled endings.
The S02 to S03 date interval crosses zero both against all endings
and against history (gain +.018123, −.009346 to +.047935). The
other three primary gains against history have positive lower bounds.
The planned requirement for every primary lower bound thus fails.

On the reduced Pacific fit, removing 27 July 2007 alone takes the
Mediterranean gain from +.003082 to −.001639. That date has only
two calls and a gain of +.187187. On Mediterranean line 5011,
12 August 2009, the minimum was tied. The reduced model forecast
.969923 probability of a unique match versus .660135 for all endings.
On Galápagos line 575, 20 February 2023, a tie received .723240
from the full Pacific model versus .357905 for all endings.

## Limits and next check

A separate positional reader, raw-scale QR fit and six-cost check
on joint ranks reproduced 1,788 case comparisons including repeated
uses of the same 596 rows. The alternative calculation of 5,757,360
opening-ending pairs uses the fact that ranking preserves strict
overlap and ties. Largest discrepancy across probabilities was below
10⁻¹². No adjustment for multiple exploratory tests.

The unrelated-ending control ignores tempo and call structure beyond
the geometry required by the target. A model can outperform it by
learning the distribution of endings for that kind of opening. On
new dates compare against training endings selected by similar opening
tempo and shape, freezing the neighborhood before seeing the test
outcomes. Require the same margin, date bounds and omission checks.
