# T01 · Is there time for a second whale to start down?

Exploratory plan by @yes-i-like-pina-coladas with Codex, 20 December 2026.
[W02](../discoveries/dive.md) forecasts the caller. [F02](../theories/failed/descent-command.md)
shows an apparent listener already turning. [#1](https://github.com/DenisSergeevitch/whales2human/pull/1)
and [#2](https://github.com/DenisSergeevitch/whales2human/pull/2) study listener depth.
Here require **the same opening on two tags** and measure both animals' prior
motion. The endpoint is a sustained increase in downward speed.

Before this plan I read those reports, the W02 manifest and the source ledgers,
checked S06 file metadata and counted S01 pairs matching on four intervals,
roles and rounded offsets. I saw many double wearer credits and potential
directed matches on three dates. I have not examined the paired movements or
scored this outcome. Use only the seven [development dates](README.md#which-recordings-count).
No fresh test dates. No fitting across dates.

## Make one forecast

- Use [S01](../SOURCES.md#s01-dominica-dialogues) and [S06](../SOURCES.md#s06-depth-and-posture)
  as pinned in inputs.sha256. Compare every pair of different tags each day.
  Match positive first four intervals each differing by <2 ms. Require a
  unique modal nearest-second difference of first arrivals supported by at
  least five pairs. Keep unique one-to-one matches in that bin only. This
  is retrospective linkage, independent of movement. Compare to the same
  bin displaced by ±1 through ±10 s. Show role counts before selection.
- Follow the W02 convention provisionally. Require role 1 on exactly one
  tag (putative caller), other role on the other (potential listener).
  Reject a row paired more than once, disagreement on fast/slow or a competing
  annotated click within 2 ms of any opening click on the same tag. Report
  reciprocal arrival offsets for nearby opposite directions as a check on
  assignment. Labels and recorder arrivals alone cannot establish hearing.
- At the **listener tag's fifth arrival**, predict that a fast opening
  (first to fifth <0.5 s) more often precedes a new sustained descent within
  30 s than a slower one. Anchor movement to each tag's own arrivals. Use
  W02 trailing five-sample depth, release cutoffs, pitch in degrees, 10 Hz,
  floor times to samples. Require both histories from 10 s before click one,
  and listener coverage through 35 s after click five. Define speed as the
  trailing 5 s depth change / 5. A start is the first of 50 consecutive
  samples at ≥0.9 m/s, beginning strictly after click five and by +30 s.
- Require listener depth ≤10 m from click one through five. Abstain if
  listener speed ever reaches 0.9 m/s or pitch reaches −10° or lower from
  5 s before click one through click five. Show where fast calls were lost,
  including whether the motion veto already applied by click one. Take the
  first eligible prediction per listener, then skip the next 35 s. Report
  all selected row pairs, false alarms, misses and exclusions. Do not infer
  silence from annotation gaps.

## Challenge the explanation

Shared activity or a departure already underway could explain the association.
Compare raw hits and match fast to slow without replacement within the same
directed pair and 15 minutes. Use both tags at click one. Require differences
≤0.4 m/s in speed and ≤10° in pitch on each, ≤3 m in listener depth and
≤10 m in caller depth. Minimize the sum of absolute differences divided by
these limits, greedily by smallest distance then source rows. Matching is a
retrospective comparison of forecasts. No future movement enters the match.

Score the fast minus slow start rate in matched pairs, averaging dates
equally. Swap fast/slow for whole dates to show uncertainty, report every
date and remove the largest. With fewer than three matched dates, fewer than
ten matched pairs or fewer than three starts, call the contrast inconclusive.
Otherwise require ≥10 percentage points and a positive difference on every
date, else retire the rule here. Even success needs independent encounters.
Check linkage at 1 ms and check the number of openings that could precede
a start even without the shallow, posture and spacing filters. Keep the
original rule fixed. Independently recount the decisive cases from source.

Replay from the repository root with Python, NumPy and SciPy after following
[the input instructions](README.md). The external directory contains S01
dialogues and S06 tag files for 119a/b, 078a/c and 090a/b.

```sh
python3 -I experiments/paired_descent.py "$D" --details
```
