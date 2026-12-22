# Can two tags support both speakers across a long gap?

@KarimovDev with Codex. Exploratory source audit following
[#551](https://github.com/DenisSergeevitch/whales2human/pull/551).
There, after a 4–8 s gap, net rotation was lower 2–4 s after the next
voice started than 2–4 s after the wearer's last click in 6/10 cases.
The alternative recording-key join gave 6/12. These outcomes, T-13,
T-90 and #429 are known. The ten [S01](../SOURCES.md#s01-dominica-dialogues)
incoming rows are 215, 233, 1443, 1552, 1844, 1902, 1948, 2008, 2045
and 2080. The alternative adds 515 and 1010. Only two of the four
dates have a second tag in S01. I have inspected tag inventories,
not linked these exchanges. No unseen sample or annotation of silence.

## Decision before matching

If a wearer A finished and a companion B then started, can we find
both sequences on B's tag with reciprocal caller credits? Misassigned
roles, an untagged third whale or incomplete annotation could all
defeat this check. [T-21](../theories/failed/role-one.md) and
[T-297](../theories/current/pair-range.md) warn against inferring callers
from a clock match. Unlike [#436](https://github.com/DenisSergeevitch/whales2human/pull/436)
or [#642](https://github.com/DenisSergeevitch/whales2human/pull/642),
this is a feasibility audit of two calls each, before testing movement.

1. Count the ten cases above, then the twelve separately. Also give
   the design every opportunity on **all** S01 tags. Count adjacent
   onsets in the same REC from role 1 to another role with 4–8 s
   between A's last click and B's first and ≥5 clicks in B. Keep
   even short A, overlap and competing marks at this upper-bound step.
   No T-13 lockout. Split seven development dates from six
   [spent dates](README.md#which-recordings-count). Repeat from
   [S19A](../SOURCES.md#s19a-retagged-deployment) separately, keeping
   the additional single-tag 103a apart. Never add the releases.
2. First look for a second tag on that day matching B's first four
   gaps, then on the same second tag match every interval and length
   of A (≥3 clicks). Require <2 ms difference per gap. Show how many
   have both matches even before requiring correct role labels, clock
   or order. Require A non-focal and B focal there, with no same-length
   double wearer credit for either focal call on any other tag that day.
3. For a usable source check, require a unique ordered counterpart
   pair and a unique modal offset on the tag pair as in
   [T-90](alignment-plan.md). Estimate it from at least five other
   five-click links (gaps ≥15 ms, first four spanning ≤2 s), excluding
   both calls on each side. Both onset offsets rounded to seconds must
   agree with this mode. Shift the mode by ±1 through ±10 s as decoys.
   Exclude competing marks within 2 ms on all four views, through click
   five for B and through the end for A. Count repeated links once.
4. Report the cascade, examples and dates. Challenge the sparse-data
   explanation by also dropping the same-REC rule and doubling gap
   tolerance to 4 ms for the loose upper bound. Independently recount
   the key bottleneck. Flag unknown path, clock and echo errors.
   No fitting or movement-based selection. Use the two pinned CSVs
   in [inputs.sha256](inputs.sha256), header row 1.

Require at least 20 distinct supported exchanges on four development
dates, the minimum in #551, just to justify a separate movement test.
Require the conclusion to survive removal of the busiest date. Otherwise
record the evidence gap, not a failure of a whale to respond. A pass
would still need new localized audio, documented coverage and a frozen
comparison with prior motion before any claim about recipients.
Run `python3 -I experiments/long_gap_support.py "$D"`.

### File checks before the first match

Fourteen S19A rows have an incomplete or nonpositive interval sequence.
Retain them in onset order, stop at the first invalid interval, require
complete A and at least the first four valid gaps for B. Use Whale for
the broad screen. The 157 missing Focal fields on 133b cannot support
strict reciprocal credit. Treat missing or contradictory focal status
as an abstention there. S01 has complete intervals and uses Whale alone.
