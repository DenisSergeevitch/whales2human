# T-4097 · How many roles should we verify?

[Article](../../theories/current/role-audit.md) · [Plan](plan.md) ·
[Proof](bounds.md) · [Results](expected.json) ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4097)

The **51** minimum is for free choice and zero sampling risk in the
worst case. Assume exact answers, fixed training, complete starts and
at most two wrong roles among 399. The separate [timing screen](#sensitivity-to-new-w-conflicts)
limits the allowed errors further.

Start in the repository root. No script downloads data. No other PR
checkout is required.

## Check the finite claim without recordings

For the 49/51 result, run just this command with Python 3.12 and its
standard library. [check.py](check.py) uses [graph.py](graph.py),
[graph.json](graph.json) and [proof.json](proof.json), then compares
with [expected.json](expected.json). This takes the graph as given.

~~~sh
python3 -ISB experiments/role-audit/check.py
~~~

Each entry in `risk32_min5_min0` gives
the optimum risk at 32, minimum budget at 5% and minimum at zero.
Expect `37/102, 49, 51` for free choice and `11/15, 80, 80` with both
constraints. `risk_by_cap` runs from 0 through 51 checks. See
[how the lower and upper bounds meet](bounds.md).
[graph.json](graph.json) contains the incidence of minimal failing
sets. [proof.json](proof.json) supplies the lists and block witnesses.
No search solver, training data or audio enters the checker. Numerical
optimization helped find witnesses. A failure to find one by that
method would not prove impossibility.

## Inputs

Use original releases in an external data folder `DATA`. Preserve
the names in [inputs.sha256](inputs.sha256). Retrieve the files under
the original providers' terms. The [source ledger](../../SOURCES.md)
records licence uncertainties. We provide only our code, mathematical
witnesses and derived summaries. The article licences do not establish
permission to redistribute the source files.

- [S19A](../../SOURCES.md#s19a-retagged-deployment). Place
  [the retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  in `S19A/`. The Dominica Sperm Whale Project (DSWP) recorded the
  animals. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
  released the annotations. Fit on 13 previously seen dates.
- [S04](../../SOURCES.md#s04-may-recordings). Place the 17 named
  [workbooks](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
  and matching [FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
  in `S04/`. DSWP and Project CETI field data. Guy Gubnitsky, Yaly
  Mevorach, Shane Gero, David F. Gruber and Roee Diamant supplied the
  detector and annotations. The [plan](plan.md#reconstruct-the-observations)
  lists clips, exclusions and coverage. In the main replay sound files
  supply lengths, no source identification.
- **Insertion extension only.** Add two pairs, sw140b clip 27 and
  sw143a clip 8, to `S04/` and Sharma et al.'s
  [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
  to `S01/`. These [five files](extra.sha256) support the existing
  candidate search. [S01](../../SOURCES.md#s01-dominica-dialogues)
  overlaps the training recordings. No extra test date. Respect
  [known faults](../../tools/known-faults.md) and the
  [encounter register](../../tools/encounter-register.md).

## Rebuild the graph from source

Tested on macOS arm64 with Python 3.12.14, NumPy 2.3.5, xlrd 2.0.2,
soundfile 0.13.1 and libsndfile 1.2.2. Set `DATA` as above. Set
`OUT`, `STRESS` and `BLIND` to **different new directories** under
existing writable parents, outside the checkout and the input folders.
Keep their contents private.

~~~sh
python3 -IB -m unittest discover -s experiments/role-audit -p 'test_*.py'
python3 -IB experiments/role-audit/replay.py --data "$DATA" --out "$OUT"
~~~

Expect `79801 role assignments. All requested results match.` The
replay checks source hashes before and after, reads S04 with xlrd
and @prokopchukalexan's [second reader](../s04_biff.py) from
[#1132](https://github.com/DenisSergeevitch/whales2human/pull/1132), refits the two
models and compares the reconstructed incidence and every requested
result with the shipped files. It writes `results.json` and local
intermediates. Without `--insertions` the expected `insertions`
section is omitted.

| Step | What to check |
|---|---|
| [Selection and fits](score.py) | Of 3,016 training series, 1,148 W, 829 issues, 780 covered, 305 positive. |
| [May selection](stream.py) | 259 and 140 series, 131 and 97 W, 96 and 43 issues. On 20 May skip 31 without recent C, one later W, two late and one with too few clicks. On 23 May skip 53 without recent C and one late. |
| [Edited streams](stream.py) | Re-evaluate 7,754 file and local edit combinations. Add file margins only after jointly scoring both changes in the same file. All 399 singles and 79,401 pairs plus the original. |
| [Truth table](graph.py) | 4,582 failures by last mark, 3,782 by file end, 4,923 in the union. Rebuild all 1,107 minimal threats. |
| [Controls](stress.py) | A single change in a previously unscored clip creates four windows. [#3814](../return-horizon/may.py#L197-L218) already tested this clip. The third-error stress finds three additional disjoint triples. Omit a training date separately. |

## Sensitivity to new W conflicts

The [post-review check](plan.md#28-december--checks-in-response-to-review)
keeps fixed training, complete starts, exact answers and the two-error
cap. It prices **zero sampling risk with free choice only**. Use the
standard library to check the [anonymous restricted graph](screen.json).

~~~sh
python3 -ISB experiments/role-audit/sensitivity.py
~~~

Expect ten mandatory checks plus 25 more, or **35**. After taking all
harmful singles, each remaining harmful pair needs at least one endpoint.
[The recursion](sensitivity.py) tries taking a vertex or taking all its
neighbours. Every cover satisfies at least one of these conditions.
For a leaf, choosing its neighbour can only improve coverage at the
same or smaller cost. The empty graph costs zero.

To reconstruct the graph, use the 35 inputs and Python environment above.
With a separate [T-3814 replay](../return-horizon/README.md) under
`HORIZON`, the optional second command also checks the exact match of all
ten last-mark targets by clip and worksheet row across all 399 entries.
Keep that file private.

~~~sh
python3 -IB experiments/role-audit/sensitivity.py --data "$DATA"
python3 -IB experiments/role-audit/sensitivity.py --data "$DATA" --priority "$HORIZON/private/priority-private.csv"
~~~

Apply both edits before testing each newly assigned W against all other
W series in the same clip. Exclude starts at most one second apart or
strictly overlapping click spans. Leave pre-existing W pairs alone.
One edit can remove a conflict caused by the other. Restrict the
assignments **before** extracting the minimal failures. Of 79,801
assignments, 47,367 survive this timing screen.

| Coverage | Failures | Mandatory singles | Further pairs | Minimum checks |
|---|---:|---:|---:|---:|
| Last mark | 2,813 | 9 | 344 | 34 |
| File end | 2,616 | 9 | 191 | 28 |
| Both | 3,075 | 10 | 341 | 35 |

This check measures sensitivity to a rule about timing. It cannot
establish which assignments are biologically possible. The original
[blind panel](#blind-review) still uses the unrestricted graph.

## Independent numerical checks

Using R 4.6.2 with base packages, run after either data replay, giving its
private subdirectory. R uses the exported training matrix and reconstructed
window records, fits with IRLS, adds the file contributions differently
and verifies the identity of every failing assignment. This is a check of
fitting and arithmetic on the supplied windows.

~~~sh
Rscript --vanilla experiments/role-audit/verify.R "$OUT/private"
~~~

Expect 5,960 probabilities, 79,801 assignments and 4,923 failures.
The largest discrepancy before rounding was below 5 × 10⁻⁹. In
the separate C++ reconstruction below the zero-insertion scores
must match Python for every local edit and both coverage rules.

## Missing-start sensitivity

Optional. Also requires SciPy 1.16.3, a C++17 compiler with `__int128`
as `c++` (tested with Apple clang 17) and permission to create local
symlinks. It repeats [#2015](../early-arrival/pool.py) and
[#1647](../missed-codas/find.py) using [seven pinned files](readers.sha256).
The search covers 19 clips. Only 16 candidates in the 17 retained files
enter the stress. The second judge marked nine of these `y`. Their
status is not ground truth.

~~~sh
python3 -IB experiments/role-audit/replay.py --data "$DATA" --out "$STRESS" --insertions
~~~

[The scan](insertions.cpp) reorders the entire file at each setting.
[Cross-checks](insertions.py) cover 8,148 cached feature vectors,
all 15,508 no-insertion scores and the configuration count per edit.
The largest stress visits 7,686,926 **local** streams. Additivity of
the integer margin avoids materializing the Cartesian product across
17 files. In each cell below the first number allows 5% risk and the
second allows none. Original role queries only, no quota or forced list.

| Candidates | Last mark | File end | Both |
|---|---:|---:|---:|
| None | 48 / 50 | 39 / 41 | 49 / 51 |
| Nine at original times | 100 / 105 | 81 / 85 | 102 / 107 |
| Nine, including shifts | 101 / 106 | 83 / 87 | 104 / 109 |
| All sixteen, including shifts | 154 / 162 | 130 / 137 | 158 / 166 |

[The bracket checker](brackets.py) reads [compact witnesses](brackets.json)
and checks the attainable risk at each first number and one fewer.
The 12 scenarios share the same data and are not independent samples.

## Blind review

Only for authorized local review of the original recordings. Choose 51
for the essential list or 80 for the same core padded to equal groups.
This covers the **no-insertion, at-most-two-error** question. Do not use
the panel to establish that those assumptions hold.

~~~sh
python3 -IB experiments/role-audit/replay.py --data "$DATA" --out "$BLIND" --panel 80
~~~

[The generator](panel.py) selects the verified `balanced` cover and,
for 80, draws remaining controls uniformly within original groups.
The order is randomized. The reviewer sees only `review/` with
numbered six-second excerpts, click frames from zero at 60 kHz and
a blank form. Keep `private/key.csv` separate until answers are final.
Record W, other, mixed/echo or unresolved. If the sound cannot support
attribution, abstain. Do not guess. The same voice or overlapping
excerpts could be recognizable. Controls aid blinding and do not
estimate prevalence. Never upload recordings, keys or filled forms.

## Optional formal check

Point `LEAN_BIN` at the bin directory of Lean 4.33.1, revision
819816b2e0a3bf405af45ae5c7af2491d8f5bee6. Only Std is used.

~~~sh
python3 -ISB experiments/role-audit/verify_lean.py "$LEAN_BIN" --fresh
~~~

[Two theorem signatures](CheckRoleAudit.lean) cover the conditional
averaging and cutoff steps [described here](bounds.md#lower-bounds-for-all-lists).
The script checks them against
[the proof](RoleAudit.lean), with the standard axioms `propext`,
`Classical.choice` and `Quot.sound`. The script runs leanchecker and
rejects a stronger assumption or altered transcript. The conditional
proof does not establish any biological input.

## Regression checks

Regression tests cover the case where a day has no windows under
either coverage rule. An empty day fails even with a zero total
margin. A nonempty day at exactly 0.005 passes. All 79,801 actual
assignments retain coverage.

The initial generator consumed its iterator after the empty edit.
The case count rejected that run. A regression test now uses
one-shot iterators. The [public plan](plan.md) and [follow-up](bounds.md)
separate prior results, subsequent checks and assumptions.
