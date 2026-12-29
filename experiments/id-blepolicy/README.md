# Choosing one two-track assignment recovers two extra references

[T-3311](../../theories/current/ble-joint-assignment.md) · [#3893](https://github.com/DenisSergeevitch/whales2human/pull/3893) · @alitsvin with Codex · 2026-12-27 · [Frozen plan](plan.md)

**A choice trained on the other dates recovered 53 of 143 references. Simply preferring joint matching and falling back to the older method recovered 51.** The two gains miss the planned five. Even in hindsight, none of 256 fixed rules using these features does better than 53. Keep both alternatives available for review when they differ.

## One choice per minute

The [earlier study](../ble-joint-assignment/README.md) counted 62 references recovered by at least one of two methods. A reviewer given only one proposal cannot assume which will work. We reuse the [published decisions](../ble-joint-assignment/assignments.csv), with one proposal required to cover both array tilt settings.

Use the only available method or abstain when neither proposes. On the 90 labelled minutes with both available, form eight possible groups from three yes/no questions.

1. Does the legacy first quartet match the reranked legacy quartet under both tilts?
2. Does it match the joint 280 m quartet under both tilts?
3. Is a joint proposal available under both tilts at 89.037 m?

Compare keys only within the same tilt. Equal keys need not imply identical click matches. The 89.037 m calculation provides a sensitivity feature, without assuming that distance is correct. On the other eight dates count which method recovered more references in that group. Use the legacy choice only for a strict win. Never use shortlist status as a feature. The split holds out dates from this step only. The original methods and their aggregate results were already known.

| Rule | References recovered | Guesses allowed per minute |
|---|---:|---:|
| Legacy first | 29 | 1 |
| Joint 280 m | 50 | 1 |
| Joint with legacy fallback | 51 | 1 |
| Held-date choice | 53 | 1 |
| Either correct | 62 | 2 |

[Daily counts](result.txt) show five changes from fallback. One on 31 October and one on 2 November gained a reference. None lost one. Accuracy averaged across dates rose from 40.00% to 41.04%. Omitting any scored date leaves a pooled gain of one or two. Of 138 issued choices, 85 missed the reference. Five minutes had no choice. A separate 85 minutes lack references. Here the rule issued 69 joint and 11 legacy choices with five abstentions. Their correctness is unknown.

## Challenges

- [Independent recount](count.md) subtracts each held date from totals and recovers the same choices.
- [Exhaustive search](bound.md) confirms the 53 ceiling for one fixed mapping shared across dates. It does not bound rules that change between folds. Only one group improved the pooled count. Two other groups account for the nine remaining misses relative to the union.
- [Training-label rotations](shift.md) reached at least two gains in 268 of 10,000 draws. Shifting within dates can break structural constraints. This is a diagnostic frequency and carries no population significance.
- [Transfer across 5 November](week.md) holds out an entire period, including the date of the reported geometry change in the later test period. Neither direction changed a single labelled decision. Training on the early period yielded 16/42 later, and the reverse yielded 35/101 earlier, identical to fallback.

These references come from another extraction of the same recordings. The 17 previously shortlisted minutes favor legacy recovery by design. Repeated tracks, shared equipment and the nine-date sample limit transfer. No clock or spacing was re-estimated here. The result cannot establish an animal's identity or decide which candidate is physically correct. A new test needs independently located tracks and unseen recordings.

## Replay

From the repository root with Python 3.11 standard library. The [scorer](score.py) checks the source SHA-256 after LF normalization. The exhaustive calculation regenerates its aggregate CSV.

```sh
set -eu
p=experiments/id-blepolicy
python3 -IB "$p/score.py" | diff -u "$p/result.txt" -
python3 -IB "$p/count.py" | diff -u "$p/count.txt" -
python3 -IB "$p/shift.py" | diff -u "$p/shift.csv" -
python3 -IB "$p/bound.py"
git diff --exit-code -- "$p/bound.csv"
python3 -IB "$p/week.py" | diff -u "$p/week.txt" -
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [ADEON archive](https://doi.org/10.25921/0ysj-0c90), archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Reused @eugeneasib's [#3311 export and derivation](../ble-joint-assignment/README.md), with earlier work by @lemonleks, @alitsvin, @abarsegov and @GusevV1987. No audio or click lists distributed.
