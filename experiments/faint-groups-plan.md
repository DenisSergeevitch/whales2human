# Do unmarked faint codas from other whales explain the 2018 post-coda shortage?

@lemonleks with omp (Claude Opus 5.5) · frozen 21 December 2026, before any candidate group was generated, classified or placed relative to a wearer coda · follows the reviews of [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) and the next test named in [#738](https://github.com/DenisSergeevitch/whales2human/pull/738)

## Question

On the 2018 [S04](../SOURCES.md#s04-may-recordings) tags, wearers seldom start a coda within 2 s after another whale's coda ends:

- [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) counts 28 quick replies against 44.5 expected (O/E 0.63).
- [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) finds a hazard ratio of 0.676 at the same point in the wearer's own cycle.

[#404](https://github.com/DenisSergeevitch/whales2human/pull/404) found no missing *wearer* codas. Its reviewers named the other direction. An unmarked faint coda from another whale just before a wearer coda would turn that wearer coda into a quick reply, which weakens the shortage.

@siriusfreak's exploratory count in the #404 review found 41–42 unmarked 3–15-click groups at a lower threshold in 15 clips:

- 8 end 0–2 s before an annotated wearer coda and 3 end 2–4 s before one.
- Adding all of them as non-wearer codas moves T-124's O/E to 0.73 (0.44–1.00).
- Two of the 8 looked like buzz fragments, and five groups looked like delayed copies.
- He called the groups unvalidated, since they could be echoes or noise.

This test classifies every such group with rules fixed here, measures how often the pipeline finds a real faint coda planted in the critical window, and recomputes both statistics.

## Already seen

- T-124's code and results; T-404's code (`reply_gap_audio.py` at `6920fb9`), results and injection counts; T-738's and T-929's results.
- The #404 reviews quoted above. We have only @siriusfreak's description, not his code or his list of groups.
- Facts gathered for this plan from annotated non-wearer rows only, with no candidate generated:
  - 15 of the 19 clips have at least 10 annotated non-wearer clicks.
  - Among the 241 annotated non-wearer codas with at least 3 clicks, the median inter-click interval runs from 0.015 to 0.488 s (5th percentile 0.076 s).
  - The 7 codas (2.9%) below 0.04 s are buzz-like (0.015–0.019 s), and none falls between 0.019 and 0.076 s.

The data were used before for the same shortage, so the overall result is exploratory. The classification, the injection and the decision below are fixed before any of them is computed.

## Inputs

- S04 first worksheets and 60 kHz FLAC files of T-404's 19 clips, checked against T-404's `inputs.sha256` and `may-audio.sha256`.
- T-124's `reply_direction_2018.py`, `reply_direction.py` and `ipi_roles.py` (SHA-256 as in T-404). T-404's `reply_gap_audio.py` at `6920fb9`. T-738's `own_cycle_2018.py` at `b9d73c0a` and T-465's `own_cycle.py` at `82356744`.
- All are imported unchanged and checked by SHA-256.

## Candidates

The procedure follows @siriusfreak's description, using T-404's functions:

1. Recordings, alignment and the voice-checked wearer list are T-404's (`Recording`, voice check on).
2. A clip is searched only if it has at least 10 annotated non-wearer clicks.
3. Its threshold is the 10th percentile of the ±2 ms envelope peaks at its annotated non-wearer click times (`Recording.peaks`).
4. Picks are envelope peaks above the threshold, at least 30 ms apart (`Recording.picks`).
5. Picks within 50 ms of any annotated row are dropped, and the rest are grouped with gaps of at most 1 s, never across an annotated row (`Recording.loose`, gap 1.0).
6. Groups with 3–15 clicks spanning at most 3 s are kept.

**Position.** Take the first listed coda (T-124's list) that starts after the group's last click. If it is a voice-checked wearer coda, the group is "0–2 s" or "2–4 s" when that start lies in (0, 2] or (2, 4] s after the group's last click. Otherwise the group has no position.

## Classes, applied in this order

1. **Delayed copy.** Some annotated row R in the same clip, of any voice, starts no later than the group's first click and no more than 3 s before it. Pair the group's first or second click with each click of R to get a delay d with 0 < d ≤ 3 s. The group is a delayed copy if, for some such d, at least max(3, n − 1) of its n clicks each have a click of R within 1 ms of (click − d).
2. **Buzz-like.** The median inter-click interval is below 0.05 s.
3. **Slow train.** The median inter-click interval is above 0.5 s, beyond every annotated non-wearer coda.
4. **Possible coda.** Everything else.

## Pulse structure (secondary)

For a click time t, let p be the sample of maximum |y| within ±2 ms, where y is T-404's band-passed signal (`band`, 2–24 kHz). Take e = |Hilbert(y)| over p ± 8 ms, minus its median and floored at 0. The click's strength is the maximum over lags of 2.0–8.0 ms of Σ e(i)·e(i+L) / Σ e(i)², and its lag is where that maximum falls.

- **Threshold s0.** The 95th percentile of the strength at 2,000 noise times per searched clip, drawn with `numpy.random.default_rng(20261222)`. A noise time lies at least 100 ms from every pick and every annotated click.
- **Pass rule.** A group has pulse structure if at least 3 of its clicks reach s0 with lags within 0.2 ms of their median.
- **Recall.** Reported on annotated non-wearer codas with at least 3 clicks, all of them and the faint half (median click peak below the clip's median over non-wearer codas).
- The pulse result is used only if recall on the faint half is at least 0.7.

## Injection (power)

The donors are the clip's annotated non-wearer codas with at least 3 clicks in the faint half. For every voice-checked wearer coda start w in a searched clip and every g in {0.25, 0.75, 1.25, 1.75} s:

- **Donor and position.** Draw a donor with `random.Random(20261222)`, drawn before any skip. Add its band-passed segment (first click − 10 ms to last click + 10 ms) to y, so that its last click falls at w − g.
- **Skips.** A placement is skipped if:
  - the planted span, widened by 50 ms, touches an annotated row;
  - a listed coda starts between the planted end and w;
  - the donor's own start lies within 3 s before the planted start;
  - the placement runs outside the recording.
- **Recovery.** Rerun the picks, grouping and classes on the modified signal. A placement is recovered if a possible coda overlaps the planted span and is placed at 0–2 s.

Recovery is reported per g and overall.

## Outcomes

- **Primary.** T-124's 2018 wearer-direction O/E after adding every possible coda as a non-wearer coda (speaker "O", start at the first click, duration to the last click). T-124's shuffles use seed 0. The interval is T-404's recording bootstrap with `random.Random(1)`, at 20,000 draws, with the 2,000-draw value printed beside it.
- **Counts.** Candidates and possible codas by class and position.
- **Secondary:**
  - every candidate added, which reproduces the exploratory count;
  - only possible codas with pulse structure;
  - T-738's frozen model (O, E_own, hazard ratio and its delete-one-clip jackknife, as in T-738) with possible codas added as complete non-wearer rows without a pulse interval, so the caller check never removes them.

## Decision (primary)

- **Faint groups do not explain the 2018 shortage:** the primary interval's upper end is below 1 and overall injection recovery is at least 0.8.
- **Faint groups could explain it:** the upper end is 1 or more.
- **Not informative:** recovery is below 0.8 with an upper end below 1, since real faint codas could then be missing undetected.

## Limits fixed in advance

- The test sees only groups above the clip's 10th-percentile non-wearer click level, outside annotated rows. A coda touching an annotated row, or fainter than that level, is out of reach.
- A possible coda is not shown to be a sperm whale coda. The primary rule counts it as one, which favours the alternative.
- 19 clips, 3 tags, 2 dates. sw140a and sw140b were metres apart.

## Independent check

A separate agent receives this plan and T-124's and T-404's code, but not our scorer. It must reproduce the candidate count, the class counts, the positional counts, the primary O/E and interval, and the injection recovery. Disagreements are reported and resolved in the open.
