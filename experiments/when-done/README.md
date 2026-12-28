# Replay T-3475 · When is a coda over?

[Report](../../theories/failed/when-done.md) · [Plan](plan.md) · [Ending estimates](endings.md) · [Missing-call test](missing.md) · [Filter comparison](overlap-plan.md)

Owner @astandrik with OpenAI Codex. Codex proposed the tests, wrote the code, proofs and text, ran the replays and built separate calculations. The checks were done by the same agent. No human sound review or new fieldwork. The first public [plan commit](https://github.com/astandrik/whales2human/blob/28135af92da4f8fdf3a8f8128e7461cfcbe5d2fd/experiments/when-done/plan.md) records work already explored locally. The [additional comparison](https://github.com/astandrik/whales2human/blob/e9eab09b797c4ed24b2124280c1dd15e30f111b1/experiments/when-done/overlap-plan.md) came before running the matched filters.

### Read the public numbers

From the repository root, using Python 3.12 and the standard library.

```sh
python3 -ISB experiments/when-done/summary.py
```

This checks the decision arithmetic in [expected.json](expected.json), **without reconstructing the observations**. Expect 129 and 105 conditional returns with log gains +0.015694392 and +0.001869314. On the 2,648 and 2,108 fixed ticks, expect Brier gains +0.000108150 and −0.000035625 against the full #2015 model. A marked return is not required for entry on the fixed clock.

In the receipt, dates run 20 then 23 May. For `all` and `omit` (2 March 2015 excluded), each row contains number of returns, mean baseline and full log scores, gain, shifted gain and number of individual losses. `hard` uses 250 ms, `pooled` uses the waiting time alone and `count` adds rank. Under `catalogues` the columns are rows, dates, rank loss, fitted age loss, hard loss, age-only minimum, available rank reduction, mismatch, day wins and pooled range omitting one date. A null denotes an inapplicable multiple-day comparison. [filters.json](filters.json) keeps the later comparison separate.

### Rebuild the forecasts from the original tables

The new model does not require a checkout of an unmerged PR. Use a full Git clone with the older commits below. Set `D` to the absolute path of a directory outside the checkout. [INPUTS.sha256](INPUTS.sha256) lists exact filenames under `data/`. **D is that data directory**, not its parent. Obtain originals from the links below. The default command needs 33 files and checks all their hashes before scoring. It also reads 23 pinned project files, including the old readers. Install the four packages in a separate virtual environment. The checks were run on Python 3.12.14, libsndfile 1.2.2 on macOS arm64.

```sh
RUN=$(mktemp -d)
python3.12 -m venv "$RUN/env"
PY="$RUN/env/bin/python"
"$PY" -m pip install numpy==2.3.5 scipy==1.16.3 xlrd==2.0.2 soundfile==0.13.1
"$PY" -IB -m unittest discover -s experiments/when-done -p 'test_*.py'
"$PY" -IB experiments/when-done/replay.py --inputs "$D" --out "$RUN/labels"
"$PY" -IB experiments/when-done/alignment.py --inputs "$D" --fit "$RUN/labels/transfer.json"
```

Use fresh outputs **outside** the checkout and data. Do not use Python optimization flags. The runner creates its own temporary input tree, verifies the earlier programs as Git blobs and keeps local tables and fitted parameters out of the repository. Read [pins.json](pins.json) and inspect the pinned code before running it. No network is needed during replay. For an exported archive of this PR, add `--repo /path/to/git-clone` pointing to a separate trusted repository with the Git objects.

- [S01](../../SOURCES.md#s01-dominica-dialogues) · [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv), Sharma and colleagues, Project CETI and the Dominica Sperm Whale Project. Date lookup and, in the full replay, the existing rhythm dictionary.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) · [retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), Assayag, Gero, Paradise and Diamant. Keep S01 and S19A together. [S1821W](../../SOURCES.md#s1821w-wear-estimates) · copy [deployments.csv](../behaviour-labels/deployments.csv) by @yesetsissenov to `$D/deployments.csv` for the tick limits.
- [S04](../../SOURCES.md#s04-may-recordings) · 30 original [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) from Gubnitsky and colleagues, DSWP, CETI and the Haifa team. Use the original binary XLS files. Keep the extra views for duplicate checks.

This path replays both original #2015 controls. It fits the rank and wait rules without using the full duration of a test coda. All model fitting uses older dates. The 14 dates for the ranking supply 1,002 waits and 959 returns. The tick model uses 26,211 earlier ticks with 1,017 positive labels on 13 of those dates. The [plan](plan.md) specifies the different recording sets. The ranking on S04 retains 244 waits with 234 returns, after 17 duplicate flags, 12 waits without follow-up and one overlapping start removed from the candidate waits.

[The second tick calculation](tick_check.py) reads CSV and XLS independently of the #2015 event loader, scans the grid directly and fits by reweighted least squares. It checks 40 mean Brier and log contrasts across the two days, both definitions of B's expected repeat and five rivals, within 10⁻⁹. It shares the original wear table and, without audio, the published limits. With audio it checks the limits against frame counts. The [regression tests](test_when_done.py) cover both cutoff edges, rank pooling, changing risk sets, denominator coupling and output placement.

The last command is a [post hoc check](alignment-plan.md) on the common 17 clips. [alignment.py](alignment.py) matches the original sheet rows and checks both role and click times against the ranking reader. Expect [96 and 69 common target starts](alignment.json), of which 7 and 9 have at least one extra marked A click available to the ranking. Counting starts by onset with the alternative #949 reader gave the same results. During this check rounding an XLS value directly versus rounding its printed decimal moved one matching key by 10⁻¹² s. Matching on rows avoids that ambiguity. No change in the counts.

### Full replay including sound, extra archives and formal checks

The full run uses all 57 input files. It also needs three files from the [pinned branch of #3388](https://github.com/ormeilu/whales2human/tree/9937f32aaaa43fa83727065e10ed48d03ab8eb6b/experiments/pause-prefix), pinned at `9937f32aaaa43fa83727065e10ed48d03ab8eb6b`. Requiring that revision preserves @ormeilu's definition and output. Check that the following commits are available. Fetch the PR heads in a trusted clone if needed, without switching branches.

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git \
  refs/pull/465/head refs/pull/738/head refs/pull/929/head refs/pull/3388/head
for rev in e787e716ec0ac2df8e54620733324fe424c14dac \
  82356744f9dd2a83442171f62051976493ed624e b9d73c0ab9e337f28db918db73f612f02e9b163f \
  d1959e3a00f24e68be9ceb4f3b61f05c4da987f8 9937f32aaaa43fa83727065e10ed48d03ab8eb6b
do
  git cat-file -e "$rev^{commit}" || exit 1
done
```

The full path checks 32 pinned files. If an upstream head changes, use the listed revision and file hashes. The labels-only command does not need the last commit.

| Additional input | Source and selection |
|---|---|
| S04, 19 FLACs | [Original sound](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE), 60 kHz. Same 19 clips as the ranking. [#1647](../../theories/current/missing-codas.md) supplies the search, trained weights and [two sets of AI judgements](../missed-codas/answers.csv). These judgements are reused, not regenerated. |
| [S02](../../SOURCES.md#s02-pacific-codas), Pacific | Hersh and colleagues, [CSV v2](https://osf.io/download/9hwmj/?version=2). Of 24,237 rows, 36 had only a year, one had conflicting years and one a count mismatch. Of 24,199 valid rows, 24,064 have at least three clicks. Use ICI fields, not reported duration. |
| [S03](../../SOURCES.md#s03-galapagos-codas), Galápagos | Beguš, [CSV](https://osf.io/download/tgn2u/). Exclude one possible right truncation. Of 686 remaining, 684 have three or more clicks. Do not assume independence from other Galápagos work. |
| [S05](../../SOURCES.md#s05-birth-encounter), Dominica | Aluma and colleagues, [Haifa CSV](https://drive.google.com/file/d/15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn/view). Four invalid or empty gap sequences and four possible column truncations among 5,731. One encounter, 17 segments. |
| [S28V](../../SOURCES.md#s28v-caribbean-repertoires), Caribbean | Vachon and colleagues, [workbook](https://ndownloader.figshare.com/files/35056751). FULL, 2019–20. Exclude three invalid length/gap records among 6,181. CC BY 4.0. |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Mediterranean | Hersh and colleagues, [analysed CSV](https://osf.io/download/hvj6k/). Of 5,291 remove [33 second copies](https://github.com/sergey-nechaev/whales2human/blob/3dc8741d1156e2afa3e551c01db761d65c5b0955/experiments/mediterranean-repeats/README.md), then 409 rows outside the clean class and one invalid gap sequence. Preserve [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) on S782M-derived summaries. |

Data rights stay with the original teams. See the linked ledger entries for credit and terms. No assumed redistribution permission for recordings or rows. Do not publish temporary pulse lists, fitted weights, private joins or working directories.

Use Rscript 4.6.2 with base R and Lean 4.33.1 (commit `819816b2e0a3`, Std only). Set `LEAN_BIN` to the absolute directory with both lean and leanchecker. The checked full run used Python 3.13.18 with NumPy 2.4.6 for the three catalogue integrations. `--stats-python` selects this second interpreter. It defaults to the main interpreter if omitted.

```sh
RSCRIPT=$(command -v Rscript)
python3.13 -m venv "$RUN/stats"
"$RUN/stats/bin/python" -m pip install numpy==2.4.6
"$PY" -IB experiments/when-done/replay.py --full --inputs "$D" --out "$RUN/full" \
  --stats-python "$RUN/stats/bin/python" --rscript "$RSCRIPT" --lean-bin "$LEAN_BIN"
"$PY" -IB experiments/when-done/filter_check.py "$D" --rscript "$RSCRIPT"
```

The last command is a separate, later check of the matched filters. It reads only the six files needed for the training rows and three comparison catalogues. It also runs a second integration on the same selections. The [entry screen](overlap-plan.md) specifies the timing tolerances and why we start at click nine for the rapid subset.

### What to inspect

- [End model](endpoint.py), [catalogue transfer](archives.py) and [previous-day test](local_lengths.py). The R replays independently integrate the same prepared intervals. Verify 250 quantities and 1,096 day-specific values.
- [Return model](transfer.py), [independent refit](independent.py), [deletions](stability.py), [boundary removal](stream.py) and [fifth-click rival](challenge.py). The second reader shares inputs with the first. It checks 36 ranking scores within 10⁻⁷. The refit with no A row boundaries is still conditional on previous assignment of A clicks.
- [Fixed clock](fixed_clock.py) and [direct recount](tick_check.py). The runner checks the original [#2015 reference values](../early-arrival/expected.json) through its own published program. The five new contrasts use the full earlier model as one rival. The earlier study instead asked whether the presence of a recent A without three available clicks helped beyond B history and an indicator that three clicks were available.
- [Missing-call calculation](missing.md). A full run must reconstruct 54 candidates on the 19 clips, five on 23 May, agree on the changing denominators, and reproduce the between-grid counterexample. No tags are held out as new evidence.
- [Lean verification](verify_lean.py) checks four contracts, replays both modules and rejects an extra hypothesis. The listed dependencies are `propext`, `Classical.choice` and `Quot.sound`. This checks the [loss argument](endings.md), not the experimental inputs.

The full command compares the aggregate receipt only after scoring. Counts and decisions must match exactly. The numerical comparison uses absolute and relative tolerances of 10⁻⁹. All variants write their larger diagnostics outside the checkout. An independent computation by the same agent is a software check. These are not independent tests on new whales.

**Replay receipt, 26 December.** A clean archive of the [analysis code](https://github.com/astandrik/whales2human/tree/f15036c0ae9a86c817cb0ebc9e9caadda2ebed74/experiments/when-done) reproduced the full aggregate receipt byte for byte, as well as 28 prior local result files and the separate fifth-click comparison. The independently enumerated fixed-tick gains agreed within 4.38 × 10⁻¹⁴. Two implementations of the return ranking agreed within 9.24 × 10⁻⁹ on 36 scores. The later filter comparison matched 18 R estimates within 3.31 × 10⁻¹² ms. Those programs share the selected rows. None of the counts are independent field replications.
