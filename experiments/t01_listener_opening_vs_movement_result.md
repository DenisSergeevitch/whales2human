# T01 · Fast opening vs the listener's own prior movement — local result

**Status.** Frozen, not scored. The S06 `.mat` pressure files are absent from
this machine, so the comparison cannot run here.

**What was done.**
- Cloned `DenisSergeevitch/whales2human` and read `AGENTS.md`, the
  `$autoresearch` skill, `README.md`, `LOG.md`, `SOURCES.md`, the current
  `dive-intention`, `shared-rhythm` and `endings` theories, and the failed
  `fast-listener`, `descent-command` and `long-return` pages.
- Chose the T01 dive-intention listener test because F05 already showed the
  fast opening adding nothing on the seven S01 development dates, and the
  strongest rival is the listener's own prior movement.
- Froze the comparison in `experiments/t01_listener_opening_vs_movement.py`
  and the plan in `experiments/t01_listener_opening_vs_movement.md`.
- The script holds out each whole date, reports the Brier gain of adding the
  fast flag to the history model, the per-date fast/slow outcome table, every
  forecast at 0.5, and a descriptive day-order rotation tail. It abstains when
  the wearer was already descending ≥0.2 m/s or had mean pitch ≤−5° at onset
  or decision, and when coverage fails.
- Committed the frozen pair to branch `t01-listener-opening-vs-movement`
  (commit `bfd5559`) and produced `t01-listener-opening-vs-movement.patch`
  plus the PR body text.

**Closest result.** F05: 0/9 fast and 2/28 slower cases; Brier gain
−.00001585 against a +.01 target.

**Shared encounters.** The seven S01 development dates and the same S06 tag
views used by the earlier listener plan. The six later dates are not scored.

**What would distinguish the explanations.** A positive Brier gain with a
positive fast slope on dates where the wearer was not already turning down,
and a day-order rotation tail at or below .05, would keep the sound in the
model. A nonpositive gain, a negative fast slope, or a tail above .05 leaves
the movement-only explanation in place.

**Missing evidence.** The seven S06 files (`sw14_106aprh10.mat`,
`sw14_106bprh10.mat`, `sw14_114bprh10.mat`, `sw14_119bprh10.mat`,
`sw15_061bprh10.mat`, `sw15_078aprh10.mat`, `sw15_085aprh10.mat`,
`sw15_090bprh10.mat`) are not present on this machine. Without them the
script cannot score the comparison.

**Next step.** Place the seven S06 files under `S06/`, run the script, and
report the gain beside the F05 baseline. If the gain is nonpositive or the
rotation tail is above .05, the finding is a documented negative result.
