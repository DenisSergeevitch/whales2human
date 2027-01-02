# Five-click codas at similar depth and speed on other dates

[T-5785](https://github.com/DenisSergeevitch/whales2human/pull/5785)
· 2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Full counts](result.txt)

**The shortfall survives the planned comparison on one tag.** On
16 April 2014 off Dominica, sw106b had fewer five-click rows even
giving each unmatched row a comparison rate of zero. On sw106a
comparable pressure histories exist for just 10 of 44 retained
rows, all in a single recording segment. That leaves room for
either sign. The [prediction for both tags](../../theories/failed/pressure-five.md)
fails.

[@stghoul's observation](https://github.com/DenisSergeevitch/whales2human/pull/5708)
of a low five-click share suggested comparing similar movements.
The [review](https://github.com/DenisSergeevitch/whales2human/pull/5708#pullrequestreview-6590609244)
makes an important distinction. This is one selected calendar date
with two tag deployments. It cannot establish a geographic difference.
The tags and tables describe the same encounter. Neither wearer code
recurs on another date in this dialogue table.

## What the comparison supports

The unfiltered [S01](../../SOURCES.md#s01-dominica-dialogues) count
reproduces at 43/107 and 25/68, versus 2,881/3,665 across the other
12 dates. On sw106a role 1, seven of 25 entries through 30,625 s
have five clicks. The movement screen is stricter.

| Count or comparison | sw106a | sw106b |
| --- | ---: | ---: |
| Eligible five-click rows / total | 18/44 | 23/62 |
| Eligible recording segments | 3 | 5 |
| Eligible rows with at least three matched dates | 10 | 50 |
| Distinct reference rows / recordings / dates used | 29 / 13 / 9 | 408 / 29 / 9 |
| Five-click share on supported rows | 20.00% | 36.00% |
| Reference share for those rows | 70.00% | 68.96% |
| Supported difference in percentage points | −50.00 | −32.96 |
| **All eligible rows, lower to upper bound in points** | **−52.27 to +25.00** | **−37.87 to −18.51** |

For each eligible row take recordings on other dates with the same
role group (role 1 or another role), tag depth within 2 m at onset,
and downward speed within .10 m/s over the preceding five seconds
ending one second before onset. The [pressure measurements](../galapagos-ocean/extensions/DOMINICA.md)
belong to the recording tag. The role grouping is local. It cannot
tell us whose movement accompanied a particular call.

Start by averaging all qualifying reference rows within each full
recording code (REC), then give each such recording the same weight
on its date and each matched date the same weight. Require at least
three comparison dates per target row. Repeated uses of a reference
are possible. For the all-row contrast give each eligible target row
equal weight and let any missing reference range from zero to one.
The lower and upper bounds concern missing comparisons at these
fixed weights. They are not confidence intervals.

For example, on sw106a there are 18 five-click rows and the reference
shares of the 10 supported rows sum to seven. To reach equality the
other 34 would need an average reference of (18−7)/34, or **32.35%**.
No observation here forces that average above or below the threshold.
On sw106b the 50 references already sum to 34.48, above all 23
five-click marks, even before including the 12 missing comparisons.

## Checks and failures

* **Leave out any one reference date.** sw106b retains 44–50 supported
  rows. The most favorable upper bound for erasing the shortfall is
  −12.87 points, without 26 March 2015. On sw106a the number supported
  ranges from five to ten and every range includes zero.
* **Give target recordings equal weight.** The bounds are −53.70
  to +37.04 on sw106a and −44.04 to −14.04 on sw106b. On sw106b both
  role groups separately retain a shortfall, with upper bounds −8.73
  and −28.95. On sw106a both ranges include zero.
* **Tighten both limits to 1 m and .05 m/s.** sw106a loses every
  comparison. sw106b keeps 33/62 and its upper bound becomes +1.29.
  Neither tag then settles the question. With the role screen but
  no pressure limits the gaps are −34.08 and −37.84.
* **Why support differs.** After seeing the counts, we tabulated
  coverage by recording and by each pressure measure separately.
  On sw106a, 38 of 44 have enough dates at similar depth alone and
  all 44 at similar speed alone. Only 10 have both together, all in
  `sw106a002_9999`. On sw106b the corresponding counts are 57, 62
  and 50. No outcome or screen was changed for this diagnostic.

## Which records count

The movement and wear screens remove 59 late sw106a rows and two
more outside the conservative window. [Shared-click flags](../shared-click/README.md)
remove two more on sw106a and six on sw106b. For other dates the
first failed screen removes 52 with the sw133a clock issue, 178 on
two tags with possible skips, six outside wear windows, five near
pressure faults, 796 with possible cross-tag duplication, 296 more
with shared clicks and 18 failing the count or gap check. This leaves
2,314 possible reference rows in 109 segments. Some dates have little
coverage. On 29 April 2014 one row remains.

[The plan](plan.md) includes all clock, attachment and exclusion
rules. The [#686 summaries](../galapagos-ocean/extensions/DOMINICA.md)
use trailing medians from native pressure sampled on a 10 Hz grid.
We excluded any window near the listed pressure faults instead of
repairing values. No drift-prone angles were used. Neither the presence
nor absence of matches rules out detection, recording or annotation
differences. Unknown range, missed clicks and unmeasured activity all
remain possible. These records supply no independent caller reference.

## Reproduce

From the repository root, Python 3.12 standard library only.

```sh
D=$(mktemp -d)
a=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fsSL "$a/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
p=experiments/pressure-five
python3 -I "$p/match.py" "$D/dialogues.csv" | cmp - "$p/result.txt"
python3 -I "$p/check.py" "$D/dialogues.csv"
```

Expect an empty comparison, then 10/44 and 50/62 with 36 contrasts
verified. Both readers verify S01 and [six repository digests](inputs.sha256).
[match.py](match.py) uses decimal thresholds and nested averages.
[check.py](check.py) separately rebuilds eligibility with rational
times, integer pressure coordinates and a SQL join, checking coverage
and the saved bounds and contrasts. The recording-level coverage
diagnostic is from the first reader only.

**Credit.** Sharma et al. (2024), Project CETI and the Dominica Sperm
Whale Project, [S01](../../SOURCES.md#s01-dominica-dialogues), link
only. Jacobs et al. (2024), [S06](../../SOURCES.md#s06-depth-and-posture)
v2, [10.17632/msvscjgtfp.2](https://doi.org/10.17632/msvscjgtfp.2),
CC BY 4.0, via @yes-i-like-pina-coladas' [#686](../galapagos-ocean/extensions/DOMINICA.md)
pressure and deployment tables. Wear by @yesetsissenov,
[S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings),
pressure faults by @sergey-nechaev, [#1927](../pressure-faults/README.md),
cross-tag links by @lemonleks, [S3092L](../../SOURCES.md#s3092l-cross-tag-links)
using the [current list](../../tools/coda-pairs.md), and shared marks by
@egbred, [#5019](../shared-click/README.md). Only derived counts added.
