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
