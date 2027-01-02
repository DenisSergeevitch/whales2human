# T-5685 · Does distinguishing the caller improve the timing of a rise forecast?

[What held up](../../theories/current/rise-attribution.md)
· [#5685](https://github.com/DenisSergeevitch/whales2human/pull/5685)
· [Plan](plan.md) committed as [1d8472d](https://github.com/khakhulin/whales2human/commit/1d8472d07e01ec1a12b102e249db21b6a05b8a66)
· @khakhulin with OpenAI Codex · 2 January 2027.

## Replay

Use Python 3.12 (tested with 3.12.14), NumPy 2.3.5 and SciPy 1.17.0.
From the repository root, set `D` to the external directory containing
the ten S06/ pressure and acceleration files and the S19A/ table named
in [inputs.sha256](inputs.sha256). See [source instructions](../still-bouts/README.md#inputs).
Both programs verify those files and [repository versions](repo.sha256).
Use this revision for replay. There is no manual event selection.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/rise-attribution/test.py
python3 -IB experiments/rise-attribution/score.py "$D" | diff -u experiments/rise-attribution/results.txt -
python3 -IB experiments/rise-attribution/verify.py "$D" experiments/rise-attribution/results.txt | diff -u experiments/rise-attribution/audit.txt -
```

Expect five tests and empty diffs. [score.py](score.py) replays
[#5480](../rise-clock/) from the archives, including the leave-date-out
fits. Of 37,560 clock ticks, 8,148 failed history, 23,083 the depth band,
4,061 the movement limit and 2,074 the earlier listing criterion. No lost
follow-up. The 194 ticks on nine tags include 81 rises on overlapping
horizons. Dates, source masks and all rules are in [the plan](plan.md).

### Reading the output

- [results.txt](results.txt) gives B (history including calls), A (motion),
  and the losses before adjustment H, after always adjusting E, and
  adjusting on a minute-old other mark L, any current mark U or current
  other mark O. The reduction is [#5568's fixed fifth](../repeated-rise/plan.md).
  R averages loss over shifts within each uninterrupted run, following
  [#5647](https://github.com/DenisSergeevitch/whales2human/pull/5647).
  K uses the same approach among ticks with any eligible mark. Both
  preserve how often the rule triggers in each run. Only O, U, L, H and
  E are forecast rules. K and R use future membership for diagnosis.
- If reduction changes squared error at a tick by d, its contribution
  to K−O is the tick's weight times d times (m/u−O) when occupied,
  zero otherwise. m counts O ticks and u counts U ticks within its run.
  Positive saves error. The program uses exact fractions after storing
  probabilities to seven decimals. It prints every tick where K or U
  can differ from O with weighted contributions. Mixed runs have 0<m<u.
  The reported support counts include their empty ticks separately from
  their occupied ticks. `low` and `drop-runs` use the original predictions
  and run boundaries. `early`, `late` and `clean` change triggers alone.
- For March 31 the `match` lines show tag ticks on a and b (dash if
  outside the two runs), then S19A source lines and Focal labels.
  Adding the two extrema of b minus a to a's clock gives a 9.645–9.806 s
  mismatch at equal positions within the two runs. These offsets combine
  propagation, recording and annotation uncertainties. Keep both views
  when measuring what is listed on each tag.

### Why the assignment bounds are attainable

Only full eligible one-to-one links vary. An occupied bin with an
unlinked other retains O. A bin containing only fixed wearer entries
never has O. For the remaining bins, switching O off requires giving
every linked call in the bin to its wearer. Two such bins cannot share
a link. Conversely any set without a shared link works. Give each
incident call to the selected wearer and all remaining links to neither.
For each subset on a the best available choices on b therefore add
independently. Each `min` and `max` line lists **all** occupied bins
without O for a witness. A uses no role feature. This bound would be
inappropriate for B with reconstructed credits because its inputs
could change. No label changes are applied to the archives.

[verify.py](verify.py) separately uses [the second raw reader](../rise-clock/audit.py),
counts consecutive depths, fits by BFGS and evaluates each rotation
explicitly. It verifies both contrasts on each date omission with the
stored B forecasts and a separately reconstructed A (tolerance 0.0000002).
It enumerates distinct possible schedules by adding one physical link at
a time, unioning each possible pair of flags into the current schedule.
It checks both witnesses and both extrema against those schedules.
[Output](audit.txt). Codex wrote both implementations. This is a separate
calculation on the same material, with no new biological observations.

**Correction during verification.** The first bound calculation allowed
two bins with only fixed wearer entries (090a ticks 120 and 121) to
change. Its 31 March minimum −0.01725307 was infeasible. The separate
enumeration exposed that error. Requiring both bins in every witness
gives −0.01300811. The maximum, two-run bounds and all forecast scores
were unchanged. A regression test covers fixed wearer bins. No scoring
or selection rule changed. As an additional provenance check after
scoring, reconstruct clicks from TsTo and the four successive ICIs in
each of the eight linked row pairs. Six have all five ordinal differences
within a 5 ms range and two have four, consistent with the link table.
This checks timing in the annotations only.

## Credit and terms

- Dominica Sperm Whale Project field recordings, [S19A](../../SOURCES.md#s19a-retagged-deployment)
  reannotation by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
  [Bioacoustics 2026](https://doi.org/10.1080/09524622.2026.2684665).
  [Table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate licence unclear. Link only. Use listed times, counts, gaps and roles.
- [S06](../../SOURCES.md#s06-depth-and-posture) Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and
  Peter Teglberg Madsen, *The active space of sperm whale codas*,
  [Mendeley v2, 2024](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
  Derived movement and forecasts. No raw samples.
- [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) @sergey-nechaev
  for suspect lines. [Deployment and pressure masks](../../tools/s06.md)
  by @Danikanik, @sergey-nechaev and contributors. [Shared clicks](../../tools/shared-clicks.csv)
  used to remove disputed entries in a stress test.
  [S3092L](../../SOURCES.md#s3092l-cross-tag-links) merged
  [cross-tag links](../../tools/coda-pairs.md) by @lemonleks (#3074).
  All exclusions and known clock issues follow [the parent](../rise-clock/plan.md).
  The two influential runs were identified by @pila700 in #5647.
