# Early and late returns

[Result](../../theories/failed/listener-shift.md) · [Frozen plan](plan.md)
· [Decision record and review checks](notes.md). @ormeilu with Codex,
23 December 2026. Kimi, ZCode and Antigravity checked source leads.
The recorder views overlap previous work. No new encounter is claimed.

## Replay

From the repository root, with external directories in ROOT and NORWAY,
use Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2 and rdata
1.1.0. Use the original unmodified files. No R code is executed.

```sh
python3 -IB experiments/listener-shift/run.py "$ROOT" "$NORWAY" inventory
python3 -IB experiments/listener-shift/run.py "$ROOT" "$NORWAY" score
python3 -IB experiments/listener-shift/check.py "$ROOT"
python3 -IB experiments/listener-shift/test_shift.py "$ROOT"
python3 -IB experiments/listener-shift/review.py "$ROOT"
```

* ROOT/retag.csv from [S19A](../../SOURCES.md#s19a-retagged-deployment),
  Assayag, Gero, Paradise and Diamant (2026), DSWP recordings, commit
  aab40e2, [digest](../inputs.sha256). Separate terms unclear, link only.
  ROOT/S06 holds the ten original prh10.mat files for the tags in the
  [plan](plan.md) from Jacobs and colleagues, [S06 v2](../../SOURCES.md#s06-depth-and-posture)
  (2024, CC BY 4.0). [Links and hashes](../lead-runs/motion.tsv).
  The earlier and later windows come from the same clock on each tag.
* NORWAY/Manuscript_mtab_etab.Rd from Isojunno and the 3S field teams,
  [S148M](../../SOURCES.md#s148m-norwegian-minute-records), CC BY 4.0,
  and NORWAY/Supplementary_data.Rdata from Wensveen et al. and the
  3S-2019-OPS crews, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  study repository 0a36e4c, separate data terms unclear. Hashes in
  [run.py](run.py) match [T-368](../buzz-direction/score.py).
  Only inventory needs these two files.
* [S-MAU-APP](../../SOURCES.md#s-mau-app-adult-codas-and-approaches-in-mauritius)
  credits Viethen, Giraudet and the Mauritius field and film teams.
  Recount the project's derived [witness inventory](../adult-contact-r04/episode-evidence.tsv).
  Original media remain external. The diary coding was manual.

Expect development MSE 110.514582 → 112.197016 and later 58.100395 →
58.582131. Inventory prints per-tag exclusions, H2–H4 counts below,
and seeded synthetic checks. [check.py](check.py) uses the other
[T-642 parser](../expected_turn_check.py), quaternion increments, a
Fourier transform and augmented least squares. The same agent wrote
both new implementations. They share inputs and the 114b repair.
[test_shift.py](test_shift.py) compares primary predictors and outcomes
row by row and errors by panel. Without ROOT it runs synthetic tests
only. Source assignment and sensor validity were not independently
reannotated. No original data are included.

The [review checks](review.py) reuse the scorer. Expect 131 returns
within 100 ms of the projected start and 318 + 54 retained under the
all-click reading. For first returns compare the lines first-preband,
first-placebo and first-decoy in the original score output.
The primary forecast lacked support. Detection at the planned k = 0.5
was 67.7% against the required 80%, so the test was underpowered.

## Coverage

Three questions screened before asking for new behavioral scores.
An unmeasured outcome is not a negative observation.

**Which whale approaches?** For [T-1080](../../theories/current/adult-coda-approach.md)
the 13 recorded contexts on 11 dates all have NA for coda end to
movement onset. No row supplies this required linkage, let alone two
recipients with earlier profiles and continuous video. This recount
covers the published subset concerning Caroline and Delphine. The
19 May 2023 figure has no synchronized approach onset. The separate
[2017–19 films](../../SOURCES.md#s147m-mauritius) are described in
publications. [T-1711](../../theories/current/next-approach.md) records
the existing requests. Its group approach test would need additional
speaker and recipient identities and prior-day profiles for our test.
A coded approach that starts before the sound cannot count as a new one.

**Does a change of caregiver depend on call order?** Rolling sequences
of eight calls by the same external label yielded the following counts.
The second row includes the first and duplicate recording views.

| Screen | Decreases | Ties | Increases | Dates with both directions on one tag |
| --- | ---: | ---: | ---: | ---: |
| Ten primary tags | 70 | 386 | 105 | 3 |
| All 23 tag views | 70 | 485 | 124 | 3 |

The three dates were 2, 19 and 26 March 2015. After scoring, requiring
no shared calls within a voice left at most 44 changing blocks in the
primary panel, 25 on 061b. These are still clustered. The [calf records](../../theories/failed/calf-contact.md)
include 22 March 2015 (no S19A tag), 24 April 2016 (115b, seven tied
blocks) and 12 May 2016 (133a, five tied blocks, 133b has 157 blank
Focal entries). The tagged calf on the [last date](../../theories/current/calf-path.md)
does not identify a handoff. The table gives no continuous calf census
or caregiver roles. No eligible with/without comparison was established.

**Whose stroke changes first?** S148M has 26,165 mtab rows on 28 tags.
S160W has 17,710 on 17. All within-tag steps were 60 seconds. Neither
table has separately timed arrivals of a male's slow clicks on B and C
or the 10 s fluke series. A synthetic counterexample in test_shift.py
holds ten strokes per minute fixed while the change in count across
second 30 switches from −2 to +2. The [199a/b/c figures](../../theories/failed/slow-ascent.md)
locate caller activity at coarse resolution. They do not measure other
tags' arrivals. [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038)
and [#1439](https://github.com/DenisSergeevitch/whales2human/pull/1439)
use passive arrays without the two recipients' body movements.

For future encounters, obtain counts before looking at outcomes through
[the existing coordination thread](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Group all cameras, tags and excerpts by physical day and encounter.
Keep unresolved overlap out of a reserved test. Nothing here reserves
data or changes the translation bar.
