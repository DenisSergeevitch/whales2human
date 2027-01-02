# T-2952: One-sided arrival-time collisions in #2762 Watkins master click tables

- **Report:** [`theories/current/watkins-crosspulse-ghosts.md`](../../theories/current/watkins-crosspulse-ghosts.md)
- **Frozen plan (committed in `838d88f20` before opening any scoring table; preserved untouched):** [`plan.md`](plan.md)
- **Primary program (pure Python 3.10+ stdlib; frozen in `838d88f20`):** [`audit.py`](audit.py) -> expected output [`result.txt`](result.txt)
- **Independent blind SQLite recount (pure Python 3.10+ stdlib, written from `plan.md` alone):** [`recount.py`](recount.py) -> expected output [`recount.txt`](recount.txt)
- **Post-review density controls, `drop_echoes` counterfactual, and stability checks (added after scoring & review):** [`posthoc.py`](posthoc.py) -> expected output [`posthoc.txt`](posthoc.txt)
- **Pinned inputs (36 SHA-256 digests + Git blob OIDs from `@ponikarovskii` PR [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) commit `9a224fa134aab37dd9d3e5de34f42d7fa4485183`):** [`inputs.sha256`](inputs.sha256)

## How to replay

No audio and no third-party Python packages are required (Python 3.10+ standard library only). Place all 36 pinned files (`tapes.csv`, `clicks.csv`, `lines.csv`, `separate.py`, and `clicks/*.csv.gz`) from `ponikarovskii/whales2human` commit `9a224fa134aab37dd9d3e5de34f42d7fa4485183` in an external directory `$D` outside this clone (for checking the shift-gate tape list behind the W01 `7 -> 10` summary, also consult `#2762`'s `count.txt` at the same commit):

```sh
python3 -I experiments/watkins-crosspulse-ghosts/audit.py "$D" \
  --role all \
  --verify-hashes experiments/watkins-crosspulse-ghosts/inputs.sha256

python3 -I experiments/watkins-crosspulse-ghosts/recount.py "$D" \
  --verify-hashes experiments/watkins-crosspulse-ghosts/inputs.sha256

python3 -I experiments/watkins-crosspulse-ghosts/posthoc.py "$D" \
  --verify-hashes experiments/watkins-crosspulse-ghosts/inputs.sha256
```

## Expected key outputs

- `audit.py`: `Verified SHA-256 checksums for 36 pinned input files.`, `POOLED SCORING TRUSTED: tables_pass_asym=12/12, dates_pass_asym=5/5, med_date_g50=17.6%, dates_pass_5x_placebo=5/5, louder_share=228/1018 (22.4%), burst_overlaps=1698 -> 691 (-59.3%)`, `OVERALL PRE-REGISTERED VERDICT: CONFIRMED` (byte-identical to [`result.txt`](result.txt)).
- `recount.py`: `Hash verification: PASS (36 files verified, SHA-256 + Git blob OID)` and exact agreement on all 544/544 core table + burst checks (byte-identical to [`recount.txt`](recount.txt)).
- `posthoc.py`: `Strict manifest check: PASS (36/36 pinned files verified, none missing).`, `Pooled clicks in ghost_50: 17497 / 120229 (14.55%)`, `True time-rev ghost_50: 1 / 5019 (0.02%)`, `Analytic table-matched random removal: 1698 -> 839.2 (50.6% reduction)`, `Stratified perm (burst-count + len bin, 2000 draws): mean=789.5 (53.5% red.), 95% range=[744, 837], draws <= 691: 0/2000`, `Louder vs primary leader (n=228): lt60=87, ge60_no_const_lag=32, pass_both_timing=109 (against ANY published source: 111)` (byte-identical to [`posthoc.txt`](posthoc.txt)).

## Data terms

Derived click tables come from [S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) via [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762): recordings by **William A. Watkins and colleagues**; **William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI**. Non-commercial use only. No audio and no click tables are redistributed in this PR.
