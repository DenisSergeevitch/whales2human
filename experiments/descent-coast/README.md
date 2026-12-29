# The previous dive also contained calls

T-426 · [#4310](https://github.com/DenisSergeevitch/whales2human/pull/4310) · 28 December 2026 · @ormeilu with Codex for design, analysis and an independent implementation.
[Plan](plan.md) · [Overlap diagnostics](support.md) · [Movement guide](../../theories/current/listener-summary.md)

Only **three of seven descents** on the leading day of
[the stroke study](../../theories/current/stroke-pause.md) had an earlier
comparison at similar depth, vertical speed and tag activity. Two
matched recent calling too. In both of those controls the tag wearer
itself was marked calling during follow-up. Neither had a listed call
by another whale then.

This explores a different transition from the next pitch crossing in
[#426](https://github.com/DenisSergeevitch/whales2human/pull/426).
A whale might keep swimming actively for longer after a coda, or it
might reduce effort at a predictable depth on every descent. We tested
a five-second delay in the first sustained weakening of both raw motion
signals. **Inconclusive.** No pair had that transition measured in
both windows, and comparing previous dives cannot establish buoyancy.

The [first local plan](https://github.com/ormeilu/whales2human/commit/8526de95b13a6b1477773532acc8f7231d37864d)
and [edge rules](https://github.com/ormeilu/whales2human/commit/d85e91be3827bc383343895e6cfe833920b7a60f)
preceded scoring. We scored, then planned the full-resolution search,
then separated later starts by role after seeing the overlap. Both
calculations and the two diagnostics preceded the first push and draft.

## What was measured

One reused encounter, Dominica on 2 March 2015, tag sw15_061b. Recordings
061a/c and the other annotations and clips of this day give no independent
observations here. No held-out dates. The [one-cycle audit](../../theories/failed/stroke-replay.md)
and [posture correction](../stroke-turnover/README.md) motivate measuring
acceleration and magnetic motion directly. Both move with the same tag.
Turning, a shifting mount or quieter motion can imitate a transition.
No independent fluke marks, swim speed through water or measure of buoyancy.

At the third listed click of a non-wearer row we used earlier samples
only. Of 1,284 rows, 413 were wearer-labelled, four disputed or short,
483 had competing starts, 111 failed the initial depth screen, 177
the initial speed screen and 43 the initial motion screen. Four more
failed motion at decision. That leaves 49 on seven dives. Use the
first on each before matching. The 42 later decisions do not contribute
to the score. Prefix tests pass after dropping later marks and truncating
the sensors. Roles can restart and reflect loudness. No independent
direct arrival, second voice, clock bound or evidence of hearing.

Time to two consecutive weak eight-second blocks, starting by +24 s,
is scored as 25 if unresolved. That cap can include a turn. Compare with
the best matching integer second on a prior dive. For the coda forecast
add five seconds to that previous wait, capped at 25. Times below are
zero-based sample numbers at 10 Hz. Lines count the S01 header as one.

| First line | Eligible rows | Cue sample | Prior seconds matching depth and speed / also effort / also start history | Chosen sample | Wait cue / previous (s) | Error previous / updated (s) |
|---|---:|---:|---:|---:|---:|---:|
| 152 | 3 | 44239 | 0 / 0 / 0 | — | — | — |
| 226 | 4 | 79882 | 24 / 13 / 0 | 5040 | 25 / 23 | 2 / 0 |
| 233 | 6 | 111006 | 0 / 0 / 0 | — | — | — |
| 515 | 11 | 154750 | 0 / 0 / 0 | — | — | — |
| 952 | 13 | 173847 | 0 / 0 / 0 | — | — | — |
| 1211 | 10 | 188947 | 5 / 3 / 3 | 112060 | 25 / 25 | 0 / 0 |
| 1243 | 2 | 222229 | 2 / 2 / 2 | 112300 | 15 / 25 | 10 / 10 |

The mean gap was −2.67 s against the planned +5 s minimum. Absolute
error fell from 4 to 3.33 s entirely on line 226, where the recent
calling category differed. The other predictions could not increase
at the cap. Deleting one dive gives gaps from −5 to +1 s and savings
from 0 to 1 s. The two context matches share one previous dive. Mean
gap −5 s, saving zero. Only line 1243 supported the 40 s earlier placebo,
25 against 25, compared with 15 against 25 at the cue. Neither comparison
reaches three dives. No uncapped pair remains. Removing the date leaves
nothing. This cannot exclude a delay.

Shifting call times −0.5 s gave 47 eligible rows, line 1213 replacing
1211, and pairs 25/24, 25/25, 15/25. At +0.5 s there were 53 and
25/23, 25/25, 14/25. Each had two context matches and one placebo.
The gate fails on support in either case. Synthetic five-second cycles
give 25 continuing and 0 when stopped.

## Could a different previous moment isolate the call?

All six scored windows contain later starts. The controls' next starts
are 12.0025, 0.5973 and 38.5286 seconds away. Only the first control
has any later non-wearer start in 40 seconds. None has another eligible
third click. The pilot cannot compare against confirmed silence.

After scoring we searched **every earlier sample** keeping the same
state rules. Numbers below count cue dives with at least one choice,
out of seven. A clear interval here just means no listed start by any
role. Future marks enter this diagnostic only.

| Choice | Depth and speed | Also effort | Also history | Clear 40 s at each step | Clear 16 s at each step |
|---|---:|---:|---:|---|---|
| First cue | 3 | 3 | 2 | 1 / 0 / 0 | 2 / 2 / 1 |
| Any eligible cue | 4 | 4 | 2 | 3 / 3 / 0 | 4 / 4 / 1 |

The two dives with history matches give 95 and 93 cue–sample combinations
respectively. These reuse **115 sample positions on two earlier dives**.
All 188 have another listed start within 40 seconds, but in 186 the
only later starts are credited to B. The remaining two have a non-wearer
start. Two combinations contain an eligible third click. Thus the
absence of a fully clear comparison mostly reflects the wearer's own
calling. A new paired recording needs verified sound arrivals, independent
fluke marks and several earlier descents under comparable social and
physical conditions. Record B's own calling throughout both windows.

**What would censoring at B’s next coda do?** For the two selected
pairs matching recent calls, that rule would cut the control windows
at about 0.6 and 38.5 s respectively. The first would not even cover
one 16 s interval. Neither would cover all 40 s. We retained later
calls in the original score. Its 25 s cap is separate from this
hypothetical censoring. The 188 combinations are alternatives to
choosing controls, not additional tests or independent pairs. All
observations still come from one date.

## Repeat

Use [Sharma et al., CETI and DSWP S01](../../SOURCES.md#s01-dominica-dialogues)
([Zenodo](https://zenodo.org/records/10817697), CC BY 4.0, matching
[CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv))
as dialogues.csv and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
([v2](https://data.mendeley.com/datasets/msvscjgtfp/2), CC BY 4.0,
[sw15_061bprh10.mat](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/85d44da1-2cd0-4687-88bf-d35bede7abf4/file_downloaded)).
Keep both in D outside the repository. Both programs verify full hashes.
Python 3.14.6, NumPy 2.5.5, SciPy 1.18.1. No manual picks.

```sh
python3 -I experiments/descent-coast/score.py "$D"
python3 -I experiments/descent-coast/check.py "$D"
```

[Score](score.py) subtracts explicit linear trends. [Recount](check.py)
uses least squares and vectorized dive boundaries. Expect agreement
on the 49/47/53 decisions and control counts, chosen samples and waits,
and both nine-column support arrays for every dive (depth, effort and
history, then each with 40 and 16 s clear). A maximum lead of −1 means
no eligible donor. The independent computation checks arithmetic only.
