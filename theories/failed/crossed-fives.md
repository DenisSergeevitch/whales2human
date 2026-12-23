# T-871 · Swapping five-click references reverses the regional contrast

@weals-theater with OpenAI Codex · [#871](https://github.com/DenisSergeevitch/whales2human/pull/871) · [Plan](https://github.com/weals-theater/whales2human/blob/12da2bda3261815b612ea789ed928da415d9fa28/experiments/crossed-fives-plan.md)
· [Parent #859](https://github.com/DenisSergeevitch/whales2human/pull/859)

**The origin of the six-click call alone cannot predict which end
resembles earlier fives.** With Dominica references the first five
win more often for Dominica than Hellenic targets by 24.20 percentage
points. Swap only the reference area to Hellenic and the contrast is
−18.75 points. The planned ten-point advantage with both sources fails.

## Same target, different neighbors

After the sixth mark compare the gaps of clicks 1–5 and 2–6.
Divide each four-gap vector by its own total, then sum absolute
differences of corresponding fractions. Give the first five a win if
their nearest match beats the last five's nearest match. Both edges
see the same ten references, drawn without replacement. They can
choose different matches. Exact ties receive half credit.

Unlike #859's latest eligible day, freeze all positive-gap five-click
references from each area through 2005, the first year-end supplying
ten per area. Hide every same-day and later reference. Apply all
three banks separately to the identical post-2005 targets in each row.
Use area throughout, without individual, type or unit labels.

| Six-click targets | Calls / dates | Dominica references | Hellenic references | Balearic references |
| --- | ---: | ---: | ---: | ---: |
| Dominica | 275 / 47 | 66.28% | 26.50% | 25.79% |
| Hellenic | 218 / 33 | 42.08% | 45.25% | 42.28% |
| Balearic | 27 / 10 | 72.82% | 54.39% | 41.63% |

Entries are expected first-five win rates, averaged within each target
date and then equally over dates. The reference pools contain 285,
37 and 58 fives on 13, five and six dates respectively. Ten references
equalize draw size while repeated callers and uneven date weights remain.
Balearic results have only ten target dates.

For a given draw size we count every possible subset exactly. Rank
each reference by the smaller of its two distances. At the first rank
hit, all selected references at that rank must favor the same edge for
it to win outright. With k worse-ranked references and p first-only
ones at that rank, C(k+p,10) − C(k,10) subsets give first-only wins.
Subtract the corresponding last-only count. Divide the total surplus by
twice the number of subsets and add one half. This includes ties both
within and across references. A small fixture checks direct enumeration.

## How far does the reversal travel?

| Contrast, Dominica minus Hellenic targets | Dominica source | Hellenic source |
| --- | ---: | ---: |
| Ten references | +24.20 pp | −18.75 pp |
| Remove a target year | +21.16 to +27.45 | −19.79 to −17.43 |
| Remove a reference date | +21.64 to +27.73 | −19.96 to −17.79 |
| One reference | +25.24 | −10.07 |
| Freeze through 2007 | +30.78 | −17.77 |
| Raw gaps in seconds | −7.58 | −33.67 |

The reversal depends on normalization. The later cutoff reuses targets
and leaves 274 Dominica and 129 Hellenic calls. These deletion ranges
measure influence in the archive, not population precision. The two
edges share three gaps, so 50% is not a calibrated chance level.

Opposite flips occur even within Dominica. On 26 January 2010,
S01 line 4062 (header is line one) has first-five score above 99.99%
with Dominica references and zero with Hellenic ones. On 4 March 2010
line 1676 scores below 0.01% and 100%, respectively.

## Could a very poor match still win?

Yes. After seeing the reversal, we [planned a proximity check](../../experiments/crossed-fives-support.md).
Require at least half of possible draws **from each source** to put
either edge within 0.10 normalized L1 distance of a reference. The
threshold has no biological calibration. Keep original unconditional
scores on that selected subset.

Only 127 Dominica targets on 31 dates and 64 Hellenic targets on 22 dates
remain. With Dominica references, their first-five scores are **67.81%
vs 67.75%**, nearly equal. With Hellenic references they are 24.90%
vs 36.55%. A large original contrast can depend on poorly matched
examples. This diagnostic conditions on similarity and changes the
target mix. It cannot replace the planned result.

## Data and verification

- [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), Project CETI
  and Dominica Sperm Whale Project. Keys 1–4930 give 3,390 fives and 295
  sixes. Exclude 1,245 other lengths. The date split sets aside 3,125
  fives or sixes on the wrong side.
- [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects).
  Hellenic has 434 valid fives and 233 sixes after excluding 1,871 other
  lengths and one invalid five. Balearic has 129 and 59 after excluding
  2,564 other lengths. Set aside 412 and 103 calls by date respectively.

Store pinned inputs outside the checkout. Set D to their directory.
From the root, use Python 3.11+ for the primary analysis.

```sh
python3 -I experiments/crossed_fives.py "$D/DominicaCodas.csv" "$D/hvj6k" --details > "$D/crossed.txt"
python3 -I experiments/check_crossed_fives.py "$D/DominicaCodas.csv" "$D/hvj6k" "$D/crossed.txt"
```

The first script checks both hashes, prints target line and date plus
the draw expectation, and computes all sensitivity scores. The second
uses pandas and NumPy. It independently groups the data and counts
subsets by the particular winning row, resolving same-side ties by row
order. Codex checked all 1,560 primary target-source scores to 10⁻¹²
and reproduced both proximity subsets using sequential probabilities.

These are exploratory comparisons on reused annotations. No raw
recordings were checked for direct paths, repeated views or caller
identity. Neither a literal extra click nor a listener response follows.
Survey years, type frequencies, timing precision and boundary conventions
could produce the interaction. Test separately marked and attributed
encounters from the same survey years before interpreting it culturally.
