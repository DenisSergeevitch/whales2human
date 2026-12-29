# Does an earlier return to search predict a larger turn by another whale?

27 December 2026 · @thread-of-ariadne with OpenAI Codex · exploratory

A hunting buzz ends on A. In **both** arms ordinary clicking follows.
Once three seconds of that train are on record, does having reached
them by 10 s rather than after 10 but by 20 s improve the
forecast of how far B changes heading over the next minute?
An early return could accompany a change in the patch worth tracking.
Both whales could already be manoeuvring around the same prey.

[The closest test](../../theories/failed/search-return.md) compared a
generic return with its absence on different, Dominican tags, while
[#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
moved B toward A's course after a buzz on these same six Norwegian
groups plus 241. A larger **unsigned** turn after an earlier return,
given that a buzz and a return occurred, would distinguish timing from
mere presence or a common course. Compare
[within-buzz rate](../../theories/failed/rate-direction.md) on 182/186,
[acceleration](../../theories/failed/paired-effort.md) on all six,
[post-buzz gaps](../../theories/failed/s299r-post-buzz-pause-vs-buzz-dur.md)
and [forecasting B's own return](../../theories/failed/search-after-chase.md).
This is a new contrast on spent records. It can retire a forecasting rule.
No unused encounter or translation milestone is claimed.

I read the [listener guide](../../theories/current/listener-summary.md),
LOG, SOURCES, open PRs, [requests and refusals](https://github.com/DenisSergeevitch/whales2human/issues/1062),
the overlap register and [known faults](../../tools/known-faults.csv).
I examined earlier results, clocks, wear and exposure metadata, single-tag
return delays and rough cue support on overlapping grids. Many RC labels
at a buzz end last a fraction of a second. I chose three seconds plus
listed clicks to avoid counting such fragments, and two ten-second windows
with support on several dates. No new heading outcomes examined.

## Recordings and clocks

Verify both inputs before reading. Use only primitive vectors from
[Burslem, Miller and Isojunno, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
OSF g698z v1, CC BY 4.0, `experiment_clean.RData`
SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`,
and local [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
`clall.txt` from supplement f35af43, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Credit Teloni and colleagues, the Andenes and 3S field and acoustic
teams. Follow the [deployment](../../SOURCES.md#s95t-norway-deployment-clocks)
[records](../../SOURCES.md#s101t-paired-tag-times) and
[double-tag check](../../SOURCES.md#s164f-double-deployments) for distinct
wearers. Same encounters as other releases including S148M, S299R,
S160W and S300F. Never split a date, overnight continuation or tag pair.

| UTC on archive clock | A → B, both ways except where shown | Main concern |
| --- | --- | --- |
| 18–19 Jul 2005 | sw05_199a → b → c → a only | Common time offset, compasses unchecked |
| 1–2 Jul 2017 | sw17_182a/b | Likely common north bias, cancels in a within-tag change |
| 5–6 Jul 2017 | sw17_186a/b | Possibly tens of kilometres apart |
| 1–3 Sep 2019 | sw19_244a/245a | Widely separated, no 244a click list |
| 12–13 Sep 2019 | sw19_255b/c | Possible 12 s clock difference |
| 16–17 Sep 2019 | sw19_259a/b | Uncertain clock on a |
| 29–30 Aug 2019, separate | sw19_241b → a only | Close pair, missing minutes for b |

Use [#3375](../../theories/current/buzz-key.md)'s event ind = aud_deploy =
Deploy, FC = 1 for BUZZ and RC, positive finite duration, including
repeats. Start at GMTtime, end at start + duration. Round absolute
times to nearest ms, ties to even. For each event use the recording
origin GMTtime − sfromtot, constant to 1 ms within tag, for S429C
elapsed sss. Use the first event in file order for each tag's origin.
Round origin and finite sss separately to ms, sort and
deduplicate times per tag. No pressure or attachment-time alignment.
Use mtab_all datetime as minute start. Exclude all other tags, including
repeat devices 248/250 and bad depth on 255d. See
[#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
for heading limits and [#3404](../paired-effort-plan.md) for the trio.

## A decision without its answer

1. At every end t of a B row, including the last, set A's acoustic
   cutoff c = t − 15 s. Use eight consecutive 60 s B rows through t,
   five A rows through the latest end u ≤ c with c − u < 60 s. Use times in seconds
   unless stated otherwise.
   Require audits = 1, matching deployment, sfromtot through
   sfromtot + 60 inside [tagon, tagoff], finite depth_mean (m),
   head_mean and pitch_mean (radians), positive finite odba_rms.
   On each last row require depth ≥100 m and |pitch| ≤60°.
   Use [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)'s
   exposure screen. Stop at the first row end ≤ t outside Baseline
   on **any** included tag of that group. Reject SON > 0 or nonempty
   UPAS on any such tag with end in [t − 3600, t]. Missing UPAS
   counts as empty. This cannot exclude lingering effects.
2. Select the **latest** A buzz end e in (c − 80, c − 20] s,
   breaking ties by latest start. Require start ≥ u − 300 s.
   Reject another A buzz start in [e, e + 20) and any B buzz
   completed by t matching both boundaries within 1 s (#3404).
   Never fall back to another buzz.
3. Starting at e, find the first A RC start r with at least three
   seconds of that interval observed by e + 20 s. Require a triplet
   of consecutive A list times in [r, r + 3 s) with both gaps
   >250 and ≤2,000 ms. Do not retry a later interval after a miss.
   C = 1 if r + 3 ≤ e + 10, else 0. Both arms have positive evidence.
   A missing label, short list or missed triplet cannot establish
   silence. The listed triplet checks timing on the same instrument.
   The two products can share errors and a third animal can be audible.
4. Only after issue, score the absolute shortest arc (0–180 degrees)
   from B's mean heading in [t − 60, t) to its mean in [t, t + 60).
   Require a B target row at t with wear, audit, matching deployment
   and finite heading. Lose follow-up if **any** included row overlapping
   the target on any tag is outside Baseline or sonar flagged, including
   one underway at t. Count losses by C. No target depth or acoustic test.
5. For 241b as A only, use the same event rules, replace u by c,
   require [c − 300, c] between its first SOA start and last EOA start.
   Stop at the first SON start (lose a target crossing it). Use 241a's ordinary
   exposure and wear screen. Omit A movement columns **also in training**
   for this comparison only. Report separately, never train on 241.

These are retrospective annotations, possibly made with later context.
Only prefixes of RC intervals are needed. No next label or whole RC
duration enters a predictor. A 15 s buffer allows some travel time,
without proving arrival. No waveform resolves direct paths, masking,
competitors, echoes or who heard a particular sound. The outcome is a
different animal's instrument reading. Abstain on hearing in every case.

## Same cases, three forecasts

Leave one entire main group out. Fit on all scored rows in the other
five, each training row once. Apply the six-group fit to 241. Use
ordinary ridge with free intercept, training means and population SDs
(drop SD < 1e−9). Minimize mean squared residual plus 0.1 times sum
of squared slopes. Clip predicted degrees to [0,180] and probabilities
to [0,1]. No tuning.

* **B** uses the last five B rows. For each of depth, pitch in degrees
  and natural log odba_rms use last, last minus penultimate, last minus
  first and five-row mean. Use last signed turn (wrap into [−180,180)),
  its absolute value and mean absolute turn over the four transitions.
  For both 60 and 300 s ending at t include count of completed BUZZ
  ends (left open, right closed) and RC seconds (length of the union
  clipped to that window). Add sine and cosine of UTC time of day
  at t with a 24 h period.
* **Shared** adds the same movement variables for A through u, absolute shortest-arc
  heading and absolute depth differences between last rows, and A's
  four acoustic variables through c. Add t − e, index buzz duration,
  count of ends in the selection minute and B's buzz count in the same
  minute. Use seconds for times. Thus the comparison knows a pursuit
  ended, when, both recent search loads and that regular clicking
  followed. For 241 drop both between-tag differences with A movement.
* **Timing** adds 10° × (C − p) to the clipped shared forecast and
  clips again. Fit p for C by the same ridge using shared predictors.
  Thus an unexpectedly early return raises the forecast. This tests a
  fixed useful difference on the scale of a modest course correction
  without estimating its sign on these answers. Also report training
  mean and last absolute B turn as simple benchmarks.

## What could this study detect?

Compare mean squared errors in degrees squared, average within group
then equally across groups. Gain is 100 × (1 − timing/shared).
Require ≥0.5% saving (the [T-496](../search-return/plan.md) scale),
lower error than B and training mean, positive saving in at least
four groups and overall after each full group deletion and refit.
Require six groups, ≥5 scored examples of each class in at least
four groups and ≥100 per class overall, else inconclusive.
A 10° contrast with perfect calibration, balanced arms and no clipping
can buy 25 square degrees per case, enough for this screen at a
hypothetical shared RMSE of 50°. At 10% early it buys only 9. Six
independent fair signs could all agree with probability 1/64, five
after a deletion with 1/32. The actual folds share training, dates
need not be independent and detection rates are unknown. This is a
check on scale and feasibility only. Proceed for predictive loss on
reused observations, with no power or absence-of-response claim.

## Try to break it

* Rotate C circularly within each ordered pair sorted by t. Draw one
  independent offset including zero per pair per draw, in alphabetical
  A order, positive moves toward later rows. Use NumPy default_rng(429),
  999 draws. Refit p for each and require (1 + number gaining at least
  as much as observed)/1000 ≤ .05. This is a timing comparison, not
  an exchangeability guarantee. Report all group gains and the range
  of refitted deletion gains as sensitivity to encounter composition.
* Repeat the score for B's change **ending 120 s before t**, using B
  history through t − 180 s instead of t, also for the between-tag
  differences. Keep A, t, the two counts in the selection minute and
  the chosen cases fixed. This is a reverse-time check for shared
  movement, not a forecast. Require a larger gain on the real target.
* As separate challenges, measure gain on subsets of held-out primary
  predictions with (i) last absolute B turn ≤30°, (ii) no B buzz end
  in (t − 120, t], (iii) finite absolute target pitch ≤60°, (iv) both
  lists present and no plausible copy. Count a list as present if the
  tag has a finite time anywhere in the file.
  A possible copy is any qualifying
  A triplet whose three times agree with three consecutive B times by
  t after aligning first clicks within ±15 s (absolute residuals ≤10 ms
  on the other two). Also rebuild and refit with a 30 s buffer replacing
  15 s, and separately without the triplet requirement to quantify
  list selection. Report all these gains, even if the primary fails.
  For subset comparisons keep the original predictions in both arms.
  Do not select or refit on the subsets.
  Use only represented groups for subset means. Report 241 separately.

If sample support suffices, retire the fixed rule on a failed primary loss, group or
rotation criterion. If those pass, require the reverse-time check and
positive gains in challenges (i)–(iv) and with the longer buffer, each
on at least four groups, to retain a candidate. Otherwise call it
inconclusive. A close-pair claim would additionally need a benefit
with ≥10 cases per arm on 241. The inventory suggests too few late
returns there. No outcome on 241 can rescue a failed main result.

Run `python -I experiments/return-latency-turn/score.py RDATA CLICKS`.
Report stage losses, early / scored by group, squared errors, wins,
ties and misses against shared, and individual counterexamples.
Independently rebuild the keys and forecasts from both inputs and
test that deleting later evidence leaves issued predictions intact.
