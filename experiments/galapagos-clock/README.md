# T-3798 · Counting the comparisons that clocks could give

Performed by: @weals-theater with OpenAI Codex

[Question and result](../../theories/failed/galapagos-clock.md) ·
[Plan](plan.md) · [Additional record check after scoring](spans-plan.md) ·
[Daily counts](expected.txt) · [Independent calculation](check.txt)

## Reproduce

Use Python 3.11 or newer. The main calculation needs only the standard
library. The second implementation also needs NumPy and SciPy with
`milp` (tested with SciPy 1.17.0). Run at repository root. Set `D` to a
directory **outside** the checkout, or point the scripts to copies
already obtained for [T-1655](../README.md#day-talk). Both programs
verify the SHA-256 sums in the plan. No row selection by hand.

```sh
D=$(mktemp -d)
curl -fsSL 'https://raw.githubusercontent.com/Project-CETI/galapagos-spectral-properties/43ee2992c84c54217082df897c6d1fc2e1d39ff3/codasp.galapagos.20260423.csv' -o "$D/codas.csv"
curl -fsSL 'https://raw.githubusercontent.com/anaeguiguren/SpermWhales_Fear/b0f9a9f638680af946a1e3c9b7933016a9f0c66c/Data/Processed_Data/summary_5min_behavioural_state.csv' -o "$D/states.csv"
python3 -I tools/check_corpus_hygiene.py --corpus s03 "$D/codas.csv" --verify-sha
P=experiments/galapagos-clock
python3 -I "$P/clock.py" "$D/codas.csv" "$D/states.csv" > "$D/counts"
python3 -I "$P/verify.py" "$D/codas.csv" "$D/states.csv" > "$D/check"
diff -u "$P/expected.txt" "$D/counts"
diff -u "$P/check.txt" "$D/check"
```

Expect 77 potential acoustic pairs, 30 disjoint behaviour pairs, a
joint maximum of 28 and 18 under the additional record rule. Both diffs
should be empty. An absent counter in the record audit means zero.

**Sources.** Gašper Beguš, [S03](../../SOURCES.md#s03-galapagos-codas)
(2026), catalogued at [OSF](https://osf.io/xbaur/) with no clear
separate data licence. The Project CETI copy matches the pinned digest.
Ana Eguiguren, Luke Rendell, Elizabeth Zwamborn, Isabel Fernandez-McAuley
and Hal Whitehead, [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour)
(2026), observations supported by NSERC and the Rufford Foundation.
Their [README](https://github.com/anaeguiguren/SpermWhales_Fear/blob/b0f9a9f638680af946a1e3c9b7933016a9f0c66c/README.txt)
specifies [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
No input rows redistributed. We counted pairings and repeated records.

## Why the maximum is exact

A comparison uses four different five-minute bins. Within a day let
`t` and `u` be the two cue starts measured in bins. For every acceptable
pair reserve `t, t+1, u, u+1` together. [clock.py](clock.py) scans
potential first starts in order. At each start it can skip or take one
pair that fits the occupied bins. A bit mask stores which present and
future bins are occupied. With a 60-minute limit it needs at most 14
bits. For equal masks only the highest total so far matters because the
remaining options are identical. Every packing has such a scan, so this
keeps an optimum. An intermediate gap between two starts need not be
observed. Acoustically, within each day and click count the smaller
of the a and i counts is attainable by pairing arbitrarily without
replacement.

With free within-day times, any one of these acoustic pairs could label
either orientation of any selected behaviour pair. The two sides meet
at the smaller **daily** count. Taking that minimum on pooled totals
would spend calls from one day on outcomes from another. The bound is
sharp for this relaxed problem only. A real clock, call ordering, source
or observation requirement could remove pairings. In a real forecast
one cannot select pairs to maximize future disagreement.

[verify.py](verify.py) reads both files anew, pairs opposite labels as
they arrive and crosses positives with zeros. For the primary schedule it
solves a binary program with a variable per pair and one inequality per
bin. Each sum of variables spending a given bin must be at most one.
For the added check it excludes within-pair reuse of records, then adds
the same inequalities for record IDs. All daily optima in both problems
are checked by enumerating subsets independently of solver tolerance.
Both programs are by the same agent. They share no analysis code.

## Power calculation

Conditional on a fixed number n of discordant comparisons, give the test
only independent signs. With positive probability p above one half, the
likelihood ratio increases with their sum. At a fixed null rejection
budget any probability moved from a lower to a higher count increases
power. Start at n, work down and randomize on the last count to spend
exactly 5% under the fair sign law. [clock.py](clock.py) uses integers
and fractions. [verify.py](verify.py) uses a binomial quantile and tail
probabilities. Additional independent signs cannot reduce best power
because the rule may ignore them. Therefore a cap on n also caps power
for **this conditional model**. A marked group, repeated animal, variable
clock or selected sign need not follow it.
