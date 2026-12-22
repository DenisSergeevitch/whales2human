# T01 · Fast opening vs the listener's own prior movement — scored result

**Status.** Scored on the seven S01 development dates. The S06 `.mat` files
were downloaded from the Jacobs et al. Mendeley Data v2 record and verified
against `experiments/inputs.sha256`.

**Primary run (abstain when already turning).**
- deeper/total: 14/77 overall; fast 0/20, slow 14/57.
- Brier history 0.11817426, with fast flag 0.10363389, gain +0.01454037.
- Day-order rotation gain mean -0.00172139, tail 0.002.

**Per-date table (primary).**
| Date | fast deeper/total | slow deeper/total | history Brier | fast Brier | fast slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 0/0 | 1/2 | 0.190881 | 0.142976 | -0.091203 |
| 2015-03-02 | 0/5 | 7/24 | 0.128499 | 0.136364 | -0.120193 |
| 2015-03-19 | 0/2 | 1/10 | 0.097617 | 0.088008 | -0.095845 |
| 2015-03-26 | 0/7 | 3/9 | 0.117884 | 0.103075 | -0.084668 |
| 2015-03-31 | 0/6 | 2/12 | 0.055990 | 0.047747 | -0.104257 |

**Allow-underway run.** 14/77 overall; fast 0/20, slow 14/57. Brier history
0.11817426, with fast flag 0.10363389, gain +0.01454037. Day-order rotation
gain mean -0.00172139, tail 0.002.

**Verdict.** The frozen gain is positive (+0.0145), above the F05 baseline of
-.00001585 and above the +.01 target. However every per-date fast slope is
negative, the fast group has zero movements (0/20), and the rotation tail is
0.002 — the apparent gain comes from the slow group carrying all 14 movements,
not from the fast opening. The day-order rotation mean is negative. This is a
documented negative result for the fast-opening listener hypothesis on these
dates: the sound does not beat the wearer's own prior movement.

**Shared encounters.** The seven S01 development dates and the same S06 tag
views used by the earlier F05 listener plan. The six later dates are not
scored.

**What would distinguish the explanations.** A positive gain with a positive
fast slope on dates where the wearer was not already turning down, and a
rotation tail at or below .05, would keep the sound in the model. Here the
gain is positive but every fast slope is negative and the fast group has no
movements, so the movement-only explanation remains in place.

**Next step.** On new dates with both opening speeds and actual departures on
multiple dates, compare both tempos at similar depths and stages of a dive.
