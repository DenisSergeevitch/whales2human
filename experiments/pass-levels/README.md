# Recheck the sonar minutes in T01

[Result](../../theories/failed/pass-levels.md) · [First plan](plan.md)
· [Follow-up before refitting](refit-plan.md) · [Window counts](results.txt)
· [Independent check and fits](check.txt)

@ormeilu with OpenAI Codex, 28 December 2026. Codex designed the checks,
wrote both reconstructions and compared them with the
[original forecast](https://github.com/DenisSergeevitch/whales2human/pull/3980).
The two plans were committed at `fa5bf3ab12` and `9ae0a2c06a`.
The first preceded the exposure audit. The second followed the two
unexpected discrepancies and preceded refitting. Both calculations
and the independent check were completed locally before opening
[#4319](https://github.com/DenisSergeevitch/whales2human/pull/4319).

Use Python 3.12.13 with rdata 1.1.0, pandas 3.1.2 and NumPy 2.5.5.
Keep the two original files outside the repository. Set D to their
directory. Digests in the plans are checked before parsing.

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata).
  Paul J. Wensveen and colleagues, 3S-2019-OPS field crews, tag
  assignments, pressure, exposure and minute annotations. Article
  CC BY 4.0, supplement license unclear. Local analysis only.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
  Alec Burslem, Patrick Miller and Saana Isojunno, CC BY 4.0. Use
  only the BUZZ starts from the same 3S recordings in the existing
  [credited extract](../dc-blackfish-audit/extract/README.md). In a
  sparse checkout include experiments/dc-blackfish-audit/extract.
* [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
  [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd).
  Saana Isojunno and 3S field and annotation teams, CC BY 4.0.
  Only the 2017 minute and pass records in the pressure refit.

```sh
python3 -I experiments/pass-levels/score.py "$D/Supplementary_data.Rdata"
python3 -I experiments/pass-levels/check.py "$D/Supplementary_data.Rdata" "$D/Manuscript_mtab_etab.Rd"
```

The first command rebuilds 136 slots by clock. Ten lack a cue inside
the common pass. All 126 remaining slots have both windows. Each cell
in results.txt gives the naive higher count followed by certain,
ambiguous, impossible and uncovered counts. The cue class tuples
give (C certain, ? ambiguous or N impossible, event disagreement,
shifted disagreement) and the count. The 140 extra minutes on 244a
are a whole-record checksum including the scored minutes, not an
independent positive control as initially expected.

The second command independently joins events by binary search,
selects rows by position and constructs two peak histories per tag.
It compares every retained key, flag and window with the first
calculation at all three clock settings. Slots count from one
including exclusions, within pass and direction. Omit the second
input to stop here. With both, it repeats the nominal 224 forecasts
on ten of eleven passes and computes the three sensitivity fits.
Two ridge solvers must agree on every unfloored forecast within
1e−8 m. The first implementation attempt counted 59 instead of 53
cases on 182 by retaining stale A depth after coverage ended. Enforcing
the original less-than-one-minute age before interpreting fits
reproduces all four encounter counts and both errors to 1e−6 m.
No raw observations, tracks or fitted predictions are distributed.
