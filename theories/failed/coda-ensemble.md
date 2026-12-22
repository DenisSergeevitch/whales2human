# Matching the order of opening gaps helps in one archive and fails in another

T-985 · [#985](https://github.com/DenisSergeevitch/whales2human/pull/985) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/ab1e802f762d70d786f95e861bb420139b4ef892)
· [Replay](../../experiments/README.md#predictive-distributions-of-three-further-gaps)
· [Independent scoring](../../experiments/coda_ensemble_check.py)

**On the same 40 Mediterranean dates, matching the opening beat
an unconditional duration forecast with Pacific training and lost
with Dominica training.** All 17 broad claims failed somewhere.
This is exploratory work using previously studied recordings.
No identified recipient, listener response or copying is inferred.

## At the fourth click

Given at least seven marked clicks, predict the distribution of
the next three gaps a,b,c in seconds. The primary score concerns
the natural log of their sum. The earlier
[#973](https://github.com/DenisSergeevitch/whales2human/pull/973)
donor test concerned binary timing labels. Here each training
date contributes the next three gaps of the call whose first
three gaps are closest to the test opening in squared Euclidean
distance on log times. Each donor has equal weight. Use first
file order for equal computed distances in double precision.

A similar pace might suffice, and matching any opening could
even hurt if the archives differ. Keep four separate controls.

- **Sorted.** Sort the opening gaps of each call before matching.
  Retain each donor's continuation in the recorded order.
- **Pace.** Use only log total opening duration for matching.
- **All.** Every training ending, with equal weight per date
  and equal weight per call within a date.
- **Copy.** This test opening as a point prediction.

For a scalar target y and forecast distribution F use the continuous
ranked probability score (CRPS). Average absolute error under F
minus half the mean absolute distance of two independent draws
from F. Point forecasts pay absolute error. Smaller is better.
Every test date gets equal weight after averaging its calls.

## Duration scores

D = Dominica, P = Pacific, N = Pacific without any date containing
GAL or a blank location. M = Mediterranean, G = Galápagos, C =
Caribbean. The last column gives the 95% interval for the lowest mean
rival loss minus ordered loss. Positive values favour matching
in order. Each comparison uses a fixed rival.
Intervals resample fixed paired date means 9,999 times, seed 46017.

| Train → test | Ordered | Sorted | Pace | All | Copy | Best rival minus ordered |
|---|---:|---:|---:|---:|---:|---:|
| D → M | 0.644921 | 0.661400 | 0.648641 | 0.580213 | 0.678528 | -0.101304 to -0.023761 |
| D → G | 0.674333 | 0.687835 | 0.668159 | 0.668859 | 0.642234 | -0.151120 to +0.088609 |
| D → C | 0.384031 | 0.383311 | 0.398227 | 0.584937 | 0.204059 | -0.247812 to -0.105305 |
| P → M | 0.195374 | 0.202407 | 0.208693 | 0.222231 | 0.678528 | +0.005167 to +0.008902 |
| P → G | 0.359433 | 0.366690 | 0.364060 | 0.462481 | 0.642234 | -0.005554 to +0.014186 |
| P → C | 0.192308 | 0.203847 | 0.212363 | 0.255518 | 0.204059 | +0.007223 to +0.016490 |
| N → M | 0.198673 | 0.209199 | 0.219978 | 0.222223 | 0.678528 | +0.008209 to +0.012963 |
| N → G | 0.360701 | 0.368902 | 0.366746 | 0.444980 | 0.642234 | -0.006668 to +0.018654 |
| N → C | 0.193982 | 0.206878 | 0.214633 | 0.252416 | 0.204059 | -0.028646 to +0.049795 |

Against sorting, both P and D won on 36 of 40 Mediterranean
dates. Against All, P won on 27 dates and D on just nine. The
advantage over All after omitting any date ranged from +.018458
to +.028946 for P and −.074691 to −.060150 for D. On July 24,
2006 at Mediterranean line 4172 the D forecast scored 1.330384
against .922867 for All. P also has misses. On August 15, 2008
at line 3441 it scored .268874 against .219831 with sorting.
Even without GAL and unknown locations, N beat sorting on 38 dates.

For P to Caribbean, Copy is nearly as good on average and wins
36 of 56 dates. Its loss minus ordered has interval −.025966 to
+.047843. P to Galápagos also remains open individually because
the interval against Pace crosses zero. D loses to at least one
control in every duration transfer. The favorable Mediterranean
result depends on which training archive supplies the endings.

## Where each forecast broke

Use x,y,z for the three shares of total continuation duration.
Duration, individual positions and three order statistics are
logged. Front, centre and rear are x,y,z. Span is the share range,
change is log(c/a), bend is log(b²/(a c)). Roughness is the sum
of absolute adjacent share changes, small-step and large-step
are their minimum and maximum. Entropy uses natural logs on shares.
The same transformations apply to each donor and Copy.

Any point loss or tie to any rival on any supported transfer
fails that target's broad claim. A transfer passes only with a
1% improvement over every rival and positive lower intervals
and gains on every single test date omission. Require at least
30 calls and five varying dates per panel. F means failure,
P means pass, ? means smaller error without all safeguards.

| Target | DM | DG | DC | PM | PG | PC | NM | NG | NC |
|---|---|---|---|---|---|---|---|---|---|
| duration | F | F | F | P | ? | ? | P | ? | ? |
| first | F | F | F | P | ? | P | P | ? | P |
| middle | F | F | F | P | F | ? | P | F | ? |
| last | F | F | F | ? | ? | F | ? | ? | F |
| shortest | F | F | F | P | ? | F | P | ? | F |
| median | F | F | F | P | ? | ? | P | ? | ? |
| longest | F | F | F | ? | ? | P | ? | ? | ? |
| front | F | F | F | ? | ? | ? | P | F | ? |
| centre | F | F | F | ? | F | F | ? | F | F |
| rear | F | F | F | ? | F | ? | P | F | ? |
| span | F | ? | F | ? | F | F | P | F | ? |
| change | F | F | F | F | F | ? | P | F | ? |
| bend | F | F | F | ? | F | F | ? | F | F |
| roughness | F | ? | F | ? | F | ? | P | F | P |
| entropy | F | ? | F | ? | F | F | P | F | F |
| small-step | ? | F | F | F | F | ? | ? | F | P |
| large-step | F | ? | F | ? | F | F | P | F | ? |

The 153 cells contain 81 failures, 50 inconclusive comparisons
and 22 passes. Each row contains a failure. Related targets,
repeated test dates and nested P and N fits make cells dependent.
This screen has no multiplicity correction. The intervals leave
training uncertainty and possible repeated individuals unmodeled.

## What went in

Keep six positive gaps, at least seven marks where counted and
at least two qualifying calls per date. The test panels exclude
every valid calendar date in either training file. For Caribbean
exclude dates from both earlier test files too. Distinct calendar
dates leave possible shared regional or individual effects.
Pacific training includes Galápagos locations, the reason for N.

| Panel | Input | Exclusions | Kept | Dates |
|---|---:|---|---:|---:|
| [D, S01](../../SOURCES.md#s01-dominica-dialogues) | 8719 | 7747 short, 2 invalid gaps, 9 singletons | 961 | 63 |
| [P, S02](../../SOURCES.md#s02-pacific-codas) | 24237 | 36 invalid dates, 17704 short, 12 singletons | 6485 | 206 |
| N | 24237 | 36 invalid dates, 10959 on excluded dates, 11021 short, 7 singletons | 2214 | 93 |
| [M, S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 5291 | 4821 short, 6 singletons | 464 | 40 |
| [G, S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 554 missing or invalid six-gap sequences, 1 singleton | 132 | 18 |
| [C, S28V](../../SOURCES.md#s28v-caribbean-repertoires) | 18063 | 8596 on shared dates, 7849 short, 1 invalid, 7 singletons | 1610 | 56 |

Codex reused the #973 checksummed readers and independently
recalculated every donor index and all 562,530 per-call scores
on the same rows. The second implementation integrates squared
distribution function error directly. Absolute differences were
below 1e−12. A useful next test would freeze the Pacific fit
and test duration on genuinely new dates with the same controls.
Nothing here estimates the chance of reaching seven clicks.
