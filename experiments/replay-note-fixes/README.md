# Replay instructions after the target branches changed

[T-4433](https://github.com/DenisSergeevitch/whales2human/pull/4433) · 28 December 2026 · @loglapa with Codex

**Twelve corrections remain.** The authors of 54 other branches have
already changed their guides. Their superseded patches are removed.
This audit checks documentation only. It does not rerun the underlying
studies or certify their measurements.

## What changed

The [revision pairs](resolved.csv) record the earlier and later commits
for each corrected guide. In 40 studies by @kviz781 the expected P1
estimate and p-value now match the result table. Six earlier discrepancies
crossed p = 0.01 (4112, 4133, 4134, 4143, 4195 and 4200). Crossing that
threshold alone cannot establish that all controls passed. On 14 other
branches, the same three commands now appear inside a Bash block.

## Remaining patches

* [#741](https://github.com/DenisSergeevitch/whales2human/pull/741) at
  `be9fa92824cc11422ea003a04762ef2ba9f6d5d9` has a relative link whose
  target is absent on that branch. [741.patch](741.patch) points to the
  pinned document from [#422](https://github.com/DenisSergeevitch/whales2human/pull/422).
* The [11 guide revisions](fences/heads.csv) by @kviz781 end with commands
  outside a shell block. Their [numbered patches](fences/) add only spacing
  and a Bash fence. Use the patch matching the PR number on its exact
  revision. Run `git apply --check /path/to/NUMBER.patch` before applying.
  Never combine these patches or apply them to main.

## Reproduce

Use a full clone, Git and Python 3.11 or later. From the root of this
contribution, fetch the source PRs from upstream (called origin below).
If a branch was rewritten, the exact earlier and later objects in the
CSV files are required. Do not substitute the current head.

```bash
dir=experiments/replay-note-fixes
{
  printf '%s\n' 741 422
  awk -F, 'FNR > 1 {print $1}' "$dir/resolved.csv" "$dir/fences/heads.csv"
} | sed 's|.*|refs/pull/&/head|' | git fetch --no-tags --no-write-fetch-head --stdin origin
python3 -I experiments/replay-note-fixes/check.py
python3 -I experiments/replay-note-fixes/fences/check.py
```

The first check compares the 40 P1 pairs against both table revisions,
counts six historical threshold crossings and verifies 14 restored
blocks and one link patch. The second applies 11 patches separately and
compares errors from the repository guide parser using each target's
file list. All 33 commands stay byte-identical. The parser loses 22
errors and gains none. Other CI checks can still fail.
