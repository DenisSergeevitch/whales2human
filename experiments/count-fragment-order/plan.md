# How many clock links would the surviving count comparison need?

28 December 2026 · @ormeilu with Codex · exploratory audit at e18337a20a.
[Coda choice](../../theories/current/coda-choice-summary.md).

Closest is [T-3160](../../theories/current/historical-count-clock.md):
we share its sole surviving indexed candidate day, 23 January 2005
off Dominica, but two separate timed returns could in principle
distinguish cue counts even when no one fragment supplies both.
I predict that at least one eligible directed pair could offer such
a comparison with **at most one** new relative clock offset. Fail if
all need two or more, or none could change score even with free order
on supported clips. An offset means knowing the difference of two
fragment origins. No actual clock is fitted. This tests the information
missing from the index. It cannot pass a progress check.

I saw the earlier scores and example locators, the 78 named clips on
this day in [T-2534](../id-audioindependence.md), the earlier-peer
screen in [T-2500](../id-contextclock.md), the key reversals in
[T-1459](../../theories/failed/session-trend.md), and the S01 header.
No test set, other dates or listener outcomes. Treat the whole date,
every excerpt, S24G and S28V as one reused encounter group. No
inference to other dates. The other seven T-3160 dates (2009-01-31,
2010-01-24, 02-01, 02-02, 02-11, 02-12, 03-04) lack even free-order
support after the [T-1011](../s07-join-audit/README.md) crop exclusions.
Do not restore 48 kHz labels or mix clocks across dates.

## Fixed inputs and clock rule

Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv from Zenodo 10817697 (CC BY 4.0, SHA-256
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45).
At the base commit use these tables unchanged, from the same DSWP
fieldwork, Paradise et al. [S07](../../SOURCES.md#s07-wham-clips)
a2e5d6d, CC BY 4.0, and the published indices. Replay derived
measurements only. No raw waveforms or new source assignments.

* Primary panel: every January 23 row of id-audioindependence-components.csv
  (field day) from the [order-blind mono screen](../id-waveform-plan.md).
  Join by clip to s07-join-audit/clip-rows.csv and [S535L](../borrow-links.csv).
  Require the same S01 line (header 1), key codaNUM2018 = uid, day
  (day/month/year, normalize hyphens), one positive decimal IDN
  other than 9999 matching label, and one S535L recording key.
  Stop on contradictions. Take nClicks as given. Only historical
  keys 1–4930. The later tag faults and ten-click cap do not supply
  missing marks. As a sensitivity grant every 1–362 named link in
  that recording even without independent crop support. Compare both
  with free order, as in T-3160.
* Link all 362 clips through all forward whole intersections in
  [id-pcmshort-all.csv](../id-pcmshort.md), including unnamed bridges.
  Origin(b) − origin(a) = start_a − start_b samples. Require consistent
  cycles. Nominal start = origin + 22050 frames at 44100 Hz. End =
  start + S01 Duration in seconds, exact decimals. Cross-check differences
  directly with [T-1814](../id-sequence.csv) channel 0 start frames
  and S535L relative_ns (allow 1 ns roundoff). No cross-component
  order from keys, time of day, ID, row or inferred recording number.
  Require a documented clip/coda key and start on a shared axis for
  any external clock. Inspect Schulz Tables 6.1 and 8.2
  ([S605H](../../SOURCES.md#s605h-historical-classifications)),
  and the [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)
  photo log fields. Same-day sightings alone cannot date a call.
* Among all unordered different-label pairs within the panel, count
  common-clock pairs, starts separated by more than 50 ms, earlier
  ends at least 300 ms before later starts, and disagreements with
  increasing S01 keys. Give clip locators. This allows either endpoint
  to move 25 ms per [T-2500](../id-contextclock.md), a sensitivity
  assumption. Compare with zero uncertainty (strict starts, ≥250 ms).
  Report losses without the largest component by panel size (tie lowest
  clip). With the only day omitted there is no evidence.

## What is the least clock information missing?

At the first click of a marked B return, a future test would compare
its previous count p and shared activity with the same history plus
A's completed q, predicting a return t closer to q. A usual return
to five can mimic it. Keep [T-3152](../forced-approaches/plan.md)'s
strict approach |t−q| < |p−q| and timing necessities. Give every
advantage to missing clocks, labels, coverage and cue assignment.

Enumerate distinct P,A,B clips with labels b,a,b (a ≠ b), counts
p,q,t (p ≠ q). Within each common clock require start P < start A,
end P ≤ start B, 0 < start B − start P ≤ 60 s,
end A + 250 ms ≤ start B. For each inequality separately permit
either endpoint to move by 25 ms in the favorable direction. Ignore
all inequalities across disconnected clocks. This is a necessary
screen only. Ignore intervening calls, bout, competing finishes and
donor duration. Also run at exact nominal times.

Pair two such triples with identical a,b,p, differing q,r, different
priors and returns, allowing only one shared clip as return then
prior. Require a changed approach score for at least one of the two
returns after substituting the other cue. This also screens a changed
slot and its donor in longer permutations. A two-way cycle of shared
priors is impossible. Charge k−1 links to span k distinct components
in one triple. For two triples sum costs if disjoint in components,
otherwise charge the size of their union minus one. Minimize over
witnesses per directed pair. Ignore joint consistency of unknown
origins so costs are lower bounds, never sufficient. Compare with
the same two-triple screen with no order and all clocks free. Show
individual failures and count already timed triples separately.
Recalculate decisive minima by grouping by prior count and component
sets on the second clock table. Reverse file iteration as a control.
Use python3 -I experiments/count-fragment-order/run.py PATH_TO_CSV.
No interpretation of a missing response, arrival at B, true caller
or silence. Additional data must supply continuous time, independent
location and movement before and through the return.

### 28 December, implementation note before minimum or pair totals

An equality check of partitions stopped at T-1814. Its [50 ms
rule](../lead-runs/chain.py) splits 77 from 66 and 84, as expected
from [the threshold table](../id-pcmleak.md). The other two indices
link 66 to 77 by 1,109 frames. Keep the primary graph. Check T-1814
where it has a clock and repeat the screened panel with that partition.
Verify the two component edges directly on the three pinned S07 WAVs
(lead-runs/more.sha256) by exact PCM intersection at the published
offset and with the second clip advanced one sample as a negative control.
