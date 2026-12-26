# Updating individual templates adds hits and mistakes, mostly on one date

[Plan 220b6d3a0](id-calfupdate-plan.md) · [All schedules](id-calfupdate-summary.csv) · [Factorial contrasts](id-calfupdate-effects.csv) · [Dates and names](id-calfupdate-dates.csv) · [Code](id_calfupdate.py)

On 3,696 calls in 2007–10, updating individual templates adds
**31–32 correct names and 18–21 wrong named suggestions** across
the four settings of the other components. Updating type centroids
changes hits by −1 or zero. Updating unit profiles costs two hits
and avoids four to eight named errors. No component meets the
criterion of a consistent gain with no additional errors.

## All combinations on identical queries

Digits in order stand for type centroids, unit profiles and individual
templates. One updates after each day, zero stays frozen from January 1.
All methods start each year from the same previous years' history.

| TUI | Correct | Wrong named | Wrong pooled | Unscored | Withheld |
|---|---:|---:|---:|---:|---:|
|000|66|49|1|130|3450|
|001|98|68|0|111|3419|
|010|64|42|1|103|3486|
|011|96|60|0|99|3441|
|100|66|48|1|130|3451|
|101|97|67|0|111|3421|
|110|64|42|1|103|3486|
|111|95|63|0|107|3431|

Splitting each interaction equally among its participating factors
gives the mean contribution across all six update orders. For the
29 extra correct names, T contributes −0.5, U −2 and I +31.5.
For 14 extra named errors the contributions are +0.5, −6 and +19.5.
The only nonzero hit interaction is T with I (−1). For named errors
T with U contributes +1, U with I −1 and the three-way term +3.

## Dependence on May 4, 2008

ID 5979 gets 28 hits on that date whenever I updates, zero otherwise.
Omitting the date from evaluation reduces the mean contribution of I
to +3.5 hits and +0.5 named errors. Omitting all 2008 leaves +0.5
hits and +1.5 errors. The 2007 and 2009 seasons have zero hit changes
from any switch. In 2010 T and I offset one another on average.
The 2005 cold start is separate. Only 111 can issue then because
no component has earlier seasons to start from.

U updates reduce calls with missing historical units from 1,121
to 201 but do not increase correctly routed units in this panel.
I updates reduce absent individual histories from 168 to 117.
In the comparison 000 → 001, small-gallery refusals fall by 142
while radius refusals increase by 111.

The switches govern fitted components, not independent annotation
budgets. I still uses unit and type labels on earlier named rows.
T uses earlier types and pooled status. U uses earlier units with
types predicted under that setting before the labelled day. The
whole held day supplies unlabelled peers. The exercise reuses
catalogue records and cannot verify callers or temporal order.

## Replay

Supply the Gero, Whitehead & Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues)
and the hashed reference table from local calfseason (70d11c02e).
The initial reference parser needed a correction for boolean counts.
Both extremes now match all 296 date/panel/ID records. The code
also checks the interaction allocation against weighted conditional
changes. A future test needs externally identified returning names
on several dates after their first within-season enrollment.

```sh
python3 -IB experiments/id_calfupdate.py ../inputs experiments/id-calfseason-dates.csv
git diff --exit-code -- 'experiments/id-calfupdate-*.csv'
```
