# Follow-up before any new fitting · 28 December 2026

The [initial audit](plan.md) found two cue conflicts and seven affected
decisions in all ([output](results.txt)). This was unexpected. The
[printed dive list](../buzz-marks/output.txt) includes sw19_244a losses
after the five completely unmarked dives, beyond the parent's 20:15
cutoff. The exposure calculation and its criteria stand. This separate,
post hoc sensitivity asks whether the parent's nominal gain could reach
its required +1 m after addressing the lost flags. No new encounter,
listener inference, exposure cut, model choice or timing claim.

Reconstruct the [parent nominal fits](https://github.com/SeiOkami/whales2human/blob/bf335d9f86fe8ccd19c9e74ac61348b7abb59562/experiments/recheck-norway-paired-pass-pressure/plan.md)
on the [same 2019 rows](plan.md) and add both reused 2017 pairs from
[S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno and
3S field and audit teams, 2020, CC BY 4.0, Manuscript_mtab_etab.Rd
SHA-256 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
Group sw17_182a/b on July 1 and sw17_186a/b on July 5–6 separately.
They have evidence of separation. Use archive UTC directly, no attachment
clock, inferred state or GMOO flag. For 2017 replace ind, datetime,
BUZZ_pres and level with mtab Tag_ID, Start_UTC, finite nonnegative
nBUZZ binarized at >0 and finite SELmax. Use etab Tag_ID, Start_UTC
and End_UTC for intervals, same Session among CAS, MPAS, HPAS only,
same duration and boundary tolerances, no other change. Require 3 passes
each. Do not equate 2017 and 2019 exposure measures or extend the
running-maximum argument to 2017. Use 2019 event keys only in 2019.

Compare original, putting back every 244a zero with a listed start
in all six flag slots (cue and two previous minutes on each tag),
and dropping every decision with any such conflict. Also compare
cue-only repair as a diagnostic of history dependence. Keep the same
training rule in each arm. Use the same t and c as in plan.md, no
clock shifts in this sensitivity. Target |depth(t+60)−2 depth(t)+depth(t−60)|
on B. Use both tags' latest depth, latest and previous signed steps
(later minus earlier), absolute latest step, mean of two pre-cue flags.
Also use B cue flag, indicator for 2019, indicators CAS and HPAS,
minutes from later pass start to t and the same capped at 20, and
two cue levels per archive (A,B, zero in columns of the other archive).
The extra predictor is A cue flag. Per held encounter train on all rows
of the other three. Subtract training means, divide by training population
SD (1 for constants), minimize sum squared residuals plus 20 times sum
squared slopes with free intercept. Floor predictions at zero. Verify by
augmented least squares and normal equations. Mean absolute error in m
by pass pooling directions, then average passes within encounter and
encounters equally. Show both errors, difference (positive saves),
encounter gains and range deleting one held group without retraining.
Require 53/45/77/49 original cases and reproduction of reported errors to
0.000001 m before interpreting changes. A gain under 1 m fails the
necessary size gate. A larger gain would need the remaining parent
checks. No reclassification of the original rule.

Run python3 -I experiments/pass-levels/check.py FILE OLD with FILE
as before and OLD the S148M file. With FILE alone verify 2019 only.
