# Does a call reaching a wearer's tag predict a break in its rhythm?

[T-1000 · follow-up](https://github.com/DenisSergeevitch/whales2human/pull/1000)
after [230fa81f](https://github.com/Waland2/whales2human/commit/230fa81f950be5a1c0dbba943afb05eafa501302)
· @Waland2 with OpenAI Codex · before computing this forecast.

## What is already known

The original direction and doubling rule stay retired. Most of its
later excess with A first was 200–1,000 ms apart. Here **B wears the
recorder** so A's marked arrival and B's next start share a local
clock. Reversing the roles changes the question. This is exploratory.
I know the original timing, pulse and two-tag results, the May scores,
and [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/1000#pullrequestreview-6446614623).
I read [#108](../theories/failed/early-entry.md) on a single prediction
one second before a projected start, [return clock](../theories/current/return-clock.md)
and [#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#740](https://github.com/DenisSergeevitch/whales2human/pull/740),
[#866](https://github.com/DenisSergeevitch/whales2human/pull/866)
and [#902](https://github.com/DenisSergeevitch/whales2human/pull/902)
on overlapping starts and order. I checked sensor headers and coverage.
All dates have been studied. No biological replication.

The main rival is a shared schedule. A recently slow B might call
sooner anyway. Condition on B's tempo, the same phase of the previous
cycle, earlier activity and motion. Ask whether adding an A onset
predicts **when** B starts ahead of that schedule. Test at fixed
steps throughout the early part of the wait. No decisions on A's clock.

## Records and clock

- [S19A](../SOURCES.md#s19a-retagged-deployment) and
  [S06 v2](../SOURCES.md#s06-depth-and-posture) on #1000's original
  7 + 7 scoring tags. Use the [expanded duplicate screen](join-pulse-checks.md#follow-up-on-the-duplicate-screen)
  to keep single-credit links and avoid losing the two-tag audit by
  design. One scoring tag per date. Use uncontroversial roles within
  one REC split at gaps over 30 s between starts. B = Focal 1, A any
  Focal 0. Roles and follow-up are retrospective.
- Use consecutive B starts a, b, c. Require both inter-start intervals
  ≤30 s, no overlap within B, and no unsafe row intersecting a through
  the second click of c. Keep the tag-wide safety rule and 30 s
  pre-release buffer at known [W02](dive.py) limits. At least one
  decision must have motion available. Exclude an incomplete interval
  if any required motion sample is missing. Partial annotation cannot
  distinguish no response from a missed call. Condition on a **marked**
  next B only.
- P = b − a. At t = b + k × 0.2 s, k positive integer, issue while
  c ≥ t, t ≥ end(b) + 1 s and t + 0.2 ≤ b + P − 0.2 s. A hit means
  c in [t, t + 0.2 s). Thus even the end of the prediction bin is
  ≥200 ms earlier than B's last pace. Do not drop pauses with no
  early start. Flag any A onset in [t − 0.8, t − 0.2] s. A hit on
  this flag puts the mark on B's tag 0.2–1 s before B's return.
  This is a test of annotated arrivals. It cannot establish the direct
  path, the animal's perception or when it prepared to call.

## Frozen scoring rule

- Fit a discrete-time logistic hazard. At each step use elapsed time
  from b, time since end(b), P, P minus elapsed time, elapsed/P,
  duration of b, counts of A and B starts in [t−11,t−1) s, time since
  the last such A capped at 10 s relative to t−1, and the same A flag
  one P earlier. Earlier activity uses safe calls in the same block.
  Positive times except the ratio enter as log(1 + seconds). Include
  log(1 + nonnegative depth in m), five-second vertical speed and
  pitch in radians. End at the last sensor sample at or before t−1 s,
  use trailing five-sample medians for depth at both endpoints and
  pitch at the last. Use the supplied fs. Underlying tag processing
  and synchronization are uncertain.
- Standardize on training steps (population SD, constant scale one).
  Minimize summed logistic loss plus 2.5 times squared slopes, free
  intercept, following #108. Keep that history forecast fixed. Fit a
  single **nonnegative** addition to its log odds on flagged steps
  only, with the same quadratic penalty, no refit of the intercept.
  Zero means no prediction change. No tuning. Refit without motion as
  a sensitivity on the same pauses.
- Sum log losses through each early window or its first hit. Average
  per eligible pause within date, then equally by date. Hold out full
  development dates in turn. Train on all development dates for the
  other seven once. Give all date scores, cue counts, observed vs
  history-expected hits on flagged steps, misses and a 95% t interval
  across date means. Drop each test date. Also remove the busiest
  development date entirely and refit, keeping the original splits.
  Report empty dates and skip a fit without both outcomes.

- Keep each held-out history forecast and trained increment fixed.
  With seed 548914, rotate all A starts together by a uniform integer
  number of ns per block modulo [first start, last end), 999 times.
  Change only the flag. This tests placement against the same cyclic
  spacing. Edges, activity and phase are imperfectly preserved.
  This rank is a diagnostic, not a causal test.

## Try to break the source assignment

1. Gate the fitted update. Require the second A click **at least
   15 ms before t**, the first two clicks ≥15 ms apart, two valid
   positive IPIs (fields 1, 2, excluding 65535 on the [same
   grids](join_pulse.py)) within 0.10 ms of each other and both
   >0.10 ms on the same side of b's median (≥3 usable IPIs).
   These are click-internal pulse spacings. Keep the original
   denominator and no added odds when evidence is missing. Also
   count the second-click timing requirement alone. This checks
   how much the test depends on one mark and on later annotation.
2. For cued hits check the nearest A mark anywhere on that recorder.
   Within 15 ms, move c's start to its second click and check the
   200 ms advance and 0.2–1 s lead again with the same cue.
   Check b and c medians within 0.05 ms and the cue median >0.10 ms
   from both. Separately require reciprocal single-credit links
   for a, b, c and the cue in one secondary tag and REC, including
   a 0.2–1 s lead on that clock. Neither shape links nor pulse
   separation identifies an animal. Never feed these checks back.
3. On [S04](../SOURCES.md#s04-may-recordings) run the frozen
   no-motion forecast on [the same 13 sheets](join_may.py)
   grouped by the two May dates. Keep A pooled. For each flagged
   pause compare every distinct cue and return on raw mono audio
   with [#108's first-two-click test](early_entry.py) (60 kHz,
   3–20 kHz, ≥16 times median power, minimum within-call waveform
   similarity ≥0.65 and maximum across <0.55). Count full-scale
   samples in those snippets as ambiguous. Report hits and misses.
   This is an acoustic check on different recordings with weaker
   labels. It cannot validate an individual on S19A.

## Decision and reproduction

- Require ≥40 distinct flagged pauses on ≥5 dates in **each**
  panel. With less, call the corresponding comparison inconclusive.
  Require gain ≥0.005 nats per pause on both panels (roughly a
  0.5% geometric likelihood improvement), positive on every date
  omission and busiest-date refit, and strictly above ≥95% of
  rotations in each. Retire the timing boost if it misses the
  numerical criteria with adequate support. If all pass, keep only
  an exploratory timing candidate. Require comparable independent
  source support and positive source-gated scores for an individual
  interpretation. The two May days alone cannot meet that bar.
- Run `python3 -I experiments/join_advance.py "$D" --cases` on
  development first. Freeze before `--later` and `--may`. Use the
  [#1000 inputs](README.md#one-second-joins) plus SHA-pinned S06
  sensor files and [S04 sound](may-audio.sha256). Print each
  scored step, source rows, flag, outcome and both predictions.
  Rebuild the decisive counts and scores separately from the
  source files. Leave these dates spent regardless of direction.

## Development decision before the other dates

[Plan](https://github.com/Waland2/whales2human/commit/0fe96a265b87637bbecf026400c0c79ca9c2b122)
· [scorer](https://github.com/Waland2/whales2human/commit/74b6cf61c1a21fb538ecf0dddbf21ca0609a6e19).
The first command stopped at the nested checksum manifest, fixed
before scoring. No change to the cohort, model or decision.

- 597 pauses, 5,905 steps, 207 early starts. Of 332 flagged steps
  in 126 pauses, 32 hits vs 15.38 expected from history and motion.
  Mean gain +0.006324 nats per pause (date t interval −0.005305 to
  +0.017954). Positive after dropping any date. Without 061b
  (23 hits) and refitting, +0.004667.
- **Retire the boost.** 65/999 rotations matched or beat it. The
  plan permits at most 49. Two clicks by decision time gave
  18 vs 10.29. The pulse contrast left 5 vs 4.91. No cued hit
  linked all four calls on two tags.
- A separate SQL and rational-time reconstruction, direct shifts
  and numerical solution of the score equations reproduced all
  outcomes, flags and the rotation count. Maximum absolute error
  in printed predictions or gains was under 0.000000001.
- Run the planned later and May comparisons without changes to
  determine where the failure travels. They cannot rescue this
  result. No tuning on any dates.

## After scoring, before matching prior and incoming sounds

The held-out **exploratory** replay gave 5 vs 1.46 at 31 steps,
+0.01874, with only 15 cued pauses (40 required). May gave 14 vs
4.38, +0.03439. Only two of 48 distinct cue/return pairs passed
the May waveform comparison. One hit (sw140b clip 13, rows 5→6)
lacked a qualifying second click at prediction. One miss (clip 25,
6→7) had one. The waveform of c is never available at decision time.

The next check addresses this asymmetry. Could one have distinguished
the incoming call from the **prior** wearer sound, without waiting
for c? Check every flagged step with available audio, including
misses. Keep the original forecasts, cohorts and verdict. No new
forecast or choice of threshold by score.

- **Stereo.** [S07](../SOURCES.md#s07-wham-clips) may cover 15
  cued pauses and five hits on 061b under [#748's proposed
  ordering](https://github.com/DenisSergeevitch/whales2human/pull/748)
  of S19A rows 2–219, [as in the opening audit](join_audio.py).
  The timing results, earlier suspected overlaps and
  [lead analysis](lead-runs/checks/stereo.py) are known.
  Require the length check within two samples, check identical
  stereo samples over predicted cue/return overlaps of ≥50 ms
  (allow ±1 ms crop error). Report absence of overlap separately.
  These copies cannot supply a second tag.
- Filter ±15 ms of each of the first two clicks on a, b, A and c,
  using the [opening audit](join_audio.py) 2–45 kHz filter,
  peak within ±0.5 ms, 1 ms snippet and interpolated channel lag.
  Check for full scale and peak summed square amplitude ≥16 times
  the local median. Require the 15 ms delay after cue click two
  and no competing opposite-role mark within 15 ms of either
  opening click by the decision. Require all four preceding
  wearer lags within 2 µs of their median. Check that A's two
  lags agree within 2 µs and are both >4 µs to the same side of
  that reference ([original tolerances](join_audio.py)).
  For hits and misses alike, after prediction check that both c
  lags are within 2 µs of the wearer reference without a competing
  mark. Also count a swap of c and A in the acoustic comparison
  only. A failure can reflect changing angles, multipath, noise or
  a bad mapping. Agreement alone cannot verify an animal.
- **Mono.** Repeat the May waveform comparison on the prior b
  and A for **all** 48 pairs. Require A click two and the whole
  ±30 ms filter window available by t. Give the joint count
  also passing the original A/c screen, specifying whether that
  held at the hit itself. Check the two original examples using
  marked first and second arrivals and local audio peaks. For
  both collections, distinguish any marks already simultaneous
  within 15 ms. Check for intervening wearer marks in other RECs
  on the same S19A tag. No post-outcome filter enters scoring.

## Check the rest of each sound independently of its opening

After the opening comparison, before measuring waveform similarity
on **third and later** clicks. On May 20, clip sw140b_Coda_13,
the sole hit passing A/c had c's first mark 50.403 ms **before**
A's second (48.3 ms by peaks). A looked like b on the first two
clicks (maximum between .871) and c's second mark is within
15 ms of another mark. I have seen the first rows of this sheet
and sw140b_Coda_25, including their summary IPIs. On 061b one
hit and four misses passed the stereo screen, with no swap
passing. I know their timing and opening lags.

The concern is a swap. A might continue the wearer's sound and c
could be the visitor. On **all** 48 May and 15 stereo cue/return
pairs, discard the two clicks used so far. Discard later clicks
within 15 ms of any other row's mark on that recording, or failing
the same power or full-scale screen. Require two surviving clicks
per call a, b, A, c. For each earlier wearer call separately, take
the median of all pairwise waveform similarities to A and to c
using the same mono measure as #108 and the existing stereo
correlation on S07. Count which later call is closer for both
references. Show split votes, exclusions and actual values, without
claiming a classifier or changing credits. Check May summary IPIs
against the same b/c 0.05 ms and A 0.10 ms test in both orders.
These fields may have informed the labels. Do not assume successive
non-wearers have one identity.

Count A2 to c1 margins for all cued hits, including how often c
started first, and flag absolute margins ≤15 ms separately. In a
multi-cue bin report each pair. A negative margin contradicts
waiting for A2 only for the proposed roles and direct marks.
Do not select an alternative gate or optimize a score.

## Final check for a missed or already-started return

On 061b the opening and later-click screens both favored c in
one hit (23/26/27/28) and one miss (214/216/217/218). I know the
timings, the clips' durations, opening lags, third-and-later
similarities and IPI results. Only the miss also passes the
IPI contrast. The incoming clips cover the flagged prediction
bins for both. A single wrong or missed start could change the
interpretation. Audit these two recordings directly. No more
forecast fits.

- Use the first two clicks of each prior wearer call a and b as
  four stereo templates, on the [opening audit](join_audio.py)
  filter. Scan the whole incoming crop, including 0.5 s before
  its anchor, and the two intervening crops 24 and 25 or crop 215
  between a and b (including any overlap with the marks of a or b).
  Check first for mislabeled or earlier events. Score normalized
  stereo correlation at every complete 1 ms position by sliding a
  template. Require ≥0.80 for a template from **each** reference
  call at the same position (allow ±0.2 ms around it). Collapse
  detections within 15 ms. Report earlier matches, coverage, matches
  in flagged bins, and correspondence within 2 ms of marks. In the
  c crop check the known first two clicks as positive controls.
  This can spot a loud lookalike or a failure to recognize a known
  return. Missing, weak or changing calls remain possible. No
  inference of silence. Report the prior pattern of onsets in
  these examples as a check on shared activity.
- Separately verify acoustic results with an alternative decoder,
  independent lag and waveform calculations. Archive all failures
  and stop with the timing verdict and source limits.
