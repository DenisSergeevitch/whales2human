# The same two wrong names survive the gate on both 6i dates

[Plan 8bd681626](id-calfrepeat-plan.md) · [Groups](id-calfrepeat-daily.csv) · [Date pairs](id-calfrepeat-cross.csv) · [Coverage](id-calfrepeat-coverage.csv) · [Omissions](id-calfrepeat-summary.csv) · [Code](id_calfrepeat.py)

On February 12 and March 4, 2010, each day's two pooled 6i calls
receive one suggestion of 5703 and one of 5727. **Both names pass
[#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
on both dates.** Either possible source label, 6070 or 6068, makes
all four suggestions wrong. Neither possible name was enrolled.
There are two matching pairs out of four cross-date combinations.
Uniform independent choices expect two and prior-count weighting
expects 2.64.

Thus two type/name combinations could pass a two-date check even
after gating. This is an upper bound on possible false confirmations
for those calls. The catalogue supplies no link showing that calls
with matching offers came from the same individual. Each suggestion
uses strictly earlier dates, including intervening named observations.
No within-day order is assumed.

## Does the name repeat unusually often within one day?

Equal weight per date/type/click count and truth group with at least
two errors. A pooled truth group combines both possible IDs. Null
choices condition on the number of errors and exclude a known true
name from candidate draws. Frequency draw weights names by earlier
coda counts. Mode always chooses the most frequent name unless tied.

| Panel and rule | Wrong / queries | Groups | Same name | Frequency draw | Uniform |
|---|---:|---:|---:|---:|---:|
| Pooled shape |82/160|11|39.1%|50.6%|30.3%|
| Pooled gated |5/160|2|0%|73.0%|50.0%|
| Pooled mode |82/160|11|100%|50.6%|30.3%|
| Named shape |74/113|9|66.2%|62.3%|45.2%|
| Named gated |9/113|2|66.7%|69.2%|50.0%|
| Named mode |34/113|7|100%|65.9%|52.9%|

**No robust excess.** Shape falls below frequency weighting and
above uniform. Excluding 1+1+3 gives 35.7%, equal to uniform.
Excluding February 12 raises observed agreement to 47.7% against
43.8% by frequency. Counting every pair instead gives 233/1,087
versus 318.94 and 186.58 expected matches. Many pairs share calls.
The draws ignore template geometry and common recording conditions.
They describe roster composition alone.

## How much cross-date evidence exists?

Before gating, just three pooled types have offers on multiple dates.
Shape repeats seven distinct type/name combinations across eight
type/date pairs. Four names recur for 1+1+3, including 5130 on
four dates. One recurs for 5R1 and two for 6i. There are 185 matches
among 774 cross-date combinations versus 218.56 expected by earlier
counts and 134.67 uniformly. Mode repeats four type/name combinations
and yields 186 matching pairs. The gate leaves only 6i with two dates.

Among named controls, **only 5727 on 6i** has offers across dates.
Shape and gated shape correctly suggest 5727 on both dates, with one
date also producing an error. Mode wrongly suggests 5703 on both.
The same two roster names appear in the disputed group. This single
control cannot estimate reliability. A decisive check needs several
independently identified returning and unseen callers of the same
types on multiple dates, with links established outside the calls.

## Replay

Use the Dominica Sperm Whale Project [S01](../SOURCES.md#s01-dominica-dialogues)
and Gero, Whitehead & Rendell S24G workbook as in
[#1950](caller-truth-screen.md). The same recordings underlie both.
The script checks hashes, unique joins and pair totals by direct
enumeration. The coverage table gives dates per repeated name.
The cross table includes only date pairs with errors on both days.
In the daily table predictions lists only incorrect names.

```sh
python3 -IB experiments/id_calfrepeat.py ../inputs
git diff --exit-code -- 'experiments/id-calfrepeat-*.csv'
```
