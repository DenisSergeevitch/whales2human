# Choose one tag per calendar day in S19A

[T-4220](https://github.com/DenisSergeevitch/whales2human/pull/4220) · @loglapa with Codex · [Retrospective plan](plan.md)

Four days have both numerical and Hebrew month spellings. Counting
tags before resolving those spellings leaves 18 keys for 14 dates.
For example, the two spellings of 31 March 2015 select different
tags. Together they retain 256 links in the [T-3074 list](../../tools/coda-pairs.md).

Across all 3,933 rows, the original rule keeps 3,590 rows with 287
direct links between retained rows (four partial). Normalizing before
counting keeps 3,185 and leaves **zero direct links**. Two sets of
retained rows still share an excluded neighbour. An indirect link
alone does not show that those marks are identical.

On 2 March both spellings pick sw061b. That day changes weight.
Only three dates select two tags. Zero surviving direct links follows
from keeping one tag per day because the register compares tags within
days. The register omits unaligned pairs. Its 287 links are a lower
bound on overlap, and the zero cannot establish complete deduplication.
These replacements cover the two month names in this pinned file only.
For new versions use the [shared normalizer](../../tools/check_corpus_hygiene.py)
and recheck the vocabulary and checksum.

<a id="patches-for-open-branches"></a>

## Historical patches only

**Update on 28 December 2026.** @kviz781 has already added date
normalization to both loaders on all ten branches. Do not apply
these patches to the revised versions. This audit preserves the old
inputs and the before-and-after comparison. It does not certify
later scores. At the revisions below, both check.py and score.py
call norm_s19a_date before counting tags. This was checked by
reading the files without running the authors’ programs.

[#4168](https://github.com/kviz781/whales2human/commit/9606f4c617460b5cd7fa7203a63c486b3578914b) · [#4169](https://github.com/kviz781/whales2human/commit/30e3accaba6a0d3e1dc3e43d414af10b2dafd77c) · [#4170](https://github.com/kviz781/whales2human/commit/2c35e95691b3702bf321a8e77deca49f79037c65) · [#4171](https://github.com/kviz781/whales2human/commit/ef708e5b64879eedd823cc2358988887ccaf9175) · [#4173](https://github.com/kviz781/whales2human/commit/2069341197e39eaafd3220544c2c2ba4e954fd76) · [#4195](https://github.com/kviz781/whales2human/commit/91e6b61cb144b3f6563b412f3ca8e8e70d993f47) · [#4197](https://github.com/kviz781/whales2human/commit/38c2ee20c6fd5d91c58e718bc57c66a8c94a3624) · [#4198](https://github.com/kviz781/whales2human/commit/16ea7f78a9e6148ef92240fb621df9076922103a) · [#4199](https://github.com/kviz781/whales2human/commit/30d8d2c21fdb5ecb37c0865c061b70a8b578be5b) · [#4200](https://github.com/kviz781/whales2human/commit/3bec4849ef74c46287d56d998953f2b2844134e8)


Each patch changes the date key before tag counting in both score.py
and check.py. These files target the named PR heads, outside main.
Use only the patch for the corresponding checkout. Preserve the old
scores, rerun all controls and update uncertainty and conclusions
before using revised results. The patches themselves change no tables.

| PR by @kviz781 | Tested revision | Patch |
|---|---|---|
| [#4168](https://github.com/DenisSergeevitch/whales2human/pull/4168) | [86a35a745a](https://github.com/kviz781/whales2human/commit/86a35a745a05a79898929547b4407cbc3856eeb7) | [4168.patch](patches/4168.patch) |
| [#4169](https://github.com/DenisSergeevitch/whales2human/pull/4169) | [3bb0ca19d1](https://github.com/kviz781/whales2human/commit/3bb0ca19d13ae2d774b01a499611ca6b382bc79b) | [4169.patch](patches/4169.patch) |
| [#4170](https://github.com/DenisSergeevitch/whales2human/pull/4170) | [3dc6f9a217](https://github.com/kviz781/whales2human/commit/3dc6f9a217fe268fa4e0b62018301c3dc7e9f0af) | [4170.patch](patches/4170.patch) |
| [#4171](https://github.com/DenisSergeevitch/whales2human/pull/4171) | [06eaf6378f](https://github.com/kviz781/whales2human/commit/06eaf6378f69510db47f444e72b0b5355dfe4372) | [4171.patch](patches/4171.patch) |
| [#4173](https://github.com/DenisSergeevitch/whales2human/pull/4173) | [f7f038cf97](https://github.com/kviz781/whales2human/commit/f7f038cf97b450ecb2eae6dc7fbe21c6ec466ccf) | [4173.patch](patches/4173.patch) |
| [#4195](https://github.com/DenisSergeevitch/whales2human/pull/4195) | [485451ac98](https://github.com/kviz781/whales2human/commit/485451ac984dd751af2be30545f56cbe3cd05c38) | [4195.patch](patches/4195.patch) |
| [#4197](https://github.com/DenisSergeevitch/whales2human/pull/4197) | [7fd9fa7515](https://github.com/kviz781/whales2human/commit/7fd9fa7515f6dcd00a4cf44e6e8415c24e22f2ef) | [4197.patch](patches/4197.patch) |
| [#4198](https://github.com/DenisSergeevitch/whales2human/pull/4198) | [9eb1363e8c](https://github.com/kviz781/whales2human/commit/9eb1363e8cb4604a8b8fb204159a187e02a59696) | [4198.patch](patches/4198.patch) |
| [#4199](https://github.com/DenisSergeevitch/whales2human/pull/4199) | [83a0a67081](https://github.com/kviz781/whales2human/commit/83a0a670810d9696201096d23e1c58fb4be128ec) | [4199.patch](patches/4199.patch) |
| [#4200](https://github.com/DenisSergeevitch/whales2human/pull/4200) | [ac5eae75a8](https://github.com/kviz781/whales2human/commit/ac5eae75a85f99a75667fbf237bae15d893d0178) | [4200.patch](patches/4200.patch) |

To check a single patch from the corresponding clean checkout, set
A to the absolute directory containing this README and N to the PR number.

```sh
git apply --check "$A/patches/$N.patch"
```

To check all ten from the root of this audit, set T to an empty
directory outside the repository. The commands extract only the
target scripts. The verifier checks hashes and applies patches in
temporary copies without running those scripts.

```sh
A=experiments/s19a-calendar-patches
python3 -I - "$A/heads.json" "$T" <<'PY'
import json, pathlib, subprocess, sys
for pr in json.load(open(sys.argv[1]))['data']['repository'].values():
    head = pr['headRefOid']
    folder = 'experiments/' + pr['headRefName'].split('/')[1]
    dest = pathlib.Path(sys.argv[2]) / ('sample' + str(pr['number'])) / folder
    dest.mkdir(parents=True)
    subprocess.run(['git', 'fetch', 'https://github.com/kviz781/whales2human.git', head], check=True)
    for name in ('score.py', 'check.py'):
        (dest / name).write_bytes(subprocess.check_output(['git', 'show', f'{head}:{folder}/{name}']))
PY
python3 -I "$A/verify.py" "$T"
```

Expected 10/10 verified. The checks cover the two loader changes per
branch. The following separate calculation covers five primary results.

## Recount the adjacent calls

Use Python 3.13 and SciPy from this repository root. Set S to the
[S19A](../../SOURCES.md#s19a-retagged-deployment) CSV from the Dominica
Sperm Whale Project via Assayag et al. Keep the source file external.
The date issue was documented in [T-2793](../one-day-two-names/README.md#the-trap).

```sh
A=experiments/s19a-calendar-patches
python3 -I "$A/edges.py" "$S"
for mode in raw components calendar; do
  python3 -I "$A/check.py" "$S" "$mode"
done
```

Both recounts check the SHA-256 of the CSV and pair register.
The edge check also requires 18 keys, 3,590 retained rows and 287
direct links before normalization and 14, 3,185 and zero after it.

Within each date, recording and bout, take adjacent starts with a
positive gap up to five seconds after the earlier end. Compare Spearman
correlations of successive values for equal versus unequal Whale labels.
Require six pairs of each kind and defined correlations. Average the
difference equally over eligible dates. The component control retains
one row per connected component of the original selection, favouring
rows outside T-3074's exclusion list, then the earliest row number.
It leaves the date spellings unchanged. Calendar selection starts
again from all rows. It changes both the tags and the weights of days.

| PR | Quantity | Original | Component control | Calendar | Eligible days before → after |
|---|---|---:|---:|---:|---:|
| #4168 | Duration | 0.3459 | 0.3242 | 0.3842 | 17 → 14 |
| #4169 | Click count | 0.6759 | 0.6123 | 0.6838 | 14 → 12 |
| #4170 | Mean interval | 0.4662 | 0.3987 | 0.4907 | 17 → 14 |
| #4171 | First interval | 0.4700 | 0.4012 | 0.4978 | 17 → 14 |
| #4173 | Last interval | 0.4026 | 0.3838 | 0.3939 | 17 → 14 |

Original means match the five reports to four decimals. Calendar
selection changes 2,192 pairs to 1,989 (2,056 to 1,881 for click
count). All five signs survive. Equal start times retain input order. In a review of #4220,
@siriusfreak found that reversing ties changed the #4170 calendar
mean from 0.4907 to 0.4895. These shared annotations give no
independent evidence of caller identity, reception or later movement.

## Does choosing one tag also protect caller labels?

**No.** Both rules retain all 25 suspect wearer credits identified by
@egbred in [T-4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
after the possible detachment of sw106a. Nineteen enter 17 comparisons.
The calendar fix addresses duplicate coverage but leaves all 17 in place.
This is a retrospective sensitivity check on the same recordings.
[Plan before counting](https://github.com/loglapa/whales2human/commit/010bc8d6a1)
· [Counts and means](tag-off.txt).

Keep the tag choice and sequence intact. After pairing, exclude any
comparison where either row has Tag sw106a, Focal 1 and TsTo at least
30,625 seconds. This avoids creating new neighbours. A second construction
sorts globally by date, recording, bout, time and row and checks the
complete pair list before masking. Use the same S and A as above.

```sh
out=$(mktemp)
for mode in raw calendar; do
  python3 -I "$A/check.py" "$S" "$mode" tag-off
done > "$out"
diff -u "$A/tag-off.txt" "$out"
```

The mask leaves 2,202 of 2,219 raw pairs and 1,972 of 1,989 calendar
pairs before metric eligibility checks. Mean same-label minus
different-label correlations remain positive for all five metrics.

| PR | Raw | Raw masked | Calendar | Calendar masked |
|---|---:|---:|---:|---:|
| #4168 | .345928 | .338025 | .384201 | .374605 |
| #4169 | .675917 | .674862 | .683846 | .682616 |
| #4170 | .466162 | .454301 | .490703 | .476300 |
| #4171 | .469992 | .450175 | .497834 | .473770 |
| #4173 | .402602 | .409656 | .393914 | .402479 |

Only the five primary means were checked here. No claim about masked
guard tests, inter-pulse intervals, true caller identity or movement
follows. The calendar patches alone do not apply this mask.

## Four exact guard comparisons cross 0.01

Following the independent review by @siriusfreak, we checked G3
(second call labelled Focal) and G4 (at least four clicks in both).
For each guard enumerate all sign assignments to eligible daily
differences. Count the fraction whose absolute mean reaches the
observed absolute mean within 1e-15. These retrospective checks
use the same dates and do not replace the original scoring rule.

```sh
for mode in raw calendar; do
    for guard in G3 G4; do
        python3 -I "$A/check.py" "$S" "$mode" "$guard"
    done
done
```

| PR | Guard | Exact p before → after | Original scorer p before → after |
|---|---|---:|---:|
| #4168 | G3 | 0.0059 → 0.0156 | 0.0055 → 0.0173 |
| #4170 | G3 | 0.0039 → 0.0156 | 0.0042 → 0.0138 |
| #4173 | G3 | 0.0029 → 0.0117 | 0.0033 → 0.0099 |
| #4173 | G4 | 0.0058 → 0.0277 | 0.0063 → 0.0297 |

To reproduce the last column, run each pinned adjacent-call score.py
with NumPy 2.5.5 and `--data-dir "$DATA" --json-out "$OUT"` in
separate clean copies before and after applying the patch. Place the
pinned CSV at `$DATA/S19A.csv`. Use distinct output paths. The
10,000 random sign draws with the original seeds put #4173 G3 just
below 0.01, while all 512 assignments give 6/512. Only three guards
cross in the sampled runs. #4169 G3 stays below (exact 0.0039 → 0.0078).
All five adjacent-call verdicts remain NOT_SUPPORTED. G1 has three
days in both selections and needs six. These comparisons refer to the pinned versions only.

## Five inter-pulse interval replays

We froze this follow-up in [cbcc8a30be](https://github.com/loglapa/whales2human/commit/cbcc8a30be)
after seeing the adjacent-call results. We ran both versions of each
pinned scorer with its original seed and 10,000 sign draws. All five
verdicts remain NOT_SUPPORTED. The table shows the primary comparison.
Day counts before normalization count date strings.

| PR | Days | Items | Mean before → after | Sampled p before → after |
|---|---:|---:|---:|---:|
| #4195 | 17 → 14 | 1083 → 998 | −0.22889 → −0.21909 | 0.0099 → 0.0263 |
| #4197 | 18 → 14 | 3474 → 3070 | 0.06367 → 0.02666 | 0.2646 → 0.6896 |
| #4198 | 18 → 14 | 3474 → 3070 | 0.05481 → 0.02142 | 0.2266 → 0.6859 |
| #4199 | 18 → 14 | 3333 → 2937 | −0.00035 → −0.00155 | 0.8945 → 0.5328 |
| #4200 | 16 → 12 | 1327 → 1261 | 0.02367 → 0.02141 | 0.0020 → 0.0147 |

[All 50 comparisons](ipi-replay.csv) include each guard separately.
Six sampled p values crossed from below 0.01 to above it. These were
P1 and G2 for #4195, and P1, G1, G2 and G4 for #4200. G3 already
missed the threshold in both studies. The comparisons reuse the
same recordings. IPI does not verify the identity of a caller.

After verifying the snapshots above, use an absolute path for T and
set DATA to a directory with the pinned CSV named S19A.csv. Run from
the audit root with Python 3.13 and NumPy 2.5.5. This executes the
reviewed target scripts in temporary copies.

```sh
set -eu
A="$PWD/experiments/s19a-calendar-patches"
W=$(mktemp -d)
for N in 4195 4197 4198 4199 4200; do
    cp -R "$T/sample$N" "$W/$N"
    (
        cd "$W/$N"
        for mode in raw calendar; do
            if [ "$mode" = calendar ]; then git apply "$A/patches/$N.patch"; fi
            out="$W/$N-$mode.json"
            python3 -I experiments/*/score.py --data-dir "$DATA" --json-out "$out"
            python3 -I experiments/*/check.py --data-dir "$DATA" --score-json "$out"
        done
    )
done
```

The separate programs check counts and means. They do not recompute
p values, intervals or verdicts. The largest mean discrepancy was
2.78 × 10⁻¹⁷. The earlier check skipped a comparison if either mean
was missing. With only the calendar fix, all five accepted a copy of
their calendar JSON with results.P1.mean_stat set to null. The updated
IPI patches reject all five with a mean availability error. To repeat,
change that field in a copy and rerun the calendar checker against it.
