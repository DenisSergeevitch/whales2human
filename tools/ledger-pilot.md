# Per-PR ledger fragment pilot, PR audit, conflict preflight and resolver

T-1292 · [#1292](https://github.com/DenisSergeevitch/whales2human/pull/1292) · T-1379 · [#1379](https://github.com/DenisSergeevitch/whales2human/pull/1379) · T-3499 · [#3499](https://github.com/DenisSergeevitch/whales2human/pull/3499) · Addresses [#434](https://github.com/DenisSergeevitch/whales2human/issues/434) · @lebedevilya with Antigravity · 2026-12-22 (T-3499: with an AI agent · 2026-12-26)

## Problem

Every research PR currently appends to `DISCOVERY_REVIEWS.md`, `LOG.md`, `SOURCES.md`, and index files (`theories/failed/README.md`, `experiments/README.md`). With 200+ concurrent open PRs, unrelated contributions repeatedly conflict on these shared append-only files even when their analysis files are byte-identical (documented in [#434](https://github.com/DenisSergeevitch/whales2human/issues/434)).

## Pilot design (opt-in, zero breaking changes)

`tools/ledger_pilot.py` uses Python 3.11+ standard library only and provides five workflows:

1. **One file per PR (`records/{reviews,log,sources,failed,experiments}/<PR>.md`) + deterministic rebuild (`build`):**
   - `validate` checks filename (`<PR>.md`), `YYYY-MM-DD` date, matching `#<PR>` / `/pull/<PR>` link, `@owner` handle, `## ` section heading for `experiments`, and exact table column counts (**8 columns** for `LOG.md` `## Contributions`, **4 columns** for `SOURCES.md` `## Use log`, **3 columns** for `theories/failed/README.md`).
   - `build` deterministically compiles fragments in ascending PR-number order into self-contained GFM blocks (`<!-- ledger-pilot:<kind>:start --> ... <!-- ledger-pilot:<kind>:end -->`) with their own table headers, placing `sources` inside `## Use log` (before `## Which recordings overlap`), `failed` before `[Live questions](../current/)`, `log` at the end of `## Contributions`, `reviews` at the end of `DISCOVERY_REVIEWS.md`, and `experiments` at the end of `experiments/README.md`. Existing historical entries stay untouched.
   - `build --check` verifies the combined files are in sync without modifying them.
2. **Read-only merge-conflict preflight (`preflight`):**
   - Uses `git merge-tree --write-tree --name-only <base> <head>` without mutating the working tree or index. Note: a local `.gitattributes` `merge=union` rule can silently auto-merge append-only ledgers and hide conflicts from `preflight`; keep default merge drivers when auditing conflicts.
   - Classifies conflicts into `shared_ledgers` vs `research_files`.
   - With `--prior-head <sha>`, compares only the **branch's own non-ledger files** since each commit's merge-base with `<base>` (`git merge-base <base> <prior_head>` vs `git merge-base <base> <head>`), so unrelated files merged into `main` never trigger false alarms while any edit to the branch's own analysis files is caught as `RECONCILIATION DRIFT`.
3. **Read-only PR hygiene audit (`audit --pr <N> [--base main]`):**
   - Usable immediately on the current workflow. Verifies that PR `#<N>` has exactly one entry in `DISCOVERY_REVIEWS.md`, one 8-column row in `LOG.md` `## Contributions`, and one 4-column row in `SOURCES.md` `## Use log` (before `## Which recordings overlap`), plus 4-column validity for any `LOG.md` `## Open tracks` row matching the PR.
   - Also walks up each matched row's contiguous pipe block in `LOG.md` and `SOURCES.md`, and (with `--base`) validates **every** pipe block and data row in any modified index table (`theories/failed/README.md` 3 columns, `theories/current/README.md` 2 columns, `discoveries/README.md` 4 columns) to confirm expected column counts and a valid GFM header + `---` separator (catching both malformed edits and blank lines inserted above unchanged rows).
   - With `--base <ref>`, also verifies every relative local Markdown link in non-ledger `.md` files changed by the branch.
4. **Read-only repo-wide table check (`check-tables [--only FILTER]`):**
   - Audits every pipe block and data row across all 5 shared ledger/index files (`discoveries/README.md` 4 cols, `theories/current/README.md` 2 cols, `theories/failed/README.md` 3 cols, `LOG.md` `## Open tracks` 4 cols and `## Contributions` 8 cols, `SOURCES.md` `## Use log` 4 cols) for detached blocks and wrong column widths.
5. **Combine added lines in a conflicted merge (`resolve`):**
   - **Merging a PR into `main`** (the maintainer's case in [REVIEW.md](../REVIEW.md#when-only-shared-records-conflict)): when `git merge` stops on conflicts, run `python3 -I tools/ledger_pilot.py resolve --into-main`.
   - **Merging `main` into a PR branch:** run `python3 -I tools/ledger_pilot.py resolve` without the flag.
   - It covers `DISCOVERY_REVIEWS.md`, `LOG.md`, `SOURCES.md`, `experiments/README.md`, `theories/current/README.md` and `theories/failed/README.md`. Where the sides conflict it keeps `main`'s lines first, then the PR's. The flag only sets that order. Files are rebuilt from the git index, so hand edits made since the merge stopped are overwritten.
   - It stages the files, never commits, and ends with `check-tables`. If that reports a fault, for example a malformed row the PR brought, the exit code is 1 but the files are already staged. Review the staged result before committing.
   - It refuses and changes nothing if no merge is in progress, any other file conflicts, a side changed or removed existing non-blank lines in a conflicting region, both sides added or edited the same entry differently, or joining the two would break a table or put text under a heading that the other side added in the conflicting region. If a write or `git add` fails, it restores the files.
   - The same entry means the same PR in `DISCOVERY_REVIEWS.md`, `LOG.md` and `SOURCES.md` rows, the same `T-<number>` track or else linked page in index and `LOG.md` Open tracks rows, the same source ID in `SOURCES.md` `## ` headings, and the same track or text in other `## ` headings.
   - Limits: contradictory entries and other duplicates are both kept, among them `###` headings, Open tracks rows with no `T-<number>` or link, and source IDs with no digit after the S. A line can end under a heading that `main` added outside the conflicting region (5 of 144 tried). A row can join a new table of the same width that the other side added in the same place. Level-1 and underlined headings are not checked.
   - Why not git's `merge=union`: in [#3370](https://github.com/DenisSergeevitch/whales2human/pull/3370) and [#3374](https://github.com/DenisSergeevitch/whales2human/pull/3374) it silently keeps two versions of a row that both sides edited. `resolve` refuses both.
   - @sergey-nechaev ran `resolve` on every open PR and suggested the closing table check and ignoring changed blank lines.
   - The maintainer's review found that a line of 99 or more `=` signs was taken for a conflict marker, so the text after it was lost. The marker is now longer than any line in the files, and out-of-order or unfinished sections are refused. It also found that a linked ledger could make `resolve` change a file elsewhere. A ledger that is a link in the index or on disk, or that lies in a linked folder, is now refused.

## Who runs `build` and when (and current status)

- **Contributors never run `build` or commit compiled ledger outputs on PR branches.** Committing compiled outputs on PR branches would reintroduce the exact same append-only merge conflicts. Under the pilot, a contributor would only add/update `records/{reviews,log,sources,failed,experiments}/<PR>.md` and run `validate` (plus `preflight`).
- **The maintainer (or a post-merge workflow on `main`) runs `build` on `main` after merging a PR**, committing the regenerated combined blocks once on `main` so readers always have a single authoritative combined history.
- **Current status:** Until the maintainer updates `AGENTS.md` to adopt this pilot, a fragment file alone does **not** meet the current three-record merge requirement in `AGENTS.md`. Meanwhile, `preflight`, `audit`, and `check-tables` work immediately as read-only checks on the current workflow, and `resolve` works in a merge between `main` and a PR branch.

## Check from the repository root

```sh
python3 -I tools/test_ledger_pilot.py
python3 -I tools/ledger_pilot.py preflight --base main --head HEAD
python3 -I tools/ledger_pilot.py audit --pr 1290
python3 -I tools/ledger_pilot.py check-tables
```
