# Two March errors survive every single reference-day omission

[Plan 4f75bf6af](id-calfgeometry-plan.md) · [Query geometry](id-calfgeometry-details.csv) · [All types](id-calfgeometry-summary.csv) · [Code](id_calfgeometry.py)

All four disputed 6i queries have **two candidates, just one rival
per name**. Both possible true labels (6070 and 6068) are missing.
The [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
rule accepts a normalized gap vector within half the distance from
a template to its nearest rival. That radius measures separation
from the other enrolled name. It has no information about how close
an unseen caller can be.

| Query date | Name issued | Earlier days / calls | Distance | Radius | Ratio |
|---|---|---:|---:|---:|---:|
|2010-02-12|5703|3 / 17|.05660|.12732|.445|
|2010-02-12|5727|1 / 1|.09242|.12732|.726|
|2010-03-04|5703|3 / 17|.08377|.11065|.757|
|2010-03-04|5727|2 / 8|.07271|.11065|.657|

The February decisions depend on a single 5727 coda from February 23,
2008. Removing that day leaves only 5703 and forces abstention on
both disputed queries **and all seven correct named controls**.
Dropping any of the three 5703 days leaves both disputed names
unchanged. The pooled 5727 ratio of .726 lies within the .464–.731
range of the seven controls labelled 5727.

By March, February 12 contributes seven more named 5727 calls.
The two disputed suggestions survive every individual removal of
the five reference dates. The largest resulting ratios are .886
and .817. Of two named controls, one correct 5727 suggestion also
survives all removals. The other control is wrongly assigned 5703
and sometimes withheld. Requiring two earlier dates per candidate
removes both February errors but keeps both March errors. Under this
stricter rule, dropping either 5727 date then leaves too few candidates.
The planned stability criterion for all four calls fails.

## Across types, removing a candidate can admit a new error

| Panel | One day, correct / wrong | Same name after every omission | Two days, correct / wrong | Two days and stable |
|---|---:|---:|---:|---:|
| Pooled 6i, 4 |0 / 4|0 / 2|0 / 2|0 / 0|
| Named matched 6i, 9 |8 / 1|1 / 0|1 / 1|0 / 0|
| All pooled, 160 |0 / 5|0 / 2|0 / 6|0 / 2|
| Named matched, 113 |12 / 9|3 / 2|8 / 8|6 / 3|
| All named 2007–10, 1,194 |115 / 79|46 / 11|50 / 43|34 / 12|

The rows overlap. The two-day rule retains three of five original
pooled errors, removes two and **adds three** on March 4. On 7i
the nearest 5703 distance stays .04141 but the radius grows from
.02793 to .05129. On 8i the nearest 5560 distance stays .04577
while the radius grows from .01644 to .06224. On 1+1+3 the nearest
name changes from 5722 to 5727. The distance increases slightly
but the radius more than triples. Filtering the gallery can thus
weaken the distance check.

On all named calls, 65 of 194 original suggestions stay identical
under the two-day rule. Another 74 lose competition, 52 fail the
distance check and three switch names. There are also 25 new offers.
The higher support requirement alone cannot certify reliable names.

## Scope and replay

These are reused catalogue records from
the Dominica Sperm Whale Project [S01](../SOURCES.md#s01-dominica-dialogues)
and Gero, Whitehead & Rendell S24G as linked in
[#1950](caller-truth-screen.md). No individual source is established
by the pooled label. The next decisive check needs several independently
labelled new callers close to well-supported templates on new dates.

The detail table covers matched 6i and matched-cell offers under
either rule, including each contributing date removal. Roster entries
give ID, day count and call count. Blank omission means full history.
Summary omission flags can overlap. Stability requires an unchanged
issued name after every removal. The script rechecks the four
disputed calls using direct squared-distance comparisons against
all templates, and verifies baseline counts against #2333 and the
earlier rejection audit.

```sh
python3 -IB experiments/id_calfgeometry.py ../inputs
git diff --exit-code -- 'experiments/id-calfgeometry-*.csv'
```
