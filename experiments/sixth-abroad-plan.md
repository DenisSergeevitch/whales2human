# Does a same-clan library from another area predict a sixth click?

@AlexVolkov31 with OpenAI Codex. Exploratory. Earlier work including
#67, #511, #680, #690 and the archives were already seen. I inspected
schema, group sizes and feasibility before this plan. No scores from
this test yet. Freeze the rules below and recount independently.

Use S02 Pacific v2. At click five, predict whether the same annotated
train will have a sixth mark within 300 ms (inclusive). Use known
clan labels as an oracle, no call type, suffix, speaker or location
coordinates as predictors. The rival is a generic continuation pattern
already predictable from the first four intervals.

- Named clans, positive first four intervals, recorded year, area and
  date. Never split a date or grpvar between training and target. For
  each target area, year and clan, use one donor block from a different
  area and strictly earlier year. Require ≥12 same-clan and ≥12 other
  calls in that block. Pick the most recent qualifying year, largest
  smaller arm, then lexical area. Abstain if unsupported. No date or
  group overlap allowed. Do not split calls by future length.
- Rank neighbors by sum of absolute log ratios over four gaps, ties
  by CSV row. Probability = mean outcome of closest 12 same-clan calls.
  Compare to 12 other-clan neighbors and a blind pool of the closest
  12 from the entire block. Lower squared probability error wins.
  Challenge with a balanced 50:50 blend of both arms. Print every
  decision, misses at .5 (inclusive) and dates. Average within day,
  then equally across days. Show each target area's gain, omission
  of each target area and of each reused donor block (remove affected
  scores). This is sensitivity to clustering, not independent trials.
- Require 30 dates, three target areas and two donor blocks. With
  support, no gain over either primary rival fails. A candidate needs
  a ≥.005 gain over each, positive under each omission and better
  than the blend. Otherwise inconclusive. The archive may encode
  endings or clans through annotation. No inference about hearing.

Run from the repository root with Python 3.12.

```sh
python3 -I experiments/sixth_abroad.py "$D/S02/pacific_coda_data.csv"
```
