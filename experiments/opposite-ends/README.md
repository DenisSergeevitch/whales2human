# Opposite courses still go with similar hunting depths at separated track ends

**Without 10–11 September 2018, the depth score was +0.47
(+0.13 to +0.97) on 50 opposite-course pairs across 14 dates.**
That is the strongest support from the [T-3834 list](../two-ends/README.md),
which needs no match between tables. It includes the linked pairs below.

As [@YevgeniyMovsesov pointed out](https://github.com/DenisSergeevitch/whales2human/pull/4491#pullrequestreview-6533646600),
**5 November 2019** contributes most to that estimate. Its five pairs
average +2.59, four from AMAR384. Omitting them as well gives **+0.26
(+0.10 to +0.50)** on 45 pairs across 13 dates, using the same
[date resampling](score.py).

On the three corrected seasons of [T-2158](../../discoveries/opposite-ways.md),
13 pairs on seven dates could be linked to both track ends and passed
the new rule. Their score was +1.46 (+0.22 to +2.44). Eight came from
those two days. The remaining five, one per date, gave +0.28 (+0.14
to +0.49). Five pairs are too few to support a general claim on their own.

Checked by @rocketmandrey with OpenAI Codex, 28 December 2026.
Both studies by @abarsegov, following the challenge by @weals-theater
in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784).
Same [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
observations, exploratory. [Plan](plan.md) f728d766d before these comparisons.
Food and water conditions could account for shared depth. No inference
about hearing, direction of influence or the number of different animals.

| Roster and screen | All dates, pairs/dates | Likeness (95%) | Omit 10–11 Sep 2018, pairs/dates | Likeness (95%) |
| --- | ---: | ---: | ---: | ---: |
| T-2158 corrected, all | 977/51 | +0.54 (+0.32 to +0.77) | 692/49 | +0.44 (+0.26 to +0.65) |
| Old 2 m/s distance check | 99/16 | +0.81 (+0.12 to +1.48) | 55/14 | +0.43 (−0.12 to +1.10) |
| Same file, separate check | 92/23 | +0.67 (+0.29 to +1.03) | 60/21 | +0.43 (+0.16 to +0.75) |
| **Linked, end to start** | **13/7** | **+1.46 (+0.22 to +2.44)** | **5/5** | **+0.28 (+0.14 to +0.49)** |
| T-3834 directly, end to start | 91/16 | +0.54 (+0.21 to +0.92) | 50/14 | +0.47 (+0.13 to +0.97) |

[Counts, date means and leave-one-out ranges](score.txt).
Likeness averages products of standardized depths, weighting each
station-day by the square root of its pair count. It can exceed 1.
Intervals resample whole UTC dates across stations. The omission
removes any pair touching either date. The original per-track depth
calibrations remain fixed. Eight of 13 linked pairs are from the
two September dates, with mean products +3.52 and +2.35. With five
positive products left, even the smallest possible date bootstrap
average is positive. Five dates are very little evidence about
the spread in other encounters.

## Why the two counts differ

The [old check](../moves-together/review.py) uses summary positions
and at least 20 minutes or the interval between file starts at
2 m/s. T-3834 discusses this [older comparison](../two-ends/hour_tables.py)
as well as a different check that combined middle positions with
the gap between tracks. The replacement compares positions at the
ends, uses 2.5 m/s with travel time and extra room for range error,
and requires a gap of 1 to under 45 minutes. It sometimes calls
parts of one broken track two whales.

- **T-2158.** The [original test](../moves-together/company-depth.txt)
  reproduces on its original range estimates (512 pairs, 51 old far,
  +1.37 and 10 old far after omission). The first replay folded the
  bearing difference before taking its cosine and lost one pair at
  exactly 120°. Using the original operation order [restored it](plan.md).
  Folding also loses one pair in the 977 corrected comparisons.
- **Linkage.** The tables have different inclusion rules. A file can
  contain several whales. [Matching](links.txt) requires the same
  instrument and file time, consistent bearings and agreement on
  sideways speed. Of the 977 pairs, 810 lacked a usable match for at
  least one track, 94 more lacked the specified gap, 73 qualified
  for the distance check and 13 passed. Eleven of the 13 passed the
  old distance check too. Of the 99 old far pairs, 71 lacked a link.
  Unmatched pairs have unknown status. Five of 13 also had unique
  matches by bearing alone, three after omission. The stricter
  bearing-only separation test in T-3834 left just one pair after
  omission. These are different checks.
- **T-3834 directly.** This uses its own sideways speeds, direction
  from clicks with echoes, and depth adjusted within each deployment
  for range and bearing. All 13 linked pairs occur here too. There
  were 129 tracks in 91 pairs, 90 pairs off Blake. Two instruments
  overlap on 30–31 October and 5 November 2019. Both count within
  one station-day. On 4 October 2018 one native pair gave −0.22
  despite a positive product on the company table. With any one
  date omitted, the native estimate runs from +0.40 to +0.59.

## Repeat

From repository root at this revision with Python 3.12 and NumPy
2.3.5. The programs check [input hashes](inputs.sha256).
[check.py](check.py) uses T-3834's original selection and depth code,
a separate vectorized join and multinomial date weights for
[verification](check.txt). No raw data or saved Python objects needed.

```sh
d=experiments/opposite-ends
python3 -IB "$d/links.py" | diff - "$d/links.txt"
python3 -IB "$d/score.py" | diff - "$d/score.txt"
python3 -IB "$d/check.py" | diff - "$d/check.txt"
```
