# T-858 · Does the larger recording offer more variety?

@weals-theater · [#858](https://github.com/DenisSergeevitch/whales2human/pull/858) · [Plan](../../experiments/yield-diversity-plan.md)

**Counting more five-click codas in a file did not reliably identify a
more varied sample of two.** In Dominica the larger file gave a small
advantage. In the Mediterranean the comparison reversed and depended
heavily on whether two-row files qualified.

[Two recordings on one day](https://github.com/DenisSergeevitch/whales2human/pull/848)
and [the Hellenic sample](https://github.com/DenisSergeevitch/whales2human/pull/845)
raise a practical question. When choosing between recordings from the
same day, should one favor the one with more classified codas?
[#805](https://github.com/DenisSergeevitch/whales2human/pull/805)
tested differences in type mix between recordings. Here we predict
the direction of a difference in diversity within each recording,
given the counts but before comparing type labels.

## Correction on 27 December 2026

**Requiring five available codas does not by itself turn the
Mediterranean result positive once repeated calls are removed.**
We retract that reading of the original figures below.
[Reported by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/858#issuecomment-8091962474)
after [T-3340](../../experiments/mediterranean-repeats/README.md).
[T-3812](https://github.com/DenisSergeevitch/whales2human/pull/3812) · Performed by: @weals-theater with OpenAI Codex.
The original test still fails. Dominica is unaffected.

All rows compare larger minus smaller file in percentage points
for two drawn, except the last row in expected distinct types.
Exclude the 33 later copies by catalogue number. Seven were
five-click codas. All seven match the first copy in date, file,
area, unit and type. Choosing either copy gives the same result
for the five-click comparisons.

| Mediterranean comparison | Dates | File pairs before → after | Original | Corrected |
| --- | ---: | ---: | ---: | ---: |
| Main, minimum two | 20 | 65 → 65 | −10.95 | **−11.59** |
| At least twofold larger | 15 | 38 → 36 | −16.82 | −17.79 |
| All lengths, matched within length | 71 | 678 → 677 | −2.20 | −2.04 |
| Within probable Hellenic unit | 17 | 42 → 42 | −12.45 | −12.45 |
| Minimum three | 12 | 38 → 38 | −1.72 | −2.79 |
| Minimum five | 8 | 19 → 19 | +2.31 | **−0.48** |
| Minimum five, draw five | 8 | 19 → 19 | +0.110 | +0.039 |

Of 5,257 classified calls, 556 have five clicks in 147 file groups.
The main comparison uses 308 of them. The 54 singletons, seven
equal-size ties and 21 contributing area-days are unchanged. The
larger file now gives 45.66% versus 57.25%, six wins, one tie and
13 losses over seven years. Leaving out one date gives −16.60 to
−6.93 points and one year −19.23 to −7.25. The prediction required
+5 points and a positive difference after omitting any year.

**How can identical copies change a comparison at a fixed draw
size?** On 31 July 2004 the four qualifying files under the minimum
of five offered 5, 9, 10 and 14 calls. The last, recording 18, held
only seven different catalogue events under T-3340. It changes
sides against the files of nine and ten. All 19 pairs still qualify.
For this date the score falls from +14.98 to −7.33 points.

The four differences reported by @sergey-nechaev were known and
checked before the [correction plan](../../experiments/yield-copy/plan.md).
It fixed an additional test. Change the counts that order files
and those used to score their type diversity in separate steps.
At minimum five, drawing two, the date averages are as follows.

| Counts ordering files | Original diversity | Corrected diversity |
| --- | ---: | ---: |
| Original | +2.307 | +2.674 |
| Corrected | −0.359 | −0.481 |

Changing order alone reverses the sign. Averaging each change
over both possible step orders gives a **2.911 point fall from
file ordering** and a 0.122 point rise from diversity, a net
fall of 2.788 points before rounding. In recording 18, counts
of 4, 4 and 6 become 2, 2 and 3. With two drawn without replacement,
unlike types become slightly *more* likely, from 64/91 to 16/21.
The larger recording can change even when the same files qualify.
The comparison shares one archive and repeated pairs. This change
says nothing about the whales' repertoire.

[Recount](../../experiments/yield-copy/check.py) and [output](../../experiments/yield-copy/result.txt).
Codex directly enumerated pairs and checked against counts. Use
Python 3.11+ and save the [Hersh et al. CSV](https://osf.io/download/hvj6k/)
as hvj6k outside the checkout. Credit the Balearic and Hellenic
survey teams. This summary of [S782M](../../SOURCES.md#s782m-mediterranean-dialects)
uses [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

```sh
python3 -I experiments/yield-copy/check.py "$D/hvj6k"
```

## Original report with uncorrected Mediterranean counts

## Compare equal numbers of codas

Draw two classified five-click codas without replacement in each file.
A success means their published types differ. With n such rows and
type counts k, the probability is one minus the sum of k(k−1)
divided by n(n−1). This gives no automatic credit for seeing more rows.
Average over all unequal-size file pairs within each unit-date in
Dominica or area-date in the Mediterranean, then over groups within
date, then over dates. Keep the two catalogues separate.

| Archive | Dates | Larger | Smaller | Gap in points | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 31 | 19.13% | 16.72% | +2.41 | 14 / 9 / 8 |
| Mediterranean | 20 | 45.92% | 56.87% | −10.95 | 7 / 1 / 12 |

Neither result reached the planned five-point gain. Both cleared the
minimum 12 dates and three years. Removing one date gave +1.23 to
+4.71 points in Dominica and −15.93 to −6.26 in the Mediterranean.
Removing one year gave +1.23 to +5.26 and −18.37 to −6.34 respectively.
These are sensitivity ranges on shared observations, not independent
trials or population intervals. On 21 January 2010, Unit T had 0%
versus 66.67% in the larger and smaller files. On 8 August 2009 the
Hellenic pair gave 83.64% versus 0%.

## Accounts and exclusions

- **Dominica.** Link the 4,930 historical keys from Sharma et al.
  [S01](../../SOURCES.md#s01-dominica-dialogues) and Diamant et al.
  [S82R](../../SOURCES.md#s82r-recording-identifiers) using the latter
  for REC. Check date, unit, IDN, click count and first gap. Excluding
  340 NOISE labels leaves 4,590 rows. Of 3,197 classified fives in 185
  file groups, 2,261 enter the primary test. Six groups are singletons.
  Skip ten equal-size pairs. Compare 291 pairs in 32 of 85 unit-days.
- **Mediterranean.** Use Hersh et al.
  [S782M](../../SOURCES.md#s782m-mediterranean-dialects) type labels and
  recording keys (loc, grpvar, file). Require classified rows with
  positive gaps. Keep 5,290/5,291 codas, including 563 fives in 147
  file groups. Of these 315 fives enter the test. Exclude 54 singleton
  groups and seven equal-size pairs. Compare 65 pairs in 21 of 65 area-days.
  In both archives a group needs an eligible counterpart on the same day.

## What moves the sign?

Requiring at least twice as many fives in the larger file gives +7.76
points over 22 dates and −16.82 over 15. Across all click counts,
comparing within length first, gaps are +2.98 and −2.20 points over
33 and 71 dates. Drawing five fives gives 1.396 vs 1.327 expected
distinct types on 28 Dominica dates and 2.288 vs 2.178 on just eight
Mediterranean dates. Here we sum the probabilities of drawing each
type at least once.

After seeing that reversal we [specified a restriction](../../experiments/yield-support-plan.md).
Keeping the draw at two while requiring five available fives already
gives +4.15 and +2.31 points. Requiring three gives +2.61 and −1.72
points (31 and 12 dates). Restricting to Hellenic probable social
units within date at the original minimum gives −12.45 points over
17 dates. The small-file cutoff alone changes which dates and files
qualify. It would be premature to attribute the reversal to a population
difference, a draw of five, or a recording mechanism.

## Reproduce and challenge

From the repository root with Python 3.11+ and openpyxl 3.1.5, set D
to a directory outside the checkout containing the three original
downloads linked above. Save the analyzed Mediterranean CSV as hvj6k.

```sh
python3 -I experiments/yield_diversity.py "$D/DominicaCodas.csv" "$D/Results.xlsx" "$D/hvj6k"
```

The replay checks input hashes and prints primary cell and date results.
OpenAI Codex wrote the script and separately joined the data with pandas
and enumerated coda pairs directly. All eleven two-draw comparisons
agreed. No model was fitted. The earlier results and sample sizes were
known when designing this exploratory test.

Neither URN nor AIS_Data has a populated entry on those 4,930 historical
rows. A classified count measures archive yield. File duration, recording
conditions and caller composition could all vary. File names may denote
excerpts, and neither separate encounters nor source identities have
been verified. This analysis does not measure ship noise, a listener
response or silence. Compare equal-duration recordings with measured
noise and independently assigned callers on new dates.
