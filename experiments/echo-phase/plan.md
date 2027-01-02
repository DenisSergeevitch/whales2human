# Recount the two locked injection pilots in #5660

2027-01-02 · @eugeneasib with OpenAI Codex. This is a retrospective
reproduction. Both public reports were already seen. The prospective
rules are the [first lock](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8309852941)
and [second lock](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8312101776).
Preserve the first failure. No new fit, sample or access to the key.

Use only the five public CSV tables per report, from
[round 1](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8310200934)
and [round 2](https://github.com/DenisSergeevitch/whales2human/pull/5660#issuecomment-8312713831).
For the original generator, geometry, picker, cuts and decision rules see
[803a05a](https://github.com/eugeneasib/whales2human/blob/803a05a9a3508f20c242ac3a87a1703824a96915/experiments/echo-blind-pilot/README.md#proposed-joint-pilot),
[2A and phase](https://github.com/eugeneasib/whales2human/blob/ce4940f20b29d538da27f179718661bdade22661/experiments/echo-blind-pilot/ROUND2.md)
and [freeze 2](https://github.com/eugeneasib/whales2human/blob/2a852c8d2c34ace6deac5dd5c5ab1ac15a5fb4b8/experiments/echo-blind-pilot/FREEZE2.md).

S06 deployment 1 on 13 April 2018 is shared. Development minutes
001/005 then 002/006 stay out. Use 009/013/017 then 010/014/018
respectively. Each minute contains twelve five-second backgrounds.
Each block contributes 2 powers × 3 delays × 2 paths × 2 phases and
one bare control. Two witness views per first pass. No caller, recipient,
behaviour, prior state or response horizon exists here.

At the end of eight pairs ask if R0 identifies copied versus independent
phase within each path (E reflection, B delayed source). Separately use
the witness to identify E/B within each phase. Compare FIR to correlation
and 10 m to 0.6 m in round 1. Compare phase to FIR and guarded 2A to
original 10 m in round 2. Known distortion and eight fitted pairs may
explain a phase advantage. Pooling timing can promote noise in empty slots.

Use q=10 step, shift 0, bound 9 samples. Wrong decisions count even if
mistimed. Matching decisions require all 16 reference picks and for paths
all eight witness picks within ±24 samples. Separate invalid matches and
abstentions, retain all failures. For each candidate require ≥29 correct
and ≤1 wrong per class of 36, then ≥20 correct and ≤1 wrong per class
of 24 leaving out each minute. Require strictly more correct across both
classes within each stratum every time. Check paired wins minus losses
against the difference, also per cell where published. Require zero
guarded 2A wrong at q=10 with either clock shift (±10, bound 9), zero
bare calls and zero calls on 144 deletion probes for timing. Keep q=1,
other delays, wider bounds and 2B diagnostic. No pooling across pilots.

Do not infer independent encounters, individual switches or true
assignments from aggregates. Stop on a changed input or incompatible
margins. A future test should remove privileged distortion information.
