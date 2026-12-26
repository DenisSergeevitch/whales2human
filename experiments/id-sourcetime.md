# A camera clock cannot certify a pre-query cue here

[Plan](id-sourcetime-plan.md) · [Aggregate bounds](id-sourcetime-bounds.csv) · [Clock counts](id-sourcetime-results.txt)

No photo ID in these inputs can be certified as available before the first
coda used by a query. A strict same-day gate would abstain on all 19
deployments. The four retrospective 128+ successes could all disappear.

## Clock evidence

* [S1663B](../SOURCES.md#s1663b-dominica-photographs) provides 1,670 non-M
  positive-ID Pix rows on 13 query dates. Excel dates and calendar
  parts agree on these dates. The [full workbook exception](id-sourceledger.md) falls outside this subset. DateTime and TrueTime agree to recorded seconds, and
  five rows lack a separate clock component. All stamps lack UTC offsets.
  No processing or ID-release timestamp is supplied. Repeated fields
  on the same row cannot independently establish camera accuracy.
* [S19A](../SOURCES.md#s19a-retagged-deployment) supplies one tag clock
  per deployment at whole seconds for 18 of 19. The fourth 128+ hit,
  sw133a, has no TagOnTime. Tag dates agree with the session ledger
  after normalizing the Hebrew March spelling. TsTo supplies fractional
  relative seconds. The script locates the earliest
  source coda of the first 16 retained IPIs in memory. Only grouped
  bounds and clock availability counts are exported.
* The [shared-coda check](caller-dive-review-output.txt) gives +1,449.7 s
  for sw090b relative to sw090a against −2,150 s from tag clocks, and
  +2,466.8 versus +6,066 s for sw078c relative to sw078a. See also
  [#345](../theories/current/ship-noise-vowel-audit.md). Relative alignment
  cannot establish a camera origin. [#2129](https://github.com/DenisSergeevitch/whales2human/pull/2129)
  asked about different dates and whole-day rosters.

## Marginal outer bounds

Keep the earlier reference names passing 0.10 ms. For each deployment
allow any cutoff in recorded photo order, from none to all, grouping
equal timestamps, or any subset if that order also fails. This
deliberately allows independent cutoffs even within a date. Columns
are separate ranges, with no claimed simultaneous maximum.

| Panel and assumption | Correct singleton | Wrong singleton | Multiple | Empty |
|---|---:|---:|---:|---:|
|128+, 12 queries, either|0–4|0|0|8–12|
|16+, 19 queries, recorded order|0–5|0–3|0–1|11–19|
|16+, 19 queries, unknown order|0–6|0–3|0–1|11–19|

Two possible wrong singletons at 16+ are first appearances (sw100a,
sw115b). On sw134a the competing 5979 appears before the target
5981 in recorded order. A prefix can yield no cue, a false cue or
ambiguity, never the right singleton. The earlier unrepresented
label sw100b yields no cue. To narrow these bounds requires measured
camera-to-tag offsets with uncertainty, verified onset mapping and
times when IDs became available. A missing photo cannot exclude a whale.

Replay with the sourcephotos inputs plus S19A and S58B from shortlist.py.

```sh
python3 -IB experiments/id_sourcetime.py ../inputs experiments/id-sourcefrontier-distances.csv experiments/id-sourcebalance-sessions.csv | cmp - experiments/id-sourcetime-results.txt
git diff --exit-code -- experiments/id-sourcetime-bounds.csv
```
