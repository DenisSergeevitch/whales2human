# How many whole turns do local changes already force?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory constraint audit

On the same Gulf and Pacific Islands recordings as @Tenischev's
[#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808),
a large unavoidable minimum of “quickens, then slows” rows when every
local pair of directions is kept would limit how much of the full shape
can distinguish long-range ordering from local persistence. The earlier
mixed-gap figures (+22.0 and +14.2 points), mirror comparison and
length summaries have been seen. Mixing gaps breaks local directions.
This is a different question from [T-1762](../../theories/current/rhythm-universals.md)
or forecasting a missing gap in [T-4101](../../theories/current/coda-interiors.md).
No S02, reserved material, train or test split, new observations, caller
identity, recipient, real-time forecast or translation claim.

## Rows and sign rule

Use [T-5722](../../discoveries/coda-catalogue.md) at
`4bde9582d304ed41fab9e1171fd87b1887cb230a`. Read
`experiments/coda-catalogue/codas-{gulf,pacific}.csv` for grade
`clear` and `left-out-{gulf,pacific}.csv` for `piece of a row`
as a separate ordinary-row comparison. Check file hashes. Take each
selected row once. Use 6, 7 or 8 clicks with all n−1 printed gaps
ICI1 onward positive. Copy the shape in
[#5808's code](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/turn.py)
using exact printed decimals. A turn strictly decreases in gap length
then strictly increases, with at least one step each way. The longest
gap is at least 1.25 times the shortest. Also run the mirror (first
increasing then decreasing). No amplitude pass or an adjacent tie
makes the row a fixed non-hit, still in the denominator. Specify the
tie count among amplitude passes. Do not mix lengths, seas or grades.

## What can move

For each passing, tie-free row write D for a decreasing gap and U for
an increasing gap. Keep counts of DD, DU, UD, UU at **each position**
across the rows. This also keeps the first and last direction counts.
Find the least and most D+U+ paths possible over all integer sign
tables with these margins. The magnitudes, durations and distribution
of individual paths may change. This asks what the signs force. It
does not synthesize waveforms or represent the call detector.

Start with all D starts as valid D prefixes and zero valid U prefixes.
If d and u valid prefixes currently end D and U, respectively, then
x valid D prefixes continue to D, where
max(0,d−DU) ≤ x ≤ min(d,DD). Similarly y valid U prefixes continue
to U, where max(0,u−UD) ≤ y ≤ min(u,UU). Every integer choice is
possible by assigning the other edges to invalid prefixes. The next
state is (x,d−x+y). A U→D step spoils a valid prefix. At the last
step only valid U counts. For fixed d retaining just the smallest
and largest possible u suffices because both updates are monotone
in u. For the mirror exchange the letters. As a reference also
calculate the expected number when the outgoing edges at each
position are randomly dealt without replacement among same-letter
prefixes. This uses expected x = d × DD/(DD+DU) and expected
y = u × UU/(UU+UD), with zero on empty denominators.

Pool within sea and length first, so small date cells cannot force
the primary result. Sum minima, maxima, expected and observed counts
over lengths. Also preserve each recorder-day within each length,
using UTC date or the first eight recording digits if missing per
[#5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/tables.py).
For deletion sensitivity combine recorder-days sharing a date or a
recorder and recording, transitively, including the recording's start
date. Treat all missing UTC rows on a recorder as one linked group.
Use the union of selected grades per sea to build groups. Recompute
pooled bounds omitting each group, noting the largest clear group
(ties by earliest date). Do not assume independent calls or dates.

**Decision.** A majority of observed clear turns is forced if the pooled
minimum exceeds half the observed count in *both* seas and after every
single-group omission. Report failure where the full minimum is at
most half, or sensitivity if only an omission breaks it. With fewer
than two contributing groups or zero turns report insufficient support.
Give ordinary pieces and mirror results descriptively. No significance
test. Include a case where the count can move, one where it cannot,
and verify extrema independently with an integer flow or enumeration.
Run `python3 -I experiments/turn-constraints/analysis.py` from the root.

Sources are the public derived T-5722 tables. Credit BOEM, Cornell,
WHOI ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings))
and NOAA PIFSC ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality))
via NOAA NCEI. No recordings are redistributed or newly heard.
