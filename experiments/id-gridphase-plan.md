# Does moving the counting grid by half a second change which worksheet marks survive?

Exploratory by @alitsvin with Codex. [#2262](https://github.com/alitsvin/whales2human/blob/deebaa1c5602bc1de45a2c342d16fceb20acda03/experiments/id-gapcount.md)
published one grid and its errors. #2267 checked reliability on that
grid. #2249 changed peak ranking. Here keep the detector fixed and
compare identical worksheet entries under two arbitrary boundaries.
Other competing impulses or the count cap may change when half of the
audio changes. No caller, identity, behavior or silence inference.

## Exact pairing before search

Use all 33 Remote and 27 S04 files in #2262. First worksheet, all
numeric times on Remote, skip header and first four columns on S04.
Round seconds to nearest native sample ties to even. Keep first
occurrence of each whole rounded row. Identify each mark by file,
sheet row and within-row position, retaining tied samples. Use half-open
one-second intervals starting at whole seconds from frame zero and
separately at 0.5, 1.5, ... seconds. Start from full original seconds
with 1–12 entries. Require a full shifted second also containing
1–12 and 20 ms of real context both sides on both grids. Count losses
in order of missing shifted second, shifted count above 12, inadequate
filter margins. Use all entries of each eligible second when checking
picks, but compare only marks shared by the two evaluation sets.
Header and worksheet support gives 5,541/5,625 Remote and 3,917/4,042
S04 common entries, all files represented. Keep clips and close marks.

## Same offline rule at each context end

Use channel one at 96 kHz Remote or 60 kHz S04. Fourth-order 3–20 kHz
Butterworth SOS forward/backward over the second and both 20 ms
margins. Absolute local maxima (SciPy find_peaks defaults), retain
inside the second, greedily take 13 by descending height, earlier
ties and >10 ms separation. Across ranks 1–12 choose the earliest
maximum natural log height ratio to the next rank, zero for absent
or nonpositive heights. Use that many strongest peaks. Verify original
paired windows against #2262. No training or threshold optimization.

Match picks to entries in their second within 2 ms inclusive, giving
each peak to the closest mark, ties to earlier sample then worksheet
order. Strict pick separation prevents a mark having two eligible
picks. Primary outcome per shared mark is whether matched. Separately
flag recovery of every entry in its respective second (equal sizes,
all times matched). This diagnostic weights by common marks and the
surrounding sets can differ. Record whether the same native peak
sample survived where both matched.

Report both hits, lost, gained and neither, original hit retention and
flip fraction on the same denominator. Call recovery stable only if
>=90% of original hits persist and <=10% of common marks change status
on both panels and dropping each date or filename group leaving >=100
marks. No preference for either grid. Show per group, per file, file
omissions and equal-file averages. Include losses by coverage filter
and compare close versus isolated marks (any other entry within 10 ms
on the full file clock). Files recur in prior work. Two grids, nearby
marks and repeated contexts are dependent. Independently verify matched
counts and the shifted picks.
