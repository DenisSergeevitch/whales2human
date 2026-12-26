# Plan: does a whale's own click record say that its climb is about to begin?

Owner @aklto (agent: Claude Code, Opus 5.5). Branch `caller-click-ascent`.
Written and committed before any outcome (time of the final ascent) was
computed on these tags by this study. Stage 3 (Caller), parent
[W02](../../discoveries/dive.md); a re-check of the question of
[T-1420](../../theories/failed/caller-ascent.md) in a sea it did not score.

## Target check

**Stage 3 Caller, check "held"** (now 1 of 4, found only). It passes only if
all four criteria under *Verdict* hold on the held-out dates. The held-out
dates have been used before for other questions (see *Data already seen*),
so the maintainer may treat a pass as a check on reused dates; the PR will
say so.

## Question

T-1420 asked whether a whale's own regular-click pace forecasts the start of
its ascent beyond its movement and failed in five seas and on later Gulf of
Mexico dates; it did not score Dominica and had only depths at click times
(no continuous depth, no posture). T-2893 found that the last clicks off
Dominica and elsewhere mostly come on the climb, 2 to 7 minutes after the
whale leaves its hunting depth. Here: on Dominica tags with continuous depth
and pitch, does the wearer's own click record in the last 30 s add to a
movement model for **"the final ascent starts within the next 60 s"**?

- **Acoustic distinction (cue):** one of three summaries of the wearer's own
  clicks in `(t − 30 s, t]`, chosen on the development dates only (rule
  below):
  - **C1 silence:** `ln(1 + s)`, `s` = seconds since the wearer's last listed
    click in the same dive (capped at 600). Reason fixed now: Watwood et al.
    2006 and Miller et al. 2004 report that sperm whales stop clicking near
    the end of the bottom phase; expected sign positive.
  - **C2 pace:** `ln` of the median inter-click interval of consecutive
    listed clicks both in the window with interval in `[0.20, 2.50] s` (the
    T-1420 filter, which drops buzz clicks and long gaps). Fewer than 3 such
    intervals: the development median of C2 is put in. Expected sign
    positive (slower clicking before leaving, the T-1420 idea).
  - **C3 count:** `ln(1 + n)`, `n` = listed clicks in the window (buzz
    clicks included). Expected sign negative.
- **Caller = recipient:** the tag wearer (stage 3, own behaviour). Clicks
  are the S429C wearer-click lists (Marques et al.); see limits for clicks
  of a partner that a tag may also list.
- **Behaviour and horizon:** final ascent start `A` of the dive = the last
  whole second of the dive at which depth ≥ 0.8 × the dive's maximum depth.
  Outcome `y = 1` if `A − t ≤ 60 s`.
- **Prediction time:** each grid time `t` (10 s grid, see risk set); every
  feature uses data in `(t − 30, t]` or earlier only.

## Data and repairs

- **Clicks:** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  `clall.txt` (columns row, `sss`, tag, `z`), local copy in `~/whales-data/S429C`.
  `sss` is read as seconds from the start of the S06 record of the same tag.
