# T02 · Replaying the count and wait comparison

[Result and exclusions](../../theories/failed/wait-count.md) · [Plan and corrections](../wait-count-plan.md#pre-score-corrections) · [Post-score question](diagnosis.md) · [#1327](https://github.com/DenisSergeevitch/whales2human/pull/1327)

Run from the root with Python 3.14 and NumPy 2.5.4 (tested with Python
3.14.7). All other imports are standard library. If using an existing
environment with NumPy, set `P` to that interpreter instead. Use a fresh
external directory: the scorer refuses to overwrite a file. No manual
alignment, downloaded code or author-prepared pairing columns.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.4
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
W=experiments/wait-count
"$P" -I "$W/test_score.py"
"$P" -I "$W/score.py" "$D/S01.csv" "$D/S19A.csv" "$D/decisions.csv"
"$P" -I "$W/check.py" "$D/S01.csv" "$D/S19A.csv" "$D/decisions.csv"
"$P" -I "$W/diagnose.py" "$D/S01.csv" "$D/S19A.csv" "$D/decisions.csv"
```

Both readers verify SHA-256 before parsing. See the [manifest](../inputs.sha256),
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) for the dialogue
marks and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
for the deployment dates. Only `Tag` and `Date` from S19A enter the replay.

- Eight boundary tests, including cross-tag matches and the 2 ms cutoff. `score.py` reports exclusions, date scores, count
  coefficients, shuffle and rotation tails and every refitted date omission.
  It uses decimal click times and removes the baseline predictors from
  each cue column on training rows before fitting its slope. The within-date
  permutations and circular offsets within REC and caller role each use a
  fresh `default_rng(1327)`, 999 draws. Ties within 1e-12 count against the cue.
- `check.py` rebuilds both main sets from scratch with rational-to-integer
  timing, a next-onset search and direct QR fits. Expect `clean` 1,281 rows,
  760 worse, 1.096592208 → 1.097792960; `fixed` 109 rows, 69 worse,
  3.662692949 → 3.254245891. It also checks `lock` (71 scored),
  `screen` (110 scored, 70 misses, 3.690514977 → 3.285086812) and
  `screen_lock` (72 scored, 30 misses, 4.034249706 → 3.357214579).
  For these five modes it verifies each scored key, count, log wait and
  prediction to absolute tolerance 1e−8, not the random controls.
- The [post-score credit screen](../../theories/failed/wait-count.md#disputed-wearer-credits)
  runs with the same commands. Expect 109 disputed rows, 56 on first views.
  The two readers independently tally issues: 148 and 92 with original
  labels, 149 and 93 after exclusions (all and 10 s lockout respectively).
  `score.py` prints per-date exclusions and the counts of changed targets.
- `diagnose.py` keeps predictions fixed. Expect a **26.04% increase** in
  row-weighted error for `fixed`, versus an 11.15% decrease by date. This
  diagnostic was chosen after seeing the date scores.

Keep `decisions.csv` private. `a,b` are S01 lines with header = 1. `count`
is the number at the specified time; `y,m0,m1` are log seconds observed,
predicted from history and predicted with count. Each `mode` is a separate
analysis, never pool them. To show every miss in the five checked modes:

```sh
"$P" -I -c 'import csv,sys
for r in csv.DictReader(open(sys.argv[1])):
    y,h,c = (float(r[k]) for k in ("y","m0","m1"))
    if r["mode"] in ("clean","fixed","lock","screen","screen_lock") and abs(c-y)>abs(h-y):
        print(r["mode"],r["date"],r["a"],r["b"],(c-y)**2-(h-y)**2)' "$D/decisions.csv"
```
