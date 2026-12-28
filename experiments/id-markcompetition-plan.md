# Are extra worksheet marks required for the missing peaks in #2247?

@alitsvin with Codex. Reuse all 391 Remote and 146 S04 windows and the
known decisions of [#2247](https://github.com/alitsvin/whales2human/blob/0f3df3cd18c40266665e4322104cde6ccefe68e1/experiments/id-detecttransfer-plan.md).
All 111 and 36 lost correct proposals had incomplete sets. The local
peakbudget audit tested pool limits on S07. Here trace Remote and S04
losses using the complete annotation sheets, including non-isolated
events. No new classifier or threshold. No source or animal inference.

## Two separate accounting questions

Replay the unchanged first-channel search at native rate. On the file
clock round the first time down and last up to 50 ms grid points,
expand both ends by 25 ms inclusive and filter with 20 ms more context
on either side (SciPy fourth-order Butterworth SOS, 3–20 kHz,
forward and backward). Use absolute local maxima (find_peaks defaults)
by descending value, earlier ties. Greedily admit only peaks more than
10 ms from every earlier admission. Verify the first seven against
#2247, then continue unchanged to exhaustion. Count a target as found
within 2 ms inclusive. The seven targets are isolated by >10 ms.

For each missing target distinguish a later admitted match (rank
beyond seven), no admitted match despite raw candidates (suppression),
or no raw candidate. Verify a prior blocking admission within 10 ms
for each suppressed candidate. Record the first blocker for the
strongest candidate and whether in the initial seven. For incomplete
windows separate rank-only, suppression-only, mixed and any no-peak
case. Repeat for original correct proposals lost and incomplete
issued proposals, allowing these subsets to overlap. The full greedy
pool is a diagnostic upper bound for this ordering.

Separately read all sheet times using #2166 parsing (Remote all rows
and columns, S04 skip header and first four columns, numeric seconds
rounded to samples, collapse identical rows). Retain separate row and
mark indices at coincident times. Remove only the seven targets.
For each unmatched pick count other worksheet entries within ±2 ms,
even outside the search boundary. Classify zero, unique and multiple
links, splitting unique links by whether the row contributed any
target. Never select one of several links. Distinguish incomplete
issues containing any unique link, ambiguous links only and no links.
Absence of a link does not establish noise.

## Stratification and failure

Primary clean stratum has zero extra entries in the inclusive search
bounds expanded by 2 ms to cover matching. Report the exact search
bounds as a secondary definition. Compare incomplete windows and
original exact losses with and without extras, alongside calls, exact
answers and errors. Report per panel, file, original date or proxy
group, and dropping each date group. Count windows once per stratum,
not missed peaks as independent trials. Test whether retention still
falls below the #2247 80% screen without extra marks on each panel
and after every informative group omission. Require at least 20 clean
original exact proposals in at least two groups per panel for a
general statement. Flag sparse strata and undefined denominators.
No causal claim about competition, because incomplete annotation,
recorder and event density may all change together.
