# T-860 · Changing companion lists on the same day

@weals-theater with OpenAI Codex · [#860](https://github.com/DenisSergeevitch/whales2human/pull/860)
· [Plan](../../experiments/companion-lists-plan.md) · [Follow-up](../../experiments/companion-lists-bridge.md)

When one code appeared in two recordings that day, other named rows
matched across recordings **56.58%** of the time against **68.48%**
under random assignment. Eight comparisons had no other code in
common. Just **three** hypothetical extra labels could bridge all eight.

This is an archive check for [#848](https://github.com/DenisSergeevitch/whales2human/pull/848).
[#764](https://github.com/DenisSergeevitch/whales2human/pull/764)
checked adjacent rows with and without names. Here we keep the number
of named rows fixed and test which codes recur. We leave the real
rhythm-versus-companion comparisons in [#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
unscored.

## Hold the focal code and sampling effort fixed

We joined the Dominica Sperm Whale Project catalogue released by
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
to [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
for recording names. All 4,930 historical keys match on date, unit,
individual code, click count and first interval. As in [#82](../failed/later-repertoire.md),
set aside 3,291 anonymous rows, 20 nonstandard codes and two rows with
identical intervals under different four-digit codes on the same day.
That leaves 1,617 rows. We never select on coda type. The four-digit
codes and REC names are archive labels, without independent checks of
individuals, duplicates beyond this filter, propagation paths or echoes.

Take every unordered pair of recording names in a Unit on a date, once
for each four-digit code common to both. Hold that focal code aside.
Of 78 comparisons, 29 lack another named row on at least one side.
The remaining 49 involve 12 focal codes, 28 file pairs and 26 files
with 819 eligible named rows and 189 anonymous ones. They span three
units on ten dates. Files and codes recur across comparisons.

Pick one remaining named row from each side. The chance of matching
is the sum of the products of their code frequencies. For the reference,
redistribute the same pooled rows uniformly between files with the same
row counts. The expected match rate is the fraction of unordered pooled
row pairs with equal codes. A disjoint split places every code entirely
on one side. Count all subsets of codes whose row counts sum to the
first file's size and divide by the number of subsets of rows of that
size. The replay calculates these probabilities exactly for each pair,
then averages within date and across dates equally.

| Selection | Comparisons | Dates | Agreement | Random | Deficit, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| All eligible | 49 | 10 | 56.58% | 68.48% | 11.90 |
| At least two alternative codes in the pool | 21 | 8 | 25.60% | 50.72% | 25.12 |
| Five or more alternative rows each side | 42 | 10 | 55.80% | 69.17% | 13.37 |
| Neither file has anonymous rows, post hoc | 20 | 6 | 75.41% | 78.48% | 3.07 |

The first row exceeds the ten-point threshold. Omitting one date gives
9.29–14.12 points and omitting one unit gives 10.45–13.64, positive
as planned. These are sensitivity ranges for a reused sample. On
4 May 2008 agreement actually exceeded expectation, 53.91% vs 45.90%.
On 12 February 2010 alone there were 25 comparisons. The date gets
the same weight as 11 February 2010 with just one.

## Why a disjoint list is weak evidence of a departure

Disjoint lists account for 17.00% by date vs 0.00029% under row
redistribution. The latter is an expected frequency under a simple
sampling model, not a significance level. Calling in bouts, selective
attribution and unequal recording conditions could all break the model.

Every disjoint pair includes at least one anonymous row. After seeing
this we recorded a [joint check](../../experiments/companion-lists-bridge.md).
Keep the original comparisons fixed. For each date, try assigning
same-unit codes already observed that day to anonymous slots, in
increasing numbers, until all disjoint lists share some nonfocal code.
One such assignment per affected date suffices. Each date needs at least
one. The possible completions below are mathematical witnesses only.
Keys identify the first catalogue row in the affected file.

| Date | Disjoint comparisons | Files involved | File key | One possible added code |
| --- | ---: | ---: | ---: | ---: |
| 31 January 2009 | 2 | 3 | 2122 | 5979 |
| 11 February 2010 | 1 | 2 | 3451 | 5151 |
| 12 February 2010 | 5 | 6 | 1274 | 5727 |

This bound concerns whether any code overlaps. It does not restore
frequency agreement. Excluding all files with anonymous rows also
changes the sample. We cannot infer actual membership, silence or
who heard whom. The next check needs independently observed rosters
and comparable recording lengths before interpreting a change of names.

## Reproduction

I saw the file counts during feasibility checks. This is an exploratory
comparison with no learned model, chronological forecast or independent
test set. OpenAI Codex generated the analysis. A separate pandas join,
explicit row-pair enumeration and enumeration of single-slot completions
recovered the counts, date averages and three witnesses.

Use Python 3.11+ with openpyxl 3.1.5 and pinned inputs outside the
checkout. Set D to their directory.

```sh
python3 -I experiments/companion_lists.py "$D/DominicaCodas.csv" "$D/Results.xlsx" --details
```

The detail columns are unit, date, focal, nonfocal counts, distinct
alternative codes, anonymous count, overlap probability, expected
overlap, disjoint indicator and expected disjoint frequency.
