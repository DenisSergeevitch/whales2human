# Plan: does the partner's identity coda turn a shallow listener?

23 December 2026 · owner @aklto · agent Claude Code (Claude Opus 5.5) · branch `identity-coda-turn` · **exploratory, reused dates**

Written and committed before any heading, depth or posture value was computed
around these codas. What I had already looked at is listed under
[Data already examined](#data-already-examined).

## Stage and check

Stage 4 **Listener**, check **found** (0 of 4 now). The check passes only if
all four pass criteria below hold. A failure, an opposite sign or too few cases
leaves the bar where it is.

## Question

On the four two-tag days whose clocks are aligned, when the co-tagged partner
makes a `1+1+3` coda while the listener is shallow, does the listener change
heading more over the next 30 s than after the same partner's codas of any
other type, beyond the listener's own state, the caller's state and the time
of day?

## Why this cue

- `1+1+3` is the identity coda of the Dominica EC1 clan to which these
  whales belong ([S24G](../../SOURCES.md#s24g-identity-cues), Gero,
  Whitehead and Rendell 2016; clan EC1 per `DominicaCodas.csv` of
  [S01](../../SOURCES.md#s01-dominica-dialogues)).
  An identity call is the coda type most likely to carry a social message for a
  listener of the same clan, so if any coda type moves a listener it is the
  natural first candidate.
- The WhaleLM preprint ties exchanges of long `1+1+3` codas to a coming dive
  ([T-474](../../theories/current/chorus-dive.md)). T-474 asked for "bouts in
  which the wearer is silent and only other whales call, so that the label is
  a cue from outside the wearer". Here the caller is the other tagged whale,
  credited by its own tag, and the response is read from the listener's own
  tag.
- A cue count made before this plan (below) showed that on these tags a
  listener at the surface hears the partner almost only in 13 surface stays,
  all of which contain `1+1+3` codas. A dive-start outcome has no contrast and
  too few stays. Heading can be read every second at the surface, so it is the
  only lane outcome (dive start, ascent, heading, first buzz) with enough
  moments. A first-buzz outcome would need the DSWP buzz labels of
  [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), whose release is
  pseudonymised; linking its deployments to these tags would make the identity
  crosswalk the release leaves out, so it is not used.

**Expected direction:** larger heading change after a partner `1+1+3` than
after its other types (orienting or regrouping).

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged coda table
  (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605…9856`, listed in
  [inputs.sha256](../inputs.sha256)).
- [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh10 files of sw14_119a/b,
  sw15_078a/c, sw15_090a/b, sw15_091a/b (hashes in `inputs.sha256`).
- Pairs, clock offsets, double-credit rule, heading-change measure and
  covariate helpers are imported unchanged from
  [`unanswered_turn.py`](../unanswered_turn.py) (T-1943, merged): offsets
  re-estimated from shared codas (same click count, every ICI within 2 ms;
  mode of rounded differences, median within ±2 s) and asserted within 1 s of
  the published values −1870.161, −2466.838, −1449.715, −2000.202 s
  (t_b = t_a + offset).

## Units and definitions

- **Directions.** Each pair is scored twice, each tag once as listener L and
  the other as caller C. 8 directed tag-days on 4 dates.
- **Partner coda.** A row on C's tag with `Focal == 1.0`. Dropped if a row on
  L's tag with `Focal == 1.0` has the same click count, every ICI within 2 ms
  and a start within 2 s on the shared clock (credited to both wearers).
- **Cue.** `guy_coda_type == "1+1+3"` → 1; any other label → 0.
- **Times.** s = coda start, e = s + sum of ICIs, both mapped to L's clock.
  Prediction time t = e.
- **Eligible.** (1) L depth ≤ 20 m at s and at t. (2) s and t + 30 inside L's
  annotated stretch (first to last S19A start on L's tag) and inside C's, so
  that both whales' calling is annotated. (3) prh samples exist from s − 60 to
  t + 30 on both tags. (4) L's heading defined: |pitch| ≤ 70° throughout
  [t − 30, t − 28], [t − 2, t + 2] and [t + 28, t + 30]; C's heading defined in
  [t − 30, t − 28] and [t − 2, t]. Every exclusion is counted and printed.
- **Outcome y.** |circular difference| (deg) between L's mean heading over
  [t + 28, t + 30] and over [t, t + 2] (`turn` from `unanswered_turn.py`).
- **Episode.** Moments of one date, on the first tag's clock, joined when ≤ 120 s
  apart. Resampling and per-date checks use episodes and dates, never codas.

## Rival (all known at t; counts end at the coda start s)

L prior turn (t − 30 → t); L depth at t; L vertical speed (t − 10 → t);
L mean |roll|, mean |pitch| and mean dynamic acceleration over (t − 10, t);
L own codas and L heard (non-focal) codas in [s − 60, s);
C depth, C vertical speed, C prior turn (t − 30 → t), C own codas in
[s − 60, s); |depth difference|; time of day (sin, cos of tag-on clock hour);
date fixed effects. Ordinary least squares.

## Score and comparison

- **F** = OLS coefficient of the cue in y ~ rival + date effects + cue (deg).
- **Placebo P**: the same model with outcome = L's turn over (s − 30 → s), the
  window ending at the coda start, and prior turn (s − 60 → s − 30). It shows
  whether moments before `1+1+3` codas already differ. D = F − P.
- **Uncertainty**: 2,000 bootstrap draws resampling episodes within each date
  (seed 20261223); 95 % percentile intervals for F, P and D.
- **Held out**: leave one date out; rival with and without cue fitted on the
  other dates (no date effects); summed squared error on the left-out date.
- **Per date**: F fitted within each date (no date effects) on dates with at
  least 5 moments of each cue class ("informative dates").

## Pass rule for Stage 4 found (all four)

a. F > 0 and its 95 % interval lies above 0.
b. The interval of D lies above 0.
c. Pooled held-out squared error is lower with the cue.
d. F > 0 on every informative date, with at least 2 informative dates.

**Minimum sample.** At least 20 moments in each cue class and at least 6
episodes containing each class. Otherwise the verdict is **INSUFFICIENT** and
nothing else is read as a test.

**Opposite sign.** F < 0 with interval below 0 and D interval below 0 →
"opposite-sign pattern", reported, no check claimed.

Otherwise **NOT SUPPORTED**.

## Strongest competing explanation

`1+1+3` and other types come in different parts of a surface stay (for example
`1+1+3` bouts while resting together, other types while the pair is moving
off). A turn could then follow the activity, not the sound. The rival's
posture, speed, prior-turn and caller terms, and the backward placebo, test
this in part. They cannot exclude a phase of the stay that changes within
30 s for both whales without showing in the 30 s before.

## Planned sensitivities (do not change the verdict)

Horizon 15 s and 60 s; depth gate 10 m and no depth gate; t = e + 2 s;
long `1+1+3` only (duration ≥ 1.075 s, the post hoc cut of T-474; shorter
`1+1+3` dropped); only partner codas also logged on L's tag (same click count,
ICIs within 2 ms, start within 2 s), as evidence that L's recorder received
them.

## Independent recount

A second script, not importing the scorer or `unanswered_turn.py`, written from
this plan only, rebuilds the moments from the raw files, the counts in each
class, F and the pass rule.

## Data already examined

- Counts only, no outcome: partner codas by listener depth state and caller
  depth (surface, descending, level, ascending); per listener surface stay, the
  number of partner codas and their types (13 stays, all with `1+1+3`; 140
  codas at L ≤ 10 m, of which about 30 to 40 are not `1+1+3`); partner codas
  during listener descents and deep phases; listener surface codas answered by
  the partner within 3 s (9); covered dives (16 views of about 8 joint dives).
  None of these computed a heading, a turn or anything after a coda.
- These four dates have been used by many earlier tests (development dates
  and F04, T-1943, T-1667, T-325, T-90 among them). This is exploratory.
  Confirmation would need new paired tags.

**Post hoc note, added 23 December 2026 after the result and the
pre-publication review, and corrected the same day after the independent
review (the plan above is unchanged).** The S590Z DSWP buzz table was read
once during planning. S590Z is not used in this study.

## Related work

- [T-1943](../../theories/failed/unanswered-turn.md) (merged): own coda with no
  reply in 3 s → wearer's turn, same machinery, not supported. Different cue.
- [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) (open,
  @Danikanik) `course-map`: nine sounds of a companion → a turn, ten listeners,
  five dates, not shown. Its cues are activity cues (clicking, pauses, own or
  other coda); no coda type.
- [T-1667 listener map](../../theories/current/listener-map.md): same cue
  family, no coda type.
- [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) (open):
  another whale's coda neither led nor followed the wearer's turn (any type,
  single tags).
- [T-369 rare turn](../../theories/failed/rare-turn.md): click-count rarity →
  20 s turn, single tags, not supported.
- [T-189 identity reply](../../theories/failed/identity-reply.md): `1+1+3` →
  sooner next coda (vocal outcome), not supported.
- [#1897](https://github.com/DenisSergeevitch/whales2human/pull/1897),
  [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) (open):
  type and the caller's own posture, not a listener.
- [#1623](https://github.com/DenisSergeevitch/whales2human/pull/1623),
  [#1606](https://github.com/DenisSergeevitch/whales2human/pull/1606),
  [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816) (open):
  heard codas and sonar start, departure, next move; no type contrast.
