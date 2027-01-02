# Does mixing fast with slow calls explain the steadier last gap?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory reanalysis

[@lebedevilya’s #4043](../../theories/current/one-whale-gaps.md) asked for
a fast/slow split of the Dominica 1+1+3 codas. On those same 38 dated
whale groups, a large reduction of the opening–closing variance difference
when pace is held closer would separate pace mixing from a difference that
persists at similar pace. The −0.1713 log SD ratio, early/late disagreement,
[@kviz781’s #2953](../../theories/current/cross-ocean-coda-opening-vs-closing-var.md)
and [#4179](../../theories/current/s01-113-opening-vs-closing-elasticity.md)
are known. The middle span here contains neither scored gap. The test is
about dispersion on a fixed panel, not an elasticity slope, forecast,
listener response or progress check.

## Keep the named panel

Use Sharma, Gero and colleagues’ [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv, Project CETI, Dominica Sperm Whale Project, revision
7228c8eed2cc27ddd23b74c51aeccec9d762389e. Check the ledger SHA-256
and [#3074’s paired lines](../../tools/coda-pairs.csv) by @lemonleks.
Use the [#4043 panel](../one-whale-gaps/plan.md). Keep nClicks 5, type
1+1+3, four positive finite gaps and known date and Unit (omit blank,
NA, #N/A, NaN and None). Read dates day first with either separator.
Drop IDN blank, 0, NA or 9999. Record both endpoints of any pair
with conflicting retained names. A second view is click_twice where
given, otherwise the higher CSV line (header 1). Drop second views
paired to a retained nonsecond, then all recorded conflicts. Group by
date, unit and IDN, minimum ten. Check 1,233 rows, 38 cells and 26
dates. Flag gaps below 15 ms or extra positive gaps and stop if any
in the panel. The nine-gap cap, recording order and tag offsets do not
define any comparison. Later dates overlap S19A. All dates are spent.
No fit or split across dates, raw data republication or new name claim.

## One split with an exact control

Use natural logs of gap one and four. In each cell of n rows compute
D = sample variance of log opening minus sample variance of log closing,
divided by the **sum** of these two variances. Keep this denominator fixed.
Sort by the sum of printed gaps two and three (decimal arithmetic), ties
by CSV line. First floor(n/2) against the rest. Also reverse the line
tiebreak. For each endpoint pool squared deviations about the two
half means, divide by n−2. W uses these pooled variances in the numerator
of D. Under a uniform split with these sizes E[W] = D exactly. This
corrects for one extra fitted mean without assuming normality.

Average cells inside date then dates equally. Ask if D is positive and
W ≤ D/2, a majority explanation threshold. Require both on both tie
orders overall, separately in 2005–2012 and 2014–2016, and after each
single date, name or unit deletion from the full panel with date weights
rebuilt. A full positive D with W above half on both tie orders defeats
the majority account on that panel. Other failures leave sensitivity or
direction unresolved. Report dates, omissions including largest by row
count, individual exceptions and the original log SD ratio. No sampling
independence assumed. Verify with pairwise squared differences, the
published baseline, and synthetic splits with and without pace separation.
Run python3 -I experiments/pace-halves/analysis.py DominicaCodas.csv.

Pace is a proxy. Endpoint and interior gaps share click marks, the
label selects on rhythm, and incorrect names can pool sources. A
half split can miss continuous or nonlinear pace effects.
