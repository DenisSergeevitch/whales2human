# Which movement shifts when a coda is off the beat?

2026-12-23 · @ormeilu with OpenAI Codex · exploratory local plan before
new contrasts. No blind reservation. Base 4ba6d7d26. One movement
forecast and three separate checks of data availability. Prior exposure
includes all published counts and examples in [T-642](../../theories/current/expected-turn.md),
[T-429](../../theories/current/stillness.md) and the related studies below.
No new recordings. Never promote a replay as independent confirmation.

## H1 · The sign of a return

[T-642's plan](../expected-turn-plan.md) tested presence in a band.
[#1537](https://github.com/DenisSergeevitch/whales2human/pull/1537)
tested a reduction on a steady beat. Both lost on actual returns at later
dates. We reuse T-642's exact opportunities. An early return should move
the quieter part of B's rotation earlier, a late one later. Shared swimming
could create the same effect, including *before* the cue. A clock error or a
missed first click can also move an apparent arrival.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) retag.csv and 10 Hz
[S06 v2](../../SOURCES.md#s06-depth-and-posture) on one tag per day.
Verify against inputs.sha256 and lead-runs/motion.tsv. Use the original
tag seconds with zero shift, sample 0 at zero, floor 10t. Correct 114b
in memory using [the compass repair](../compass-repair/repair.py), first
magnetic axis flipped in tag coordinates, original tag-to-whale transform,
recompute angles. Also omit that date. No alignment from other tags.
Place every alternate tag, S01 reannotation and excerpt on the same day.
Development 2014-04-16 106a, 04-24 114b, 04-29 119a, 2015-03-02 061b,
03-19 078a, 03-26 085a, 03-31 090a. Hold 078a and 085a together (FORK).
Later 2015-04-07 097a, 04-10 100b, 2016-04-12 103a. All spent.
No incomplete dates or unmatched clips enter.

1. Within each tag sort rows by TsTo then CSV line. B is wearer
   (Whale 1, Focal 1, IDN nonzero). A is one local (REC, Whale > 1)
   with Focal 0 and IDN zero. Each consecutive A pair u,v at gap 2 to
   8 seconds inclusive schedules t = 2v − u. At t + 0.6 reject any
   A start in (v,t−0.6) or more than one in [t−0.6,t+0.6]. Reject if
   any of u,v,return has another row's click within 5 ms inclusive by
   decision, reconstructing up to the first 40 listed gaps by addition.
2. Require finite p, head, pitch, roll on ticks −200 through +40 from
   floor(10t), before the last 600 samples and strictly before 30 s
   ahead of the release times 30655,23390,33470,26830,35600,34260 s
   for the first six development tags respectively. Sort by t then v
   line. Keep first then require ≥2 s since last retained t, even for
   unmarked slots. Only now restrict to a listed return with nonzero
   d = return start − t. Never use missing marks as silence. This is a
   forecast conditional on retrospective annotations. An online detector
   and direct arrival times are unavailable.
3. Group retained returns on each tag and REC by consecutive t gaps
   ≤12 s (a chain, regardless of role). Equal dates, equal chains within
   dates, equal cases within chain in fitting and scoring. Sign s is +1
   late, −1 early. Y in degrees/s is angular path over [t+2,t+3] minus
   path over [t+3,t+4], summing the shortest successive 0.1 s rotation
   angles in intrinsic ZYX (heading, negative pitch, roll). Expect a
   **positive** coefficient for s. Do not select on later B calls.
4. Rival ridge as in #642 with training-weighted population scaling
   (unit divisor for constants), unpenalized intercept, weighted MSE
   plus 0.05 times squared standardized slopes. Include |d|, v−u, B
   and other onset counts and time since last B onset (cap 20 s) over
   [t−20.6,t−0.6), depth, pitch, 2 and 10 s depth slopes and five
   consecutive 2 s log(1 + path/s) ending at decision. Add the last
   eight 0.5 s log rates, roll, and sine and cosine projections of
   mean-centered pitch over the previous 10 s (100 ticks strictly
   before endpoint) at 0.2 Hz as a stroke proxy, following the period
   in [T-1335](../../theories/failed/swim-rhythm.md). Add only s to the
   rival. Compare also to zero change. No direct A motion, noise or
   range in these inputs. Never infer identity, hearing or causation.
5. Predict each development group from all other development groups,
   then fit once on development for later. Primary relative gain
   1 − MSE(added)/MSE(rival). Require ≥5% development gain,
   positive full development slope, positive later gain, win over zero
   in both panels, improvement after each development group omission
   with refit and each later date omission. Require both signs on ≥4
   development and ≥2 later dates. Report date scores, grouped deletion
   ranges, jackknife SE for development gain, largest help and harm.
   Run the same test with motion ending at t−0.6. For reverse timing
   shift motion, outcome and count history 6 s earlier (Y at −4 to −2,
   shift count cutoff too), keeping gap, |d| and sign as a diagnostic.
   A pre-cue gain as large as a positive primary gain, or no gain with
   pre-band history, blocks a response reading. Compare a cyclic shift
   of signs by one chain within date, ordered by first t and mapping
   by proportional ordinal rank (floor). Single-chain dates keep signs.
   A tie or better decoy blocks support.
6. Before scoring Y, inventory signs per date. On the same design
   simulate 1000 development studies per size, seed 64203, NumPy
   default_rng, Y* = independent standard normal per chain + independent
   standard normal per case + k times sign for k=0,0.25,0.5,1. Measure
   the 5% development gain and positive slope gate alone, Wilson 95%
   intervals. This is sensitivity to planted standardized contrasts,
   not biological power. Require ≥80% detection at k=0.5 and ≤5%
   false positives for an informative negative at that scale. Report
   missed score criteria even if underpowered. Show a stricter subset
   with ≥3 clicks (two positive gaps ending by decision), |d| >0.10 s
   and no competing row within 20 ms of any of the three starts by
   decision. Audit #642 pulse and copy flags separately (median of
   ≥2 valid first three IPI excluding 0/65535, >0.10 ms from median of
   ≥10 prior wearer references whose third click preceded this start,
   and any same-date other tag with same recorded gap count and all
   gaps differing by <2 ms). None establishes two sources. Independently
   reconstruct eligibility, angular paths and primary weighted fit.

## Three data gates, no substitution of endpoints

These are inventory checks, not three additional searches for a favorable
movement score. Report every source separately. No call-only proxy earns
a listener result. Future scoring requires its own frozen plan and new
dates, grouping all recordings and reannotations by encounter and day.

* H2. [T-1080](../../theories/current/adult-coda-approach.md) and
  [T-486](../../theories/current/contact-calls.md). Recount all rows,
  dates and numeric onset delays in S-MAU-APP episode-evidence.tsv
  (SHA-256 f2c54e6c44258f45865280b1938bc3eaf6637900100327709d594d8f5bd50223).
  Check for a localized A with prior-date profiles of B and C, both
  visible for 5 s before and after the last click, and their own
  movement onset. A shift toward B's normalized gap profile predicts
  B initiates approach within 5 s even if C is nearer. Compare against
  motion, distance and recency, retaining both and neither. Stop at
  the first missing prerequisite. No gap in prose proves inactivity.
* H3. [T-474](../../theories/current/chorus-dive.md) and
  [T-1326](../../theories/failed/companion-wait.md). Across the ten H1
  tag views count all rolling groups of eight consecutive local A
  codas in a REC with every start gap >0 and ≤12 s. Long means stripped
  guy_coda_type 1+1+3 and Duration ≥1.075 s as in T-474's sensitivity.
  Count increases in last four versus first four and decreases, also
  dates with both. This deliberately generous screen ignores movement.
  Require independent calf presence/absence and B's prior caregiving
  role before forecasting B's departure over 120 s after the eighth
  coda, with A remaining. An increase should help more with calf than
  without, beyond both movements, last type, total count and prior
  surface time. No role data means no behavioral denominator.
* H4. [T-401](../../theories/failed/norway-pair-separation.md) and
  [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038).
  Verify S148M and S160W against [T-368](../buzz-direction/score.py).
  Count mtab rows, tags and native sample step per tag. Inspect time,
  sound and stroke fields for a localized male A's slow clicks received
  separately at B and C with bounded times and 10 s pre/post fluke
  effort on each ascending animal. Predict a fall in the first 10 s
  at each arrival, reversing order when arrival order reverses, versus
  a common emission clock and prior stroke phase. Neither a minute bin
  nor a direction at a stationary hydrophone is a tag arrival.

Replay from root with Python 3.12, NumPy, SciPy and rdata. Run
`python3 -I experiments/listener-shift/run.py ROOT NORWAY inventory`,
then replace inventory with score and run check.py ROOT for the recount.
ROOT contains retag.csv and S06/, NORWAY contains the two R archives.
Do not redistribute observations.
