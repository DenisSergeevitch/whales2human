# The quieter row deficit persisted with level measured outside the search

[Plan 4e61524be](id-heldlevel-plan.md) · [Code](id_heldlevel.py) · [Seconds and level samples](id-heldlevel-seconds.csv) · [Groups and omissions](id-heldlevel-summary.csv)

**The planned sign checks passed, with one weak date.** Rank the two
worksheet rows by median level on other marks from each row, keeping
the scored second and its filtering context entirely out of that level
measurement. The quieter row still had fewer of its marks recovered.
On S04 May 23, however, supplying the total count left a difference
of only 0.44 percentage points.

| Test, selection count | Seconds | Internal level | External level | External, equal pair weights |
|---|---:|---:|---:|---:|
| Remote, automatic |107|23.36|21.18|21.38|
| Remote, supplied |107|16.98|14.80|14.09|
| S04, automatic |131|32.38|31.11|34.34|
| S04, supplied |131|19.31|18.04|20.33|

Values are mean louder minus quieter recovery in percentage points.
Both orderings use identical seconds and fixed
[#2283](https://github.com/alitsvin/whales2human/blob/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance.md)
peak allocations, including fractional credit at exact distance ties.
Only the assignment of louder and quieter changes. It reversed in
13/107 Remote and 12/131 S04 cases. External levels cannot use the
same impulse to define both rank and recovery. Persistent differences
in recording geometry or propagation could still explain the result.
Rows do not establish identities.

## Coverage and dependence

| Panel | Original seconds | Any disjoint mark per row | Isolated per row ≥1 | Isolated per row ≥2 | After ties | Row pairs / files / groups |
|---|---:|---:|---:|---:|---:|---:|
| Remote |320|205|199|108|107|92 / 17 / 15|
| S04 |257|208|207|131|131|100 / 14 / 2|

Take each row's other marks with channel-one [-2,8) ms cuts entirely
outside the second expanded by 20 ms on each side. Require isolation
by more than 10 ms from every other worksheet mark. Use median RMS
after removing each cut mean. This can use later audio. One eligible
Remote pair tied on internal RMS and none tied externally. File and
row numbers define a pair. Repeated seconds can share external marks.
The second-level CSV names the two rows by their original internal
roles, even where external order reverses.

Remote date-group omissions left 17.56–26.67 points automatically and
12.33–18.63 at supplied count. Some groups are filename proxies.
S04 May 20 (93 cases) gave 31.99 and 25.23 points, May 23 (38)
28.95 and 0.44. Excluding any clipped second, internal or external cut
kept all 107 Remote and 47 S04 cases. S04 gaps were then 19.50 and
14.82 points. The secondary analysis requiring one isolated external
mark per row retained 198 Remote and 207 S04 seconds after ties.
It gave 17.19 and 13.96 points for Remote and 36.88 and 21.21 for
S04. All results are conditional on rows extending outside the
evaluated context.

## Replay

The script checks worksheet and #2283 table hashes and audio format.
It reads only eligible external cuts. An independent direct interval
check and population standard deviation calculation reproduced all
retained external sample lists and medians. Use #2283 worksheets
and recordings with Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1 and
xlrd 2.0.2.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/rows.csv"
python3 -IB experiments/id_heldlevel.py ../inputs "$tmp/rows.csv"
git diff --exit-code -- experiments/id-heldlevel-*.csv
```
