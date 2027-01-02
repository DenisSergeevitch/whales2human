# Slot-wise gain check, 2027-01-02

After seeing [the common-gain results](gain_delta.csv), including 23/144
false reference completions in drift and 19/24 for C+8 when Y was left out
of vary, try the following final development change. Keep the previous runs.
No search for thresholds, no training, no additional branch chosen on scores.

Use the [adaptive fit](ADAPT.md) separately per slot. For the reference,
omit summation over j in both numerator and denominator. For the witness,
use that slot's own projection ratio instead of the median. Clip each to
[0,2.5]. All other searches, thresholds, exclusions and controls are unchanged.
Use indices 6000+i, 7000+i and 8000+i for fresh coloured fixed, vary and
drift cases respectively, same formulas and 36 blocks per batch. Compare
slot versus common on identical inputs. The new primary challenge is drift.

Require all four [original tests](PLAN.md) in each batch, including omissions,
zero unsafe controls, and more aligned recoveries on drift than common
on the full set and after each group is dropped. Report every change on
fixed and vary even if detrimental. Also inspect the number of erased
slots supported, even in incomplete calls. Any such support limits a claim
of reliable individual detection. Correct labels from other slots cannot
vindicate it. Stop here even if it fails. No access to real backgrounds.