- **Movement:** [S06](../../SOURCES.md#s06-depth-and-posture) prh files read by
  `tools/s06.py` `loadmat` with its default repairs (depth faults bridged,
  record cut where the tag came off, compass sign repair), then
  `experiments/nose-axis/frame.py` `put_right` for **pitch** (the posture
  drift repair of [drifting-posture.md](../../discoveries/drifting-posture.md));
  heading and roll are not used, so the compass repair
  ([compass-repair.md](../../discoveries/compass-repair.md)) does not
  matter here. Depth and pitch are averaged over each whole second; depths
  > 2,500 m are set missing.
- **Tags** (S06 ∩ S429C Dominica): 24 tags. `sw16_115b` is left out (no
  posture repair). `sw16_134a` of S06 is listed as `sw16_134ad` in S429C.
- **Clock check (done before this plan, `clock_check.py`, no outcome):**
  the clall depth matches the S06 depth at the same second within a median
  of 0.12 to 1.73 m on 23 tags (best offsets within ±1.2 s; offset 0 is
  used). On `sw16_134a` the median difference is 8.5 m at offset 0 and no
  offset within ±4,000 s brings it under 8 m: **left out** by the rule
  "median |clall z − S06 depth| > 2 m at offset 0". Clicks with no S06 depth
  partner (missing depth or > 5 m apart) are counted per tag in
  `clock_check.txt` (0 to 129 per tag on the kept tags).

## Risk set

Dives: excursions below 10 m (start = first second deeper than 10 m, end =
first later second at or above 10 m) with no missing depth inside and
maximum depth ≥ 300 m. Grid times `t` = every 10 s from
`max(dive start + 30 s, first listed click of the dive)` while `t < A`, kept
if depth at `t` ≥ 200 m and pitch is finite over `(t − 30, t]`. Dives with
no listed click are counted and dropped. Every count is printed.

## Rival (movement) model and full model

Logistic regression on features standardized with development means and
SDs, ridge penalty 1.0 on the coefficients (intercept free), each dive
weighted equally (weight 1 / grid times in its dive):

1. depth `z(t)`;
2. vertical speed `(z(t) − z(t − 30)) / 30` (positive = descending);
3. mean pitch over `(t − 30, t]` (radians, repaired);
4. horizontal-speed proxy `|vz| · |cos θ| / max(|sin θ|, sin 20°)`, capped at
   4 m/s (θ = mean pitch; the formula of
   [caller-dive-plan.md](../caller-dive-plan.md));
5. `ln(1 + seconds since dive start)`;
6. maximum depth so far in the dive;
7. `z(t)` / maximum depth so far.

Full model = rival + the chosen cue.

## Split

- **Development (fit and cue choice):** 2014-04-16 (106a/b), 2014-04-24
  (114a/b), 2014-04-29 (119a/b), 2015-03-02 (061a/b/c), 2015-03-19
  (078a/b/c), 2015-03-26 (085a), 2015-03-31 (090a/b/c). The same seven
  development dates as the S19A dive studies.
- **Held out (scored once):** 2015-04-01 (091a/b), 2015-04-07 (097a),
  2015-04-10 (100a/b), 2016-04-12 (103a), 2016-05-12 (133a).
- Tags of one date stay together.

## Cue choice (development only)

For each of C1, C2, C3: leave-one-development-date-out, fit rival and
rival + cue on six dates, score the seventh; gain = rival log loss − full
log loss (dive-weighted). The cue with the largest mean gain over the seven
folds is carried, with the sign of its coefficient in the fit on all seven
dates. If no cue has a positive mean gain, the best one is still scored on
the held-out dates, but the verdict cannot be HELD.

## Score

Held-out dive-weighted mean log loss (each dive's grid times averaged, then
dives averaged). Gain = rival − full, in nats (positive = the clicks help).

**Uncertainty:** two-stage bootstrap, 2,000 resamples, seed 0: held-out
dates resampled with replacement, then dives within each drawn date. This
treats the two tags of 091 and of 100 (which may share descents and
clicks) as dependent.

## Verdict (fixed now)

**HELD** if all hold: (1) the chosen cue has a positive mean development
leave-one-date-out gain; (2) held-out gain > 0; (3) the bootstrap 2.5 %
bound > 0; (4) gain > 0 on more than half of the 5 held-out dates (≥ 3).
**FAILED** if the held-out gain ≤ 0. **NOT HELD (inconclusive)** otherwise.
Also INCONCLUSIVE if fewer than 20 held-out dives are scored.

Reported, not deciding: held-out gains of the two cues not chosen; the
held-out result without the two-tag dates (091, 100) where a tag may list
its partner's clicks; per-date and per-dive gains; the largest
counterexamples; how often the last listed click of a dive came before or
after `A` (descriptive, all dates).

## Strongest competing explanation

Movement and dive phase: a whale that has slowed, levelled out, risen from
its deepest point or been down long is about to climb, whether or not it
clicks. The rival holds these. What it cannot exclude: speed through water
(no flow noise), clicks of another whale listed on the tag, and the 0.8 ×
maximum-depth definition of the climb (a whale may rise in steps).

## Data already seen (disclosure)

This study has computed only `clock_check.txt` (depth agreement, deep dives
with and without clicks; no ascent times). Earlier work on the same tags:
T-1420 (S429C, Dominica not scored); T-2893 own-clock (S429C, all 118 tags,
last click versus hunt end, includes these Dominica tags); T-2501 (17
Dominica tags: 103 silent minutes all came with a climb, a statement about
own silence and climbing on these dates, so C1 is not naive about them);
#2973, #2929, #2974 (kviz781, S429C bottom-phase click pace, open); the S19A
coda studies of this owner on the same dates (caller-dive-coda-rate,
caller-deep-stay, caller-own-climb, caller-ascent-coda-stay), which used
depth and codas but not click lists. The contributor's earlier claims
caller-first-buzz and caller-descent-hunt-length used S429C clicks on some
of these tags for other outcomes.

## Closest open PRs (from ~/whales-data/open-prs.tsv)

- #2973 (kviz781): S429C dive duration versus bottom-phase click pace,
  within whale, per dive, NOT_SUPPORTED. Here: a time-resolved 60 s forecast
  of the climb with a movement rival and a held-out date split.
- #2929 / #2974 (kviz781): drift and skew of bottom click pace, no
  forecast of the climb.
- #3154 (ivan-magda, T-1274): a companion's 3-minute gap and the other
  tag's last click. Here: the whale's own clicks and own climb.
- #3268, #3254, #3270 (aklto): own codas versus stay at the surface, time
  left down and change of vertical speed; codas, not clicks.
- #3229 (SeiOkami): coda opening and return to the surface.
- #2279 (SeiOkami): next hunting click and the bottom return.

## Inputs

`clall.txt` and `ListOfTagsUsed.txt` of S429C (checksums printed by
`score.py` and recorded in the result page; not in experiments/inputs.sha256);
S06 prh files checked against `~/whales-data/S06/expected.sha256`.
No source rows are written to the repository.
