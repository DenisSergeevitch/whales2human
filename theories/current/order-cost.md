# Can three gaps predict a unique match to the next three?

T-952 · [#952](https://github.com/DenisSergeevitch/whales2human/pull/952)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Original plan](https://github.com/weals-theater/whales2human/commit/69d2c31821025e0086b82d050ab4926ff0445524)
· [Caribbean extension](https://github.com/weals-theater/whales2human/commit/e2bf9a40b8081bb20cbdd91a979853dbc06b6c80)
· [Replay](../../experiments/README.md#three-gap-assignments)
· [Independent calculation](../../experiments/order_cost_check.py)

**Minimum spacing improved all four external predictions of uniqueness,
but the Caribbean test exposed a simpler explanation.** On 1,610 calls,
pairing each opening with unrelated training endings beat both models.
Uniqueness measures how two sets of gaps overlap. It cannot tell us
whether the order of a rhythm was repeated.

## What is being predicted?

At click four, divide the first three intervals by their sum to get
x = (u, v, w). For scoring, form y in the same way from the next three.
Compare all six permutations of x against y by summing absolute
differences between matched entries. Equal values retain their separate
positions. Compute ties exactly using integer ticks and multiplying
by the other triple's total. These are within-call tests conditional
on seven marked clicks. They do not forecast a seventh click, assign
callers or identify a response.

| Test | Larger opening cue | Predicted event |
|---|---|---|
| Single | Larger minimum separation between any two entries | Exactly one permutation minimizes cost |
| Middle | v closer to one third | All minimizing permutations keep v in the middle |
| Direct | Larger distance between u and w | Original costs less than reverse |
| Right | Larger min(u,v) − w | (w,u,v) costs less than original |

Single and Middle passed the [13-test screen](https://github.com/weals-theater/whales2human/tree/b8d3ac8856213bd986041f3f89f693153815367a/experiments/rhythm-tests/continuation).
Direct and Right improved on history but missed other controls. All
catalogues were used in earlier work. Train separately on [Sharma et al.
S01 Dominica](../../SOURCES.md#s01-dominica-dialogues) and
[Hersh et al. S02 Pacific v2](../../SOURCES.md#s02-pacific-codas).
Exclude every valid training catalogue date from [Hersh et al. S782M
Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects) and
[Beguš S03 Galápagos](../../SOURCES.md#s03-galapagos-codas).
For [Vachon et al. S28V FULL](../../SOURCES.md#s28v-caribbean-repertoires)
exclude every valid date of those four catalogues. S02 includes
Galápagos. Date separation cannot guarantee distinct animals or
independent annotations.

| Source | Rows | Bad date | Overlap | Short by count | Missing or invalid gaps | Singleton | Kept | Dates | Single |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 8,719 | 0 | 0 | 7,747 | 2 | 9 | 961 | 63 | 502 |
| S02 | 24,237 | 36 | 0 | 17,704 | 0 | 12 | 6,485 | 206 | 3,971 |
| S782M | 5,291 | 0 | 0 | 4,821 | 0 | 6 | 464 | 40 | 281 |
| S03 | 687 | 0 | 0 | — | 554 | 1 | 132 | 18 | 86 |
| S28V | 18,063 | 0 | 8,596 | 7,849 | 1 | 7 | 1,610 | 56 | 904 |

Require six positive finite intervals and at least seven clicks where
a count exists. S03 uses the first six fields directly. Keep dates
with two or more eligible cases. All comparisons met the support
rule on both sides of 30 cases, five dates, eight cases per class
and eight observations away from the most common cue value.

## Reproduction and stronger controls

Initial history uses the logs of three opening intervals and their
sum, normalized shares in observed and sorted order and the signs of
three pair differences. Stronger history adds all 13 squares and
all three absolute differences between shares. Direct now duplicates
one column. Right is a linear combination since min(u,v) equals
(u + v − abs(u − v))/2. Their addition can still change a ridge
penalty. No cue adds a new measurement.

Fit ridge 10 on individual training calls with training scaling and
a free intercept. Clip probabilities to [0,1]. Average Brier errors
within each date then equally over dates. Lower is better. Compare
with training prevalence and shifting only the cue forward half the
test date's rows, rounded down and wrapped in file order.

| Test | Train → test | Initial | + cue | Prevalence | Initial shift | Stronger | + cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | S01 → S02 | .245324 | .222139 | .246667 | .289990 | .211316 | .200944 |
| Single | S02 → S01 | .241376 | .210811 | .249825 | .272405 | .205487 | .192013 |
| Middle | S01 → S02 | .203744 | .180558 | .211471 | .220817 | .188903 | .179224 |
| Middle | S02 → S01 | .183104 | .170714 | .177362 | .217420 | .170659 | .167040 |
| Direct | S01 → S02 | .241532 | .232461 | .248863 | .264835 | .236987 | .236705 |
| Direct | S02 → S01 | .283179 | .280280 | .250053 | .286191 | .270292 | .270250 |
| Right | S01 → S02 | .244665 | .242966 | .244629 | .259343 | .250737 | .250486 |
| Right | S02 → S01 | .267145 | .266153 | .252452 | .272585 | .268450 | .268438 |

The plan quoted .170715 for Middle on S01 from the rounded screen
value .1707145. The direct calculation gives .1707144607. This
rounding difference does not change the result.

## Original external tests

For each training date choose the actual y closest in absolute distance
to its three coordinate medians, breaking ties by earliest file line.
Template is the fraction of these dates yielding the event if that
ending replaced the unknown y. Neither this control nor the fitted
model uses a test ending in prediction.

| Test | Train → test | Stronger | + cue | Prevalence | Shift | Template |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | S01 → S782M | .225710 | .178868 | .245149 | .240015 | .277107 |
| Single | S01 → S03 | .214767 | .161872 | .242506 | .250722 | .290618 |
| Single | S02 → S782M | .199531 | .179231 | .235747 | .247061 | .209810 |
| Single | S02 → S03 | .180630 | .162507 | .222479 | .229046 | .225461 |
| Middle | S01 → S782M | .229272 | .204530 | .274687 | .271674 | .259448 |
| Middle | S01 → S03 | .198074 | .168408 | .217912 | .288868 | .183789 |
| Middle | S02 → S782M | .211057 | .196210 | .254337 | .334171 | .200272 |
| Middle | S02 → S03 | .193892 | .150701 | .212970 | .402952 | .129902 |
| Direct | S01 → S782M | .193034 | .192404 | .246675 | .199837 | .177027 |
| Direct | S01 → S03 | .252848 | .252564 | .246264 | .249642 | .221417 |
| Direct | S02 → S782M | .172735 | .172706 | .246505 | .178387 | .153556 |
| Direct | S02 → S03 | .174516 | .174564 | .246072 | .171428 | .182593 |
| Right | S01 → S782M | .222418 | .222023 | .239206 | .229215 | .203591 |
| Right | S01 → S03 | .268443 | .268927 | .242975 | .255907 | .238742 |
| Right | S02 → S782M | .195224 | .195162 | .219015 | .200320 | .178382 |
| Right | S02 → S03 | .218846 | .218814 | .231611 | .212012 | .215493 |

**Retire Middle, Direct and Right for broad transfer.** Middle occurred
207 times on S782M and 44 on S03. On S02 → S03 its gain against the
template was −.020800 (−.048407 to +.007547), still negative after
omitting any one date. Direct and Right lost to the template in both
Mediterranean tests. They occurred 336 and 115 times there, 91 and
47 times on S03.

**Single remains open on the original question.** Both standardized
slopes were positive (+.233965 and +.231233). All four transfers
gained at least 1% over every control, with positive omissions. The
95% gain interval against stronger history on S02 → S03 includes zero,
missing the requirement that every lower bound be positive. On S03
line 497, 22 March 2023, several permutations tied. Adding minimum
spacing raised the predicted chance of uniqueness from .792157 to 1.

Gain below is stronger history loss minus augmented loss. Resample
fixed test dates 9,999 times with replacement, seed 43948. Omit each
date in turn. The script prints every control's intervals and misses.
The transfers share cases and there is no multiplicity adjustment.

| Train → test | Dates won | Gain | Central 95% | Omitting one date |
| --- | ---: | ---: | ---: | ---: |
| S01 → S782M | 33/40 | +.046842 | +.020918 to +.072075 | +.042201 to +.052945 |
| S01 → S03 | 13/18 | +.052896 | +.009207 to +.100400 | +.040903 to +.065354 |
| S02 → S782M | 32/40 | +.020300 | +.009384 to +.030970 | +.018267 to +.022601 |
| S02 → S03 | 12/18 | +.018123 | −.009575 to +.047516 | +.007986 to +.025276 |

## Why the order drops out

Rotating the actual y left one place changed Middle, Direct and Right
on 248, 392 and 306 of the 464 Mediterranean calls and 67, 110 and
86 of the 132 Galápagos calls. It changed Single on **zero** calls in
all five catalogues. Permuting either triple merely relabels the six
assignments. This outcome check uses the hidden triple only in scoring.

In fact sort x and y separately. A unique minimum requires positive
overlap between their first-to-second intervals **and** between their
second-to-third intervals. The condition also suffices.

To see this, sweep a threshold across the values. A pair contributes
its distance by crossing the threshold for exactly that length.
Pairing the sorted lists attains the least possible number of crossings
at every threshold, the absolute difference in counts below it. For a
cut after rank k with positive overlap, both sides have exactly k
entries below every threshold inside the overlap. An assignment that
mixes the two groups incurs at least two extra crossings there.
Every nonidentity permutation of sorted indices mixes at least one
of the two cuts. Conversely, swapping the adjacent entries at a cut
adds twice the overlap length. Zero overlap, including a tie, thus
gives a second minimum.

## A further test on Caribbean dates

After the four tests above, freeze a fifth control for Single. Pair
each S28V opening with **every** training ending, keeping ties. Use
the overlap condition to count unique matches. Average rates equally
over training dates. No opening needs its own ending for this forecast.
Late is the overlapping 2019–20 subset, 664 unique matches among
1,096 calls on 38 dates.

| Train → test | Stronger | + cue | Prevalence | Shift | Template | All endings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 → S28V | .238962 | .217090 | .247210 | .257617 | .222597 | .209369 |
| S01 → late | .244596 | .230489 | .245522 | .255177 | .227087 | .216329 |
| S02 → S28V | .235461 | .218960 | .246098 | .252149 | .205855 | .212774 |
| S02 → late | .235410 | .227195 | .237624 | .246207 | .213344 | .223264 |

Gain here is all-endings loss minus augmented loss.

| Train → test | Dates won | Gain | Central 95% | Omitting one date |
| --- | ---: | ---: | ---: | ---: |
| S01 → S28V | 20/56 | −.007721 | −.022677 to +.007934 | −.011035 to −.004958 |
| S01 → late | 12/38 | −.014160 | −.030934 to +.002613 | −.019098 to −.010227 |
| S02 → S28V | 32/56 | −.006186 | −.024472 to +.010948 | −.009600 to −.002415 |
| S02 → late | 24/38 | −.003931 | −.024650 to +.014120 | −.006993 to +.001736 |

**Retire the extension.** Both fitted models lose to this control on
the full set and the subset. Full-set losses survive removing any one
date although both bootstrap intervals cross zero. S28V line 1528
on 10 May 1993 had a tied best match. The S01 model predicted
uniqueness with probability 1 against .403781 using all endings.
The simpler control can explain part of the apparent predictability.
Its advantage is uncertain. On new Galápagos dates, compare against
all endings before interpreting an improvement over history.

Separate positional readers, integer shared-mass comparisons and
raw-unit QR verified 34,552 original case comparisons across 24
transfers and 5,412 additional comparisons across four transfers.
An independent check calculated six costs after replacing normalized
values with joint ranks, preserving strict overlap. The 20,148,876
pairs include repeated cases. Maximum discrepancy across predictions
was below 4 × 10⁻¹². This checks computation on reused observations.
