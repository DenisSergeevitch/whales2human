# Does a first-coda unit cue survive removing previous deployments of the same ID?

Local exploratory sensitivity for @alitsvin by Codex. The local #2353
sourceledger branch at 3d96fc398, experiments/id-sourceunitcue.md and
id-sourceunitnull.md, already exposes both successful donors as same-ID.
The length null reweights donors but leaves these sessions available.
#1441 tests pulse lists, #1047 pooled clan classification and #1645
timing drift. This checks removal before nearest matching. Only local
history checked. No untouched encounters, recipient, behavior, horizon
or independent caller truth. The label is the deployment's recorded unit.
A first coda may be nonfocal. Same-ID exclusion uses retrospective truth,
so this cannot be deployed.

Use the hash-locked #2353 id-sourceledger-sessions.csv (23 deployments,
14 dates in 2014–16) and id-sourceunitcue-sessions.csv for replay.
Keep exactly its S19A and S58B [shortlist.select](shortlist.py) tracks
and 19 catalogue-positive deployments with at least 16 IPIs. Primary
queries require 128, secondary 16, including primary. For each query
take earliest S19A TsTo, tie by CSV line, regardless of focal status.
For query and all strictly earlier panel rows require 3–41 clicks and
positive ICIs, divide gaps by their sum. Compare equal click counts
by exact squared Euclidean distance. Return the nearest Unit, abstain
on missing data or cross-unit ties. Keep F and U separate.

Reproduce later-batch full and nearest lists. Start after first coda
end (TsTo + Duration), greedily keep shortlist codas by onset strictly
after last kept end until 16 measurements. Use median of first 16 or
abstain. For each earlier ID take median of per-deployment medians over
all measurements. Keep distances at most 0.10 ms and, for gated lists,
IDs represented in the predicted unit on any earlier deployment.
Never change this IPI history for any deletion.

* Remove every earlier same-ID deployment from rhythm only. Record donor,
  library size, represented units, true-unit availability and competitors.
  Distinguish lost support from misses with a competing unit available.
  Compare correct units to uniform random same-length coda expectation
  after deletion, restricted also to queries with target and competitor.
* For each query delete instead every possible subset of other-ID
  same-length donor deployments matching the number of contributing
  same-ID deployments, averaging uniformly. Also match exact number
  of deleted same-length codas by uniformly deleting that many other-ID
  codas, separately from all other IDs and from the target unit only.
  These last controls retain same-ID donors. Report unavailable matches
  separately. Zero deletions give unchanged results.
* Count correct units, singleton hits, wrong singletons, multiple and
  empty outputs, including unseen IDs. Omit each evaluation date in
  turn with history fixed. Require both primary singleton hits retained,
  no new wrong singleton, and above-chance unit hits with competitors
  after each omission to support transfer. Missing support is inconclusive.
  Verify baseline against prior session rows and inspect decisive donors.
  No threshold changes. Run ../inputs/env/bin/python -IB
  experiments/id_sourcecross.py ../inputs ../research-id-sourceledger/experiments
