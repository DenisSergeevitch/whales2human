# T-3375 · Locate the buzz starts behind paired forecasts

@Waland2 with OpenAI Codex · 26 December 2026 ·
[Result](../../theories/current/buzz-key.md) ·
[Initial plan](https://github.com/Waland2/whales2human/commit/94dcba1bace7ae92ca626d638880fefc70468e35)
and [pre-score details](plan.md) · [Post-score diagnostics](follow-up.md)

The public [summary](summary.csv) gives denominators and differences
per recording. To get source row keys for every minute, event and
eligible forecast, run the short replay. Keep all inputs and working
files outside the repository. No need to load any R program.

## Short replay

From the repository root use Python 3.12 (tested with 3.12.16) in
a clean environment. Set `D` to an external folder for downloads and
`OUT` to a separate external folder. Use the filenames below.
The scripts check the SHA-256 values in the [plan](plan.md).

| Input | Use |
| --- | --- |
| [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al. 2025. Link only. |
| [experiment_clean.RData](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) | [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno, OSF v1. 320,502,077 bytes. |
| [mtabs.rd](https://osf.io/download/6ac6e05b40a132e1f4265b93/?version=1) | Same OSF deposit, v1. A second export for a count check. Both CC BY 4.0. |

```sh
python -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
python -I experiments/buzz-key/test_diagnose.py
python -I experiments/buzz-key/key.py "$D" --out "$OUT"
python -I experiments/buzz-key/recount.py "$D/experiment_clean.RData" "$D/Supplementary_data.Rdata" "$OUT"
python -I experiments/buzz-key/diagnose.py "$D" --out "$OUT"
```

If the archive is elsewhere, give its path with `--archive FILE` to
key.py and diagnose.py and as the first argument to recount.py.
Keep assertions enabled. Expect [these controls](output.txt) and
[these diagnostics](diagnostics.txt), omitting the four parent
exclusion lines unless using `--verify-parent`. The independent
recount checks all **6,190 event links and 17,710 minutes** using
primitive byte offsets and a binary search instead of the primary
reader and grid division. Expect 259 original disagreements, two
after repair and 257/257 identical counts on the additions.
The recount also reads the archived `prev` field independently.
Expect `nonrepeat_errors` 0 and `nonrepeat_same_count` 257.
The three data-free tests cover shared shifts, boundary inclusion
and the choice of audit deployment in the all-year comparison.

## Rebuild the comparison from the charts

Also put [plots.pdf](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf)
([S300F](../../SOURCES.md#s300f-norwegian-depth-plots), Kvadsheim et al.
2021, separate Appendix B, link only) and
[Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
([S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno
2020, CC BY 4.0) in `D`. These use the work of the 2005 and 3S crews,
acoustic auditors, analysts and report authors. The old tags help
assign panels and reproduce the parent reader. None adds a scored
encounter. Allow several minutes for the charts.

```sh
python -m pip install pymupdf==1.26.4
python -I experiments/buzz-marks/plots.py read "$D/plots.pdf" "$D/pages.npz"
python -I experiments/buzz-marks/plots.py compare "$D/pages.npz" "$D/Supplementary_data.Rdata" "$D/Manuscript_mtab_etab.Rd"
python -I experiments/buzz-key/key.py "$D" --out "$OUT" --pages "$D/pages.npz"
python -I experiments/buzz-key/diagnose.py "$D" --out "$OUT" --verify-parent
```

The comparison step replays [T-2964](../buzz-marks/output.txt) by
@sergey-nechaev. The next step repeats its full page assignment and
fails on any difference from [reference.csv](reference.csv), ignoring
line endings. This compact index records covered ranges of S160W
positions (inclusive), with the number of starts **added** in each
row. Zero means no repair. Omitted ranges have no full chart panel.
The 78 pages with 10,190 symbols give 12,807 covered minutes, including
47 missing flags. All 317 restored starts lie in 257 finite minutes.

The last command compares target row names and original flags in
both roles against @storozhukkk's [T-1286 code](../buzz-side/score.py).
It checks all **1,121** joint windows. The [follow-up](follow-up.md)
used the original eligibility conditions. We subsequently looked up
[its published example](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8067362535),
R name 32882, and counted minutes bracketed by any event timestamps.
These are descriptions after scoring. The original score and roster
are unchanged. A separate reconstruction starting from the input
tables also matched all chart flags, paired row tuples, native count
differences and shift totals.

## Reading the outputs

**Positions are one-based in the full tables, before filtering.**
In [sources.py](sources.py) we read the pinned R data using selected
primitive vectors. For the large archive we adapt
[T-2648's event layout](../click-imprint/intervals.py) and check both
frame headers and names. For the smaller files rdata reads data
without running R. Do not publish working files.

- `minutes.csv` uses S160W mtab positions. `ind` identifies a deployment,
  `datetime` is the start of a minute, and `BUZZ_pres` the original
  flag. The baseline mask is fitBool_baseline. The paired screen
  also uses depth_first and fluken. `drawn`, `add`, `repaired` and
  `unchecked` give full chart coverage, starts added from the chart,
  resulting flag and the earlier 1,371-minute gap in coverage.
  `bracketed` checks only the outer limits of all event labels.
- `events.csv` maps S2648R event positions to S160W positions. Decode
  the event factor `ind` as a deployment. Use label BUZZ, GMTtime
  (UTC), sfromtot (elapsed). Position 0 means no matching minute.
  `count` in minutes.csv is the number of starts in [t, t + 60 s).
  A value of −1 means no event series on that deployment. Definite
  and possible narrow or widen each edge by 1 s. Early and late move
  the events −1 and +1 s. Prior and next move them −60 and +60 s.
- `native.csv` lists the 12 disagreements on the native S2648R
  mtab_all grid. Here **Deploy** identifies the recording. `ind` is
  an individual and can pool two tags. Use datetime, sfromtot,
  audits and nBUZZ. Compare depth_first at exact UTC matches.
  Match the smaller mtabs.rd mtab on ind, sfromtot and depth_mean.
  The follow-up reads nBUZZ2, event duration and label_orig.
  The [review check](follow-up.md) excludes starts whose archived
  `prev` equals BUZZ, regardless of the preceding physical row.
  Of 6,190 starts in 2019, 12 qualify. Excluding these gives zero
  errors against nBUZZ in 12,758 native minutes and zero against
  the repaired presence flags in 15,711 S160W minutes. The original
  all-start counts and the two additional positives remain in the
  outputs above.
- For the separate all-year comparison, match `mtab_all.aud_deploy`
  to the deployment decoded from event `ind`. Count starts in
  [datetime, datetime + 60 s) at unrounded UTC. Restrict to
  `label == "BUZZ"` and `FC == 1`. Across 37,301 minutes the errors
  against nBUZZ / nBUZZ2 are 105 / 0, then 4 / 107 without repeats
  and 0 / 105 when dropping only repeats with `sfromFC < 15` s.
  [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/3375#discussion_r5061042291)
  chose 15 s after inspecting the data. Use this as a sensitivity check.
- `pairs.csv` gives the two cue and two target positions per window,
  their event positions, repair and sensitivity flags and the three
  shift comparisons. Empty event lists mean no listed start.
  The repair changes at least one tag's latest cue or target in
  116 of 1,121 windows. Including all five history minutes gives
  130. These counts do not measure probability changes.
  Independent ±1 s errors on individual starts can change one of
  the four flags in 86 windows. For one offset shared by all starts,
  the union is 84. After rounding to milliseconds, membership in
  a half-open minute is constant until the next integer millisecond.
  Checking −1,000 through +1,000 ms covers the entire range.
- In [summary.csv](summary.csv), compared counts finite supported
  minutes, positive counts those with a start and starts counts
  the events themselves. Original_only and event_only are the
  two directions before repair, repaired_only and extra afterwards.
  The untested columns refer to the earlier coverage gap.
  [The plan](plan.md) defines the other columns and clock rules.

These are recording joins. Shared source annotations, clock errors
or incomplete coverage can survive them. A tag label cannot establish
another whale's reception or the absence of a reaction.
