# Changing type partitions removes seven suggestions through lost competition

[Plan e09788b14](id-calftransfer-plan.md) · [Cells](id-calftransfer-cells.csv) · [Paired transitions and omissions](id-calftransfer-summary.csv) · [Code](id_calftransfer.py)

**On 1,538 jointly typed queries with exactly the same historical
records**, replacing S01 types with S24G types changes seven decisions.
Three correct and four wrong suggestions become abstentions. All
seven lose the required second candidate. On the 939 named and 78
pooled queries with at least two candidates under both partitions,
every decision is identical. No change redirects one name to another.

The seven changes involve S01 6i in F. February 12, 2010 accounts
for three lost hits and two lost pooled errors. March 4 contributes
one lost named error and one lost pooled error. Omitting either date
leaves two or five changes. Two disputed queries keep the same 6i
code but lose historical competitors. The 224 jointly typed named
first-day calls retain seven errors. Both views withhold on all eight
jointly typed pooled first-day calls.

## Separating partitioning from noise decisions

Entries give correct / wrong / withheld. All pooled names are wrong
under either possible ID. The identical 1,533 named and 160 pooled
records feed the last two comparisons.

| Eligible records | S01 named | S24G named | S01 pooled | S24G pooled |
|---|---|---|---|---|
| Jointly typed queries and history |136 / 75 / 1195|133 / 74 / 1199|0 / 4 / 128|0 / 1 / 131|
| All queries, jointly typed history |141 / 77 / 1315|134 / 75 / 1324|0 / 5 / 155|0 / 1 / 159|
| All queries, each view's noise screen |141 / 89 / 1303|143 / 85 / 1305|0 / 5 / 155|0 / 4 / 156|

Allowing each view to include its extra historical rows adds 12
wrong named offers in S01. S24G adds nine correct and ten wrong
named offers plus three pooled errors. Each view retains all its
previous offers. The two final views differ on **44 named decisions**
(eight hits and 15 errors lost, ten hits and 11 errors added) and
**seven pooled decisions** (four errors lost, three added).
The four 6i errors disappear while 1+1+3 errors increase from one
to four. No net change alone captures those different mistakes.

All four additional first-day errors in S24G occur among the same
13 F 1+1+3 queries on February 1, 2005, with unchanged candidate
names. Their history changes. Among all 242 named first-day calls
errors rise from seven to eleven. Excluding that day removes the
difference. The nine pooled first-day calls have no offers.

## Audit and replay

Of 4,116 workbook records, four lacked unique correspondence and
2,419 lacked qualifying shared labels. All remaining rows passed
unit, timing and duplicate checks. No named ID had an earlier S01
first date. Among jointly typed rows 43 have different displayed
codes, including 13 8R/8D and four 9R/9D. A consistent rename alone
cannot change the partition. No S01-only date, label or time rounding
difference enters the comparison.

These are reused Dominica Sperm Whale Project recordings from
[S01](../SOURCES.md#s01-dominica-dialogues) and Gero, Whitehead &
Rendell [S24G](../SOURCES.md#s24g-identity-cues), joined per
[#1950](caller-truth-screen.md). The [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
shape rule takes manual type as given. The next test should hide the
query type before scoring. The paired table's both and same panels
require competing names on both sides, with identical rosters for
same. The add panels compare common to expanded history within one
view. A separate whole-day replay checks every joint decision by
direct squared-distance membership.

```sh
python3 -IB experiments/id_calftransfer.py ../inputs
git diff --exit-code -- 'experiments/id-calftransfer-*.csv'
```
