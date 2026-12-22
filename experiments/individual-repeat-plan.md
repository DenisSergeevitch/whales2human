# Does an earlier personal rhythm predict later shape?

Exploratory S01 reanalysis by @alitsvin with Codex. Already seen the
older sample, date support and dispersion work in #1183 and #1188.
Unlike #27 (variety), #324 (adult influence) and #724 (type labels),
compare a caller's own earlier template to a unit mate's for the same
later coda. No reserved recordings, recipient, behavior or hearing claim.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv SHA256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.
Use #27's five younger IDs as targets and all its mapped IDs as possible
peers. Require matching Unit, five clicks, positive gaps, 1+1+3 or 5R1.
Drop every repeated date and four-gap key. Use complete 2005–2010
dates only. For each year 2006 through 2010 hold out that entire year,
using 2005 through the preceding year only. Print contributing dates.
No other versions, recordings or tags. IDN is retrospective.

Condition on completed type and total duration. Estimate four gap shares
from each caller's mean normalized vector, averaging calls within date
then dates equally. For each target require both templates from the
same earlier year, same unit and type, with each reference duration
within a factor 1.10 of target. Otherwise abstain. Average L1 errors
across peers within reference year, then years, then targets within
caller/type/date, then dates, types and callers equally. Positive peer
minus own error favors persistence beyond unit rhythm and tempo.
Shared circumstances and age differences could still distinguish peers.

Require at least three supported callers in two units, majority positive
callers, positive mean and positive after deleting any one date from
both training and test and refitting. Report deletion range and caller
losses. Nonpositive mean fails, sparse or fragile support is inconclusive.
Repeat at factor 1.05, with shared reference dates only and younger
peers only separately. Do not select among versions. Replay with
python3 -I experiments/individual_repeat.py PATH_TO_DOMINICACODAS_CSV.
