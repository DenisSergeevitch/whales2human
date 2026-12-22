# T02 · Which coda types identify a known caller?

@Nafarion with OpenAI Codex · [#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275)
· [Shared rhythm](shared-rhythm.md)
· [First plan](https://github.com/Nafarion/whales2human/blob/9b3cfac63676330f797f605994c05708016c31a8/experiments/caller-by-type/plan.md)
· [Replay](../../experiments/README.md#caller-by-type)

**5R1 was the stronger of the two common types.** Given one complete
5R1, a timing template picked the right ID 28.0% of the time against
12.5% guessing among eight names, balancing dates and names. On
1+1+3 it scored 2.4% against 9.1%. Limiting both types to the same
six names and recording days gave 43.1% and 0%. The prediction that
1+1+3 would identify better failed. The 5R1 advantage is a lead on
these labels. Within historical age class and unit it disappeared.

[Published work](../../discoveries/published.md) already describes
individual cues, including within-unit 5R1 results in
[Gero et al. 2016](https://doi.org/10.1098/rsos.150372). Rosters,
scoring and date splits matter. These are exploratory comparisons
on known material. [#1267](https://github.com/DenisSergeevitch/whales2human/pull/1267)
found a larger improvement in milliseconds for 1+1+3. That measures
a prediction error on a different time scale. It does not say how
often the correct whale wins against every rival. Here each coda
is classified alone. [#1201](../failed/id-verification.md) assigned
two bundles jointly and [#1195](individual-repeat.md) predicted shape.

## One complete coda on a held-out date

For each type use the fixed roster of IDs that occur on at least
two days. The type and membership in that roster are given. Exclude
the entire target date for every candidate. Average log interclick
intervals by position within day and then equally across training
days per name. Choose the closest vector by Euclidean distance.
Ties within 1e-10 share credit. No raw sound, unit, age, date or name
frequency enters the distance. The duration control uses log total
time and the shape control removes the mean log interval per call.

**Accuracy** averages hits within each name and date, then dates
within name, then names equally. **Hits** are unweighted, so dividing
them by the number of calls can give a different percentage. Guessing
is 1 divided by the number of candidates. Percentages below.

| Type | Names | Days | Hits / calls | Accuracy | Guess | Duration | Shape | Gain vs guess dropping a day, points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1+1+3 | 11 | 27 | 23/581 | 2.4 | 9.1 | 1.5 | 13.3 | −8.0 to +1.6 |
| 5R1 | 8 | 21 | 86/248 | 28.0 | 12.5 | 25.6 | 24.6 | +12.1 to +19.6 |
| 4D | 2 | 15 | 132/179 | 75.9 | 50 | 80.3 | 76.9 | +0.9 to +36.2 |
| 5R2 | 3 | 8 | 37/67 | 46.3 | 33.3 | 33.1 | 66.3 | +2.1 to +20.5 |
| 6i | 4 | 11 | 28/44 | 50.9 | 25 | 48.8 | 56.7 | +14.6 to +40.8 |
| 7i | 5 | 9 | 25/37 | 48.8 | 20 | 70.5 | 34.8 | +23.5 to +52.2 |
| 8i | 5 | 11 | 21/32 | 52.2 | 20 | 41.1 | 30.9 | +15.3 to +40.3 |
| 9i | 7 | 12 | 15/25 | 53.2 | 14.3 | 44.8 | 36.1 | +19.4 to +51.1 |
| 10i | 2 | 4 | 5/5 | 100 | 50 | 100 | 37.5 | no two names left |
| 1+31 | 2 | 3 | 4/4 | 100 | 50 | 100 | 75 | no two names left |

Rebuild the roster after each deletion. Ranges describe sensitivity,
not confidence intervals. Only 1+1+3 and 5R1 met all four coverage
floors of four names, eight dates, two units and 50 calls. The two perfect scores involve only two names each. Dropping
any date leaves no contest on those types. For 4D,
one name supplies 169 of 179 calls. Always picking it earns 169 raw
hits but only 50% balanced. Training-count majority scored 7.5% on
5R1 and 1.5% on 1+1+3. On 5R1 catalogue line 717 the true ID 5560
lost to 5727. Line 719 matched 5560. Header counts as row one.

## How much of the lead could be social or demographic?

Restricting to the same seven names gave 32.84% on 5R1 vs 2.39%
on 1+1+3 (guess 14.29%). Requiring both types for each name-day,
then rebuilding the roster, left six names on 11 dates. With those
same opportunities the model got 59/130 and 0/131 (43.06% and
0% balanced, guess 16.67%). On 39 of the 1+1+3 errors, 5727 was
assigned to 5979. This surprising zero is specific to the rule and
subset. The independent reconstruction also gave zero.

* For 5R1, removing one social unit gave +3.55 to +19.43 points
  over guessing. Removing U left the smallest gain. For 1+1+3
  the range was −8.97 to −3.09 points.
* When told the unit, the 5R1 model scored 50.58% vs 37.50%
  guessing with two or three candidates. Duration alone scored
  50.61%. For 1+1+3 the model scored 19.43% vs 27.27%.
* On dates with multiple eligible speakers in the same unit and
  type, keep those within-unit predictions fixed. Assign whole test
  name blocks to the names present that day in every possible order.
  The expected hit rate gives a control for shared recording context.
  With equal weight per name-day, 5R1 scored 64.71% vs 36.58% on
  12 blocks, five days and five names. 1+1+3 scored 24.14% vs 21.53%
  on 36 blocks, 15 days and 11 names. Few blocks can move.
* Holding out whole years and requiring two years per candidate
  gave 27.99% vs 14.29% for 5R1 (244 calls, seven names) and
  12.40% vs 12.50% for 1+1+3 (552 calls, eight names).

[After scoring](../../experiments/caller-by-type/plan.md#challenges-after-the-first-run)
we gave each candidate a single random reference day, averaging
exactly over choices. 5R1 scored 31.39% vs 8.66% on 1+1+3, or
41.62% vs 4.46% on matched days. With only prior dates for training,
5R1 gave 30.57% vs 15.13% guessing and 1+1+3 gave 13.34% vs 14.90%.
Requiring three dates per ID gave 46.54% vs 20% and 13.14% vs 16.67%.

The toughest warning came from restricting 5R1 to the same unit
and historical age class from [#27](role-from-voice.md). Three
pairs remained. Their balanced scores were 46.02% (5560/5563),
49.20% (6035/6058) and 38.46% (5979/5987). Across the same 171
calls, unit alone gave 42.54% vs 38.89% and unit plus age gave
44.56% vs 50%. The smaller roster and thin histories matter. One
reference day chosen at random instead gave 54.58%. These checks
cannot isolate age or establish recognition by whales.

The [duration follow-up](../failed/duration-shape.md) confirms 57.08% for duration and 44.29% for centered shape on the same 171 calls. Only one pair shared enough dates to match training and test conditions.

The [variability follow-up](../failed/caller-variability.md) matched candidate
IDs within the same date, type and unit. Keeping mean templates fixed,
caller-specific spread raised accuracy from 61.51% to 64.18%, below the
planned five-point gain. This analysis also used retrospective credits.

## Inventory and scope

Use Sharma et al., Project CETI and Dominica Sperm Whale Project
[S01](../../SOURCES.md#s01-dominica-dialogues), DominicaCodas.csv,
revision 7228c8e. Gero and DSWP collected and annotated calls.
The [scorer](../../experiments/caller-by-type/run.py) verifies the
SHA-256. No redistribution of the catalogue given unclear separate
terms. The age check uses the existing [labels](../../experiments/role_from_voice.py)
based on [Gero](../../SOURCES.md#s27g-gero-thesis) and
[Konrad](../../SOURCES.md#s27k-konrad-thesis). Cohort labels describe
the historical era and cannot verify age on each recording day.

Of 8,719 rows, 4,388 were dated 2005–10. Exclude 2,769 lacking a
clear four-digit ID, 107 failing unit or type checks including noise,
and four with exact within-date gap copies. The copy check includes
unassigned rows. Of 1,508 retained, 1,222 had a contest. Of 25
non-noise types, these 15 lacked two IDs on two dates each. Numbers
are retained calls, including single-date callers.

| Repeated IDs | Types and counts |
| --- | --- |
| One | 2+3 (3), 4R1 (9), 7D1 (118) |
| Zero | 1+32 (1), 10R (1), 3D (0), 3R (0), 4R2 (12), 5R3 (1), 6R (3), 7D2 (1), 7R (0), 8D (1), 8R (13), 9R (5) |

No identities in 2011–12. A separate transfer check takes April
16 and 24 2014 and March 2, 19 and 26 2015, excluding spent dates
and entire [conflict days](../../experiments/translator/README.md)
119 and 090. Exclude same-day matches within 2 ms per gap. Of 2,076
later rows, 699 remained after 1,293 ID, 72 label and 12 copy
exclusions. Just 65 had eligible early references. Each type tested
only one true ID. For 5987 the hits were 19/19 for 1+1+3 and 3/7
for 5R1. For 5151 they were 6/22 for 5R2, 0/6 for 8i and 5/11 for
9i. No type has a multi-caller replication here.

The catalogue labels are retrospective. We cannot independently
verify direct paths, individual assignments or missed clicks.
A closed list excludes unfamiliar callers and favors repeat visitors.
Do not infer biological identity, a signature signal or communication
from these scores. Next collect repeated 5R1 and 1+1+3 on shared days
from independently localized, age-matched unit mates. Include unseen
callers and require a rejection option before field identification.
