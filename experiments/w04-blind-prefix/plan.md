# W04 · Do two blind markings give the same fourth-click decision?

2026-12-29 · @SeiOkami with Codex · Exploratory measurement audit

[W04](../../discoveries/fourth-click.md) distinguishes sharp from mild openings at click four. [T-28](https://github.com/DenisSergeevitch/whales2human/pull/28) scored the cue on Caribbean codas. [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095) reported agreement on the full click count in 42 clips but disagreement on source status for the sole placed T-28 hit, 19810347. [#3947](https://github.com/DenisSergeevitch/whales2human/pull/3947) investigates a different hit with a disputed count. We ask whether the two marks of the same opening give the same W04 decision even when the full count agrees. Stable marks predict equal decisions; a switch that survives display rounding shows sensitivity to how the clicks were marked. The methods also differ in assignment, so a switch cannot be attributed to onset versus strongest pulse alone.

## Inputs and comparison

Reuse #2095's public [blind sheets](../w04-order-align-counts/) and [score key](../w04-order-align-scores.csv) from Git commit `17a427defdd6b1d084c02b253203027dbef7eb91`. The SHA-256 values for `a.csv`, `b.csv` and the key are:

```text
20f747799960b21a89ca34681e7e2c2538ac6df9db34e61c50cbbdb5d58165e5
78222c4ed2edf1ab928089e8685e9d9f2fabc688c97e2eb4ee5d834db111382d
2b59e6b3e1a03f312d5ab8e15874df67ff418cd48bd27d7d9b556534b850e801
```

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) is the noncommercial Watkins collection and [S28V](../../SOURCES.md#s28v-caribbean-repertoires) is CC BY 4.0. Use derived marks only. Each key identifies the same clip cut from one channel file for both counters. Both sheets give seconds from that clip's start. Use within-clip gaps in milliseconds without a clock fit, cross-channel join or rescaling. Group tapes 81031 and 81032 as 1981-11-20, 84015 as 1984-03-20 and 90039 as 1990-10-14. All were used in #2095.

Require a one-to-one join of all 42 clip IDs. Stop if hashes, IDs or tape groups fail. A clip is assessable where the two counts equal the key's annotated count, both lists match those counts and contain at least four strictly increasing marks. Report all other clips as unassessable with reasons. Keep source-status disagreements. Report the hit, other T-28 cases and peers, and ordinary controls separately. Use only the first four picks for the cue even though the counters had the completed sequence.

## Decision at click four

For gaps `g1,g2,g3`, eligibility is `g1,g2 >= 220` and `15 <= g3 < 160`. Eligible sharp requires `6*g3 < g1+g2`; exact equality is mild. Evaluate nominal labels and feasible labels in the closed ±0.5 ms box around each displayed mark, retaining strict time order and shared marks between neighboring gaps. Use exact linear feasibility for sharp, mild and each disjunct of ineligibility.

Count definite switches (disjoint label sets), definite agreement (same singleton) and rounding indeterminacy (all other assessable pairs), each over all assessable clips. Give switches involving sharp separately. One definite switch refutes timing invariance for these markings. If none occur and uncertainty remains, report unresolved; if every clip agrees definitively, report agreement on this panel. Report date totals and omit each date once. No listener, new encounter or independently verified source is inferred.

Replay with `python -I experiments/w04-blind-prefix/score.py`. A separate `check.py` will verify nominal labels and feasible sets by rational extrema under closed inequalities, testing strict inequalities with a common positive slack.
