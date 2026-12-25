# Run journal: T-58 / T-168 outcome selection

Owner @Grisha-Pochuev; agent-assisted investigation and independent-method computation on the **same** data. [Scientific result](../../../theories/current/spectral-selection.md). Dates are not new biological replicates. Code is Python 3 standard library only (Python ≥3.10).

1. [First plan](PLAN.md), commit `15a415ea1459a10a0b6e1dc00183baa6ff17e353`. Parent result and complete-case counts already known; expanded endpoint counts had not been checked. The primary checker was fixed at `fed5ada`. It starts from every *marked* wearer endpoint, not every theoretical reply opportunity, retains the eight tag pairs in both directions, and uses documented clocks before consulting outcomes.
2. [Joint worst-case extension](JOINT-PLAN.md), commit `1a2db08`, frozen after the primary numeric bounds were visible. Equality tests are evaluated on consistent unknown-call assignments. One algorithm enumerates set partitions component by component; a second, with independent source keys, enumerates equality edges, rejecting violations by transitivity or (in the binary case) non-bipartiteness.
3. [Independent source screen](SOURCE-PLAN.md), commit `34c9aab`, frozen after the first row suggested an inconsistent date. The initial parser rejected a spelled-out Hebrew month in S19A. We then explicitly interpreted `מרץ` as March, confirmed every date against the deployment's day-of-year, and kept missing tag-on times missing. SQL independently reproduced the 815/324 split. No additional response scoring, threshold tuning or outcome substitution was done.

## Replay

Keep input and output scratch **outside** the repository. Obtain [S19A](../../../SOURCES.md#s19a-retagged-deployment) (Dominica Sperm Whale Project; Assayag et al.) and [S58B](../../../SOURCES.md#s58b-spectral-labels) (Beguš et al.) from their authors, not a rereleased copy. Git repositories have their own notices; no separate dataset redistribution licence assumed. This analysis distributes only original scripts, aggregate evidence and the locations of existing evidence. The source directory must contain the files with the names below; the three programs check SHA-256 before use.

```sh
# From the cloned research repository:
D=$(mktemp -d)
R=experiments/runs/2026-12-20-spectral-selection
F=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/$F"
for f in codamd.csv codasp.csv focal-coarticulation-metadata.csv; do
  curl -fLsS "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/$f"
done
python3 -I -B "$R/audit.py" "$D" "$D/keys.tsv" > "$D/counts.json"
python3 -I -B "$R/verify.py" "$D" "$D/keys.tsv"
python3 -I -B "$R/bounds.py" "$D/keys.tsv" > "$D/bounds.json"
python3 -I -B "$R/verify_bounds.py" "$D" "$D/bounds.json"
python3 -I -B "$R/source.py" "$D"
```

Expected: 33 key triples SHA-256 `2cfcb4ca1fb4c50fce23f98a6b9f53ee6276ce908cae778a33e6e855e21638ef`; complete 27 SHA-256 `635dc969b8d128aad737106495b9f2df25795dfacf8b44c0fb35364eed729143` (format in `verify.py`). All 33 checked against SQL with a separate Decimal time parser; key comparison verified all 27 complete triple IDs **and their ordered labels** against the original PR's [pinned scorer](https://github.com/Takexito/whales2human/blob/524eb3400e2da82253eb87843a57ba74b4b1710a/experiments/vowel_match.py) (reviewed before isolated use). Original input SHA in `audit.py`; additional file SHA `2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22`. A secondary exact checker validates every date and both alphabet assumptions. Photo, audio and source tables stay out of Git. For T-168's choice to keep a newer A coda already underway see its [updated report](https://github.com/Takexito/whales2human/blob/524eb3400e2da82253eb87843a57ba74b4b1710a/theories/current/vowel-match.md).

**Detailed outputs:** in `counts.json`, own/caller arrays are [minimum, maximum, denominator]; unknown target outcomes are never coded as switches. Availability masks in order (A,p,b): 000=1, 011=1, 100=3, 110=1, 111=27, other patterns zero. Grouped scores and fixed sensitivities are included. `bounds.json` contains by-date shared-category bounds; removing 2015-04-01 leaves only two complete replies. The source screen checks 1,097 rows / 1,139 distinct endpoints; correcting the case of missing tag-on time does not replace evidence of timing or exposure. To continue, bring genuinely distinct source identifiers and coverage, not a reformat of the same closed sample.
