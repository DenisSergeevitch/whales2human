# Does a different click count still provide useful context?

Local exploratory sensitivity for @alitsvin by Codex. The original
batch result (7a6e7225b) and purged donor test (cb8157683) are known.
[#767](../theories/current/unit-memory.md) compared known five-click
repertoires, [#1016](../theories/current/unit-pairs.md) compared
unit representations. Remove all calls of the query count from
both sides of the unit comparison. Local history checked. These
are reused dates with no within-day order, independent physical
source truth, listener or behavioral forecast.

Keep all 4,116 verified S24G calls (Excel serial day since 1899-12-30,
2005 and 2007–10). Require 3–10 clicks, positive duration and gaps at
four decimals, no day/gap duplicates including unnamed copies. Invalid
rows get no name and cannot supply context. Keep all rows for unit
coverage, including manual noise. Reproduce calfcontext type and
name routing. Strictly earlier days only, unit-independent type
centroids average daily means of ordered gap shares within count
and type over valid non-noise calls excluding pooled, including
unnamed. Unique Euclidean nearest or missing token. Freeze each
training day's predicted types before adding labels. Historical name
templates use same predicted query type, historical manual type,
count and selected unit (all units for global), earlier valid named
non-noise calls. Need two four-digit nonzero IDs, unique nearest
daily-balanced gap-share template and distance strictly below half
its closest rival separation. No pooled training for type or name.

Original context is the normalized histogram of (count,predicted
type including missing) on other valid calls that day, comparing
to equally weighted earlier daily normalized histograms per unit.
Use unique nearest Euclidean unit or abstain on tie, no peers or no
unit profiles. Disjoint removes all calls matching query count before
each normalization, dropping empty historical unit-days. Name gallery
and type predictions always stay fixed. No global fallback. Mixed
days use the complete mixed batch. Report empty context, mixed and
single days separately, first labelled days, unnamed coverage and
per-count support. No query ID, unit or type used to route.

Matched random control keeps exactly the disjoint number of peers
per query and calls per historical unit-day, sampling without replacement
from all eligible counts excluding the query itself. Rebuild historical
unit profiles at these sizes. Use 512 draws with NumPy PCG64 seed
2517. Within each draw share past unit-day samples across later days
for the same query count. Share peer count draws for equivalent
excluded tokens within day. Count exact distance ties as abstentions.
Report means and 2.5/97.5 percentiles over draws as simulation spread.

Compare unit accuracy averaging days equally with abstentions missed,
named hits/errors and pooled 6070/6068 errors versus original, matched
draws and global. Unknown 0 and 59871 coverage only. Require more
named hits and no more named or pooled errors than global overall
and through each omission of one evaluation day keeping history
fixed. Do not equate loss against thinning with biological source
dependence. Run python3 -IB
experiments/id_calfdisjoint.py ../inputs
