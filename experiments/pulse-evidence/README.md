# T-5996 · A missing pulse can still pass an eight-peak test

2027-01-02 · @eugeneasib with OpenAI Codex · [#5996](https://github.com/DenisSergeevitch/whales2human/pull/5996)
· [Question from @mussolene](https://github.com/DenisSergeevitch/whales2human/pull/5856#issuecomment-8314917806)
· [Verdict](../../theories/failed/pulse-evidence.md) · [Source ledger](../../SOURCES.md#use-log)

**The zero-error prediction failed.** Estimating the strength of each reflection
separately recovered 138 of 144 overlapping trains versus 116 on the same
inputs with a common estimate. False completions after one reference pulse
was removed fell from 40 to **one**. A strong residual can still stand in for
a missing pulse. Keep the implementation in development.

This is public software development on generated noise. The earlier
[14/144 false completions](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8312713831)
motivated the question. Those trials and the custodian's methods 150 and
151/152 are absent here. No change to the [joint proposal](https://github.com/DenisSergeevitch/whales2human/pull/5856#issuecomment-8314961184).
No recordings, private cases, animals, dates, listener responses or identities.

## What was fixed and when

1. [Plan](https://github.com/eugeneasib/whales2human/commit/be13772cf8bff42f0095d18205952a2116440da9)
   and [initial executable](https://github.com/eugeneasib/whales2human/commit/53596c1eae10a6ddf2aa5cfa60836414756529e0)
   before scoring. See [design](PLAN.md) and [search and cutoffs](RULES.md).
2. [First failure](https://github.com/eugeneasib/whales2human/commit/3d78e9350b0fbadfa20752b437f5522377c01c3f),
   then [common gain](https://github.com/eugeneasib/whales2human/commit/307c233b2ea41190c3b45de16e4dd2b1f1378f70)
   on fresh blocks under [ADAPT.md](ADAPT.md).
3. [Second failure](https://github.com/eugeneasib/whales2human/commit/386c27e8d88ef557a276945fe32ec65e00455855),
   then [per-pulse gain](https://github.com/eugeneasib/whales2human/commit/4fa29552d8d4a3536d6a45ae838ba545a109fd41)
   on another fresh set under [LOCAL.md](LOCAL.md). Stop after this comparison.
   The counterexample analysis and descriptive uncertainty estimates came after scoring.

The design uses a known, narrow simulator at 96 kHz, q=10, step, zero clock
shift, ±9 samples for path gates. Each five-second block gives four paired
conditions, copied or independent phase (C or I) and a displacement of
−8 or +8 samples. A and its first echo remain in the mixture. In an overlap,
B supplies a second train. In the matched double, another reflection replaces B.
Both give **identical samples at R0**. The reference search also uses the
two nearby channels for the direct fit. A distant receiver 10 m away can
test the delay of the extra component. Its evidence never revises the first fit.

[Detector](detector.py) calls first on the three reference channels, then
witness on one channel and that immutable first record. Modes False, True
and 'slot' use nominal, common and local echo gain respectively. The
detector estimates scale internally per channel. The fixture leaves the
mixture unscaled after injection. The nominal pulse schedule guides the
search. Each position still needs a measured direct and residual peak at
both stages, with B lag 43–79 samples. Eight supported positions give a
complete train, six or seven give partial. Common timing and template fits
make the decisions dependent. Support is a local statistic, not proof of origin.

One batch has 36 blocks, 12 each in X/Y/Z. Each has 144 overlaps, 144
doubles, 144 witness deletions and 144 reference deletions, plus 36 bare
and 36 first-echo-only records. The nine batches total 324 distinct synthetic
backgrounds, 5,832 views. Paired versions reuse the same inputs. There are
9,720 model evaluations, zero exclusions and zero independent encounters.

## Four predictions and what survived

The primary coloured batch and white replication passed all four checks,
including each omission. Each condition recovered 36/36, or 24/24 with
any group removed. Below, the final challenge uses new blocks with a
different echo strength at each pulse and the local estimate.

| Comparison | Coloured, nominal | Final drift | Reading |
| --- | ---: | ---: | --- |
| H1. Aligned references without → with local echo subtraction | 26 → 144 | 62 → 138 | On echo-only blocks false complete references fell from 36 to 0 and 23 to 0 respectively, out of 36. |
| H2. False completions after reference deletion, six → eight required | 144 → 0 | 142 → 1 | Improved, failed the zero limit. |
| H3. False B claims on doubles, accepting the full reference → requiring distant support | 144 → 0 | 138 → 0 | On final drift 18 explicit rejections and 126 abstentions. |
| H4. False completions after witness deletion, six → eight required | 144 → 0 | 138 → 0 | On final drift 138 complete calls became incomplete and none reversed. |

Each row uses 144 opportunities. H1 holds the fitted search fixed and
ablates only subtraction at the local measurement. The six-slot rule is
a constructed comparison illustrating the cost of inferring the rest of
a rhythm. H3's reference-only shortcut deliberately overinterprets a
component as B. Neither shortcut describes the custodian's code.
On white noise H1 rose from 25 to 144, with the same controls as coloured.
The final H3 safety result comes with a cost. A common fit explicitly
rejected 100 of the same 144 doubles. A safe abstention does not identify
a reflection.

## Failures, paired results and omissions

The four cell counts are in order C−8, C+8, I−8, I+8, each out of 36.
All missed positives were undecided or partial. No positive rejection or
misaligned complete train occurred. The last two columns count false
completions per 144 deletions. No version made a B claim on doubles, an
unsafe claim on bare records or a B claim on first-echo-only records.

| Batch | Fit | Correct by cell | Correct | Partial / other undecided | Reference | Witness |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| white | nominal | 36,36,36,36 | 144 | 0 / 0 | 0 | 0 |
| colour | nominal | 36,36,36,36 | 144 | 0 / 0 | 0 | 0 |
| stress ×1.6 | nominal | 6,9,24,22 | 61 | 20 / 63 | 69 | 2 |
| fixed | nominal and common, each | 36,36,36,36 | 144 | 0 / 0 | 0 | 0 |
| vary | nominal | 28,28,31,29 | 116 | 12 / 16 | 11 | 0 |
| vary | common | 31,30,33,35 | 129 | 0 / 15 | 0 | 0 |
| drift | nominal | 22,19,28,27 | 96 | 42 / 6 | 20 | 1 |
| drift | common | 27,24,27,30 | 108 | 28 / 8 | 23 | 0 |
| fixed2 | common and local, each | 36,36,36,36 | 144 | 0 / 0 | 0 | 0 |
| vary2 | common and local, each | 32,29,35,35 | 131 | 0 / 13 | 0 | 0 |
| drift2 | common | 27,28,32,29 | 116 | 22 / 6 | 40 | 1 |
| drift2 | local | 34,32,36,36 | 138 | 0 / 6 | 1 | 0 |

* **Stronger echo.** H1 lost 19 aligned references and gained three
  (77 → 61). The erased position itself still passed 99 reference and
  four witness times, including incomplete trains. H2 and H4 broke the
  zero limit. H3 kept zero false claims but missed the recovery floor.
* **Common gain.** For a random constant gain per array, 13 gains and
  zero losses, +9.03 percentage points (block SE 3.47). Excluding X/Y/Z
  gave leads of 10/4/12 out of 96. Despite this, C+8 missed the 20/24
  minimum with Y out (19). With slot drift the 24 gains and 12 losses
  accompanied three more false reference completions overall.
* **Local gain.** In drift2 the 22 gains and zero losses were spread over
  14 improved, 22 tied and zero worse blocks. Difference +15.28 points
  (block SE 3.89). Excluding X/Y/Z gave 94/90/92 recoveries against
  78/79/75 of 96. The single false reference completion persisted with
  X or Z out. In vary2 C+8 missed twice, 18/24 with X out and 19/24
  with Z out. No average can rescue the minimum of 29/36 per cell,
  20/24 per omission, at most one wrong positive per cell and zero
  unsafe controls. SE is the sample SD of 36 paired block differences
  in four-cell recovery fraction divided by six. It describes these
  simulations only. Zero observed errors cannot guarantee zero risk.

**One reproducible failure.** In drift2, block 23, C−8, delete the eighth
B pulse on the near array alone. The estimated echo multiplier was 2.350
for a true 1.756. The residual projection scored 17.654 against a 14.898
threshold. The intact distant pulse matched at lag 52. All eight positions
passed. [Independent least squares](counterexample.py) reconstructs the
erased interval without B and confirms that maximum. No cutoff changed.

## Reproduce

Use Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 as tested on Linux.
Use a clean checkout of this study. From this directory one can audit
the saved synthetic rows without regenerating waveforms. The generator
and margin check use only three MIT project files by @eugeneasib at
[d523b2b](https://github.com/eugeneasib/whales2human/tree/d523b2bfc39750ed60c58aa3e068e1de2e24f587/experiments).
Their SHA-256 values are enforced in [run.py](run.py). Do not use private
inputs. Leave assertions enabled.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest -v test_detector
python3 -B verify.py trials.csv
python3 -B audit.py
sha256sum -c SHA256SUMS

pilot=$(mktemp -d)
git -C "$pilot" init -q
git -C "$pilot" remote add origin https://github.com/eugeneasib/whales2human.git
git -C "$pilot" config remote.origin.promisor true
git -C "$pilot" fetch -q --depth=1 --filter=blob:none origin d523b2bfc39750ed60c58aa3e068e1de2e24f587
git -C "$pilot" checkout FETCH_HEAD -- experiments/echo-blind-pilot/synthetic.py \
  experiments/joint-blind/inject.py experiments/joint-blind/recount.py
p="$pilot/experiments"
python3 -B counterexample.py "$p"
python3 -B check_gain.py "$p"

# Full replay. Use temporary outputs so published rows remain intact.
for mode in original baseline adaptive common slot
do
  target="$mode.csv"
  if [ "$mode" = original ]; then target=trials.csv; fi
  python3 -B run.py "$p" --mode "$mode" --jobs 4 > "$pilot/$mode.csv"
  cmp "$target" "$pilot/$mode.csv"
done
sha256sum -c SHA256SUMS
```

Expect five unit tests, 1,080 SQL score rows, the numerical counterexample,
silent comparisons and matching hashes. All five run files matched byte
for byte on repeat. The tests include independent least squares across
74 lags per position, projection, empty arrays, rejection, partial calls,
cutoffs and the ±24-sample grading edge. [verify.py](verify.py) rebuilds
the scores from calls, masks and centre errors. [check_gain.py](check_gain.py)
also cross-checks matched margins through d523b2b's recount.py for the
13 applicable panel/cell combinations per batch. This reuses its arithmetic
only. [audit.py](audit.py) independently groups in SQLite and checks all
528 paired change rows across the two comparisons. These are implementation
checks by the same contributor. They cannot detect every shared model error.

* Raw synthetic decisions are in [trials](trials.csv), [baseline](baseline.csv),
  [adaptive](adaptive.csv), [common](common.csv) and [slot](slot.csv).
  Positions are in time order in mask, 1 means supported. Centre errors
  are worst absolute deviations in samples, −1 when inapplicable.
* [Initial counts](scores.csv), [gain counts](gain_scores.csv) and
  [local counts](local_scores.csv) give C/W/M/A, partial calls, erased-slot
  support and absolute gates by cell with each omission. C is aligned
  completion on positives or safe explicit rejection on controls. W is
  rejection on positives or an unsafe decision on controls. M is misplaced
  completion. A covers everything else including safe partial answers.
* [First contrasts](pairs.csv), [gain contrasts](gain_pairs.csv) and
  [local contrasts](local_pairs.csv) compare the tested rule on the left
  with its ablation on the right. Deletion transitions put ordinary first.
  [Gain changes](gain_delta.csv) put common before nominal and
  [local changes](local_delta.csv) put local before common. Positive metric
  C is better high, control W is better low. Omit '-' retains all blocks.

No demonstrated transfer to different pulse spacing, geometry, clocks,
arbitrary propagation, biological transients or field recordings. No
deployment recommendation. The next question is whether a separately
withheld near-channel measurement can rule out the false residual.
