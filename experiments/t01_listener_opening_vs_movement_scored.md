# T01 · Fast opening vs the listener's own prior movement — scored negative result

**Track.** T01 · dive-intention listener test.

**Question.** When another whale's first five clicks arrive in under 0.500 s,
does a shallow tag wearer become at least 3 m deeper 20 s later more often than
its own depth, speed and pitch before the first arrival already predict?

**Closest result.** [F05](theories/failed/fast-listener.md): 0/9 fast and 2/28
slower cases on the seven S01 development dates; Brier gain −.00001585 against
a +.01 target. The same dates and S06 pressure files are reused here.

**Shared encounters.** The seven S01 development dates and the same S06 tag
views used by the earlier F05 listener plan. The six later dates are not
scored.

**What would distinguish the explanations.** A positive Brier gain with a
positive fast slope on dates where the wearer was not already turning down, and
a day-order rotation tail at or below .05, would keep the sound in the model.
A nonpositive gain, a negative fast slope, or a tail above .05 leaves the
movement-only explanation in place.

**Frozen script.** `experiments/t01_listener_opening_vs_movement.py` holds out
each whole date, reports the Brier gain of adding the fast flag to the history
model, the per-date fast/slow outcome table, every forecast at 0.5, and a
descriptive day-order rotation tail. It abstains when the wearer was already
descending ≥0.2 m/s or had mean pitch ≤−5° at onset or decision, and when
coverage fails.

**S06 inputs.** The seven required `.mat` files were downloaded from the Jacobs
et al. Mendeley Data v2 record (`10.17632/msvscjgtfp.2`) and verified against
`experiments/inputs.sha256`.

## Scored result

**Primary run (abstain when already turning).**
- deeper/total: 14/77 overall; fast 0/20, slow 14/57.
- Brier history 0.11817426, with fast flag 0.10363389, gain +0.01454037.
- Day-order rotation gain mean −0.00172139, tail 0.002.

| Date | fast deeper/total | slow deeper/total | history Brier | fast Brier | fast slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 0/0 | 1/2 | 0.190881 | 0.142976 | −0.091203 |
| 2015-03-02 | 0/5 | 7/24 | 0.128499 | 0.136364 | −0.120193 |
| 2015-03-19 | 0/2 | 1/10 | 0.097617 | 0.088008 | −0.095845 |
| 2015-03-26 | 0/7 | 3/9 | 0.117884 | 0.103075 | −0.084668 |
| 2015-03-31 | 0/6 | 2/12 | 0.055990 | 0.047747 | −0.104257 |

**Allow-underway run.** 14/77 overall; fast 0/20, slow 14/57. Brier history
0.11817426, with fast flag 0.10363389, gain +0.01454037. Day-order rotation
gain mean −0.00172139, tail 0.002.

**Verdict.** The frozen gain is positive (+0.0145), above the F05 baseline of
−.00001585 and above the +.01 target. However every per-date fast slope is
negative, the fast group has zero movements (0/20), and the rotation tail is
0.002 — the apparent gain comes from the slow group carrying all 14 movements,
not from the fast opening. The day-order rotation mean is negative. This is a
documented negative result for the fast-opening listener hypothesis on these
dates: the sound does not beat the wearer's own prior movement.

**Next step.** On new dates with both opening speeds and actual departures on
multiple dates, compare both tempos at similar depths and stages of a dive.

**Records.** This PR adds the frozen script, plan, missing-input report and
scored result. It does not change the README discovery table,
DISCOVERY_REVIEWS.md, LOG.md or SOURCES.md because no finding is promoted.

**Owner.** @kirillkoncha · branch `t01-listener-opening-vs-movement-scored`.
