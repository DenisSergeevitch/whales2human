# Plan: does the onset-join excess transfer to the 2018 May tags?

Frozen before scoring. Status: **exploratory transfer check** (see "Data already seen").

## Question

On the 2014–2016 Dominica tags, other voices start a coda in the first
second after the tag wearer starts a coda more often than at other
moments. Our own S19A run (local result `auto-20261221-0519`, not yet
submitted) found 275 such starts against 154.1 expected under rotation (1.78×),
and an own-calling-cycle hazard ratio of 2.04. #104 reported the related
overlap excess (1.77×, about 1.4× within bouts) on the same recordings.
Every earlier estimate comes from the 2014–2016 deployments, and the
dominant tag (sw061b) drives much of it.

**Does the same, unchanged rule hold on independent encounters: the
May 2018 tags sw140a, sw140b (20 May 2018) and sw143a (23 May 2018) in the
[S04](../SOURCES.md#s04-may-recordings) worksheets of Gubnitsky et al. (2025)?**
These are other whales on other days, annotated by a different team
with a different method. No upstream PR uses S04 to test the onset-join
excess.

- **Acoustic distinction (cue):** onset (first click) of an annotated
  wearer coda (`Focal` = 1).
- **Prediction time:** the cue onset `s`. Nothing after `s` is used to
  build the window. The outcome is in the future.
- **Caller:** tag wearer. **Recipient:** any non-wearer voice
  (`Focal` = 0). The worksheets do not separate non-wearer voices.
- **Behavior and horizon:** a non-wearer coda onset in `(s, s + 1 s]`.
  The window was fixed on S19A and is not tuned here.
- **Unit:** cue window (a case) and non-wearer onset (an event), within
  a worksheet (clip). Counts are reported per clip, tag and date.
  Cases are not animals. Two dates, three tags.
- **Expected direction:** O / E > 1 (more onsets after a wearer onset).
  A deficit is not support.

## Data and eligibility

- Inputs: the 27 S04 first-sheet worksheets listed in
  `experiments/inputs.sha256` (SHA-256 checked). Clips sw140b 19, 21 and
  26 are not used (overlapping views, repository rule).
- Columns: `Coda size` (col 0), `Focal` (col 1), `IPI [ms]` (col 3),
  click arrival times in seconds from col 4 onward (`ToA`).
- **Sheet exclusion:** a sheet whose `Focal` column contains any value
  other than 0 or 1 (e.g. blank) is excluded as a whole (roles unknown).
- **Row exclusion:** a row whose coda size differs from its number of
  listed arrival times, or with fewer than 2 clicks, is excluded (end or
  onset unknown).
- Rows are sorted by onset. Times are exact binary fractions of the stored
  doubles (Python `Fraction`).
- **Dates:** S04 has no date column. The date is the tag's day of year
  (DSWP naming, e.g. sw061b = day 61 = 2 March 2015). The scorer checks
  this convention against the S19A `Date` column for every S19A tag and
  aborts on any mismatch. sw140 = day 140 of 2018 = 20 May, sw143 = 23
  May, matching the S04 source record.
- **Observation span of a clip:** `[S0, S1)`, with S0 the earliest and S1
  the latest annotated click of any row in the retained sheet (before
  screening), L = S1 − S0. Outside the span coverage is unknown. Inside it,
  an empty window means "no annotated onset", not silence. The rotation null
  holds the clip's coverage fixed. It cannot correct for coverage that
  varies within a clip.

## Screens (decided before scoring)

1. **Cross-view duplicates (rule 7):** on each date, a wearer row on one tag
   that has a wearer row on another tag of the same day with equal click
   count and every gap within 2 ms is flagged on **both** sides (all clips
   of that date, regardless of time). The window of a flagged wearer row is
   **blocked**. Its interval `(s, s+1]` is removed from the measured window
   set. Onsets inside it count neither in O nor in E. The scorer reports
   how many cases this removes. sw143a has no other tag on 23 May.
2. **Shared clicks (double annotation):** a non-wearer row with ≥ 2 clicks
   within 1 ms of clicks of one wearer row in the same clip, or whose
   first click is within 1 ms of any wearer click, is removed as a
   possible double annotation.
3. **Echo copy:** a non-wearer row with the same click count as a wearer
   row in the same clip, every gap within 2 ms, and onset 0 < lag ≤ 1 s
   after that wearer onset is removed as a possible echo.
   Screens 2–3 are applied to whole annotations, regardless of windows.
   They use only the annotations themselves. No outcome count is used to
   choose them.

## Score

- W = union over unblocked wearer onsets of `(s, min(s+1, S1)]`, minus
  blocked intervals. |W| is its length.
- O = retained non-wearer onsets in W. N = retained non-wearer rows.
- **Rotation null:** rotate all retained non-wearer onsets of a clip by
  the same uniform u ∈ [0, L) on the circle [S0, S1). The wearer stays
  fixed. Rotation keeps the non-wearer stream's own internal rhythm and
  the clip's coverage. E_clip = N·|W|/L exactly.
- **Exact p:** each clip's count is piecewise constant in u. Sweep all
  breakpoints exactly (Fractions) to get each clip's count distribution.
  Convolve across clips (independent rotations) for the total T.
  p_upper = P(T ≥ O), p_lower = P(T ≤ O). No Monte Carlo is used, so p
  is never "unknown" by skipped draws. If no clip has N > 0 and |W| > 0,
  p is unknown and "supported" is impossible.
- **Local placebo (shared-activity rival):** shift every unblocked and
  blocked wearer onset by d ∈ {−5, −4, −3, −2, +2, +3, +4, +5} s. Then
  rebuild W_d and the block set from the shifted onsets (truncated to the
  span) and count O_d. E_local = mean of O_d, and R_local = O / E_local.
  Placebo windows come from the placebo moments only. They can overlap
  other real windows, which biases R_local toward 1. A placebo can only be
  "consistent with" onset locking. It cannot identify a cause.
- **Power:** probability that p_upper ≤ 0.05 if the true ratio were 1.78
  (S19A). Planted by simulation (seed 20261221, 2,000 draws). Each draw
  rotates every clip uniformly. Each rotated onset outside W is moved into
  a random point of W with probability q = (1.78 − 1)·|W|/(L − |W|) per
  clip, capped at 1.

## Verdict gates (direction-checked)

- **Supported (transferred, exploratory)** requires all of:
  R = O/E ≥ 1.25; p_upper ≤ 0.05; R > 1 on each date separately;
  R > 1 with the dominant tag (most retained non-wearer onsets) removed;
  R_local > 1.
- **Failed transfer** if R ≤ 1.0, or p_lower ≤ 0.05, or (power ≥ 0.80 and
  p_upper > 0.05).
- **Inconclusive** otherwise.
- Self-tests: a planted joining dataset must pass the direction gate. A
  planted **avoidance** dataset (onsets kept out of W) must never be
  "supported". A flagged wearer row must block its window. Screened rows
  must leave N. An onset at s exactly or after s + 1 must not count. Zero
  clips with information must leave p unknown.

## Secondary (descriptive, no gate)

- Per clip, tag and date tables of N, |W|, L, O and E.
- #104-style statistic: non-wearer onsets inside a wearer coda
  (first to last click, exclusive of its onset) against the rotation
  expectation.
- IPI sensitivity: remove non-wearer rows whose stored IPI is within 0.10
  ms of the clip's wearer median IPI (exact decimal comparison of the
  values rounded to the stored 2 decimals). IPI scatter within a whale is
  large, so this does not prove identity.

## Strongest competing explanation

Shared activity: both streams cluster in the same short calling bouts
inside a clip, so any wearer moment looks "busy". The rotation keeps
coverage but breaks this alignment. The local placebo checks this rival at
the same busyness. A third possibility, with both voices responding to
the same earlier event, cannot be excluded by timing alone.

## Data already seen

While checking the worksheet format before writing this plan, the agent
printed per-clip counts of non-wearer onsets within 1 s after a wearer
onset (45 in total over the sheets with roles, before screening). No
expectation, rotation, screen or p was computed. The rule (1 s,
wearer onset, all non-wearer rows) was fixed on S19A before S04 was opened,
and nothing in this plan was changed after seeing those counts. Because the raw
count was seen, the result is labelled exploratory.

## Prior work checked

- #104 (overlap excess 1.77× on S01/S19A recordings), #129 (track
  assignment can create overlap ratios), #457 (shared clicks do not explain
  the excess), #465 (own-cycle shortage after an end), #319 (interior
  click coincidences), #42 (another voice entering does not end a coda
  early; used S04 for a different outcome), #470 (projected overlap in
  Monterey recordings, a forecast of misses, not onset locking).
- All earlier onset-join or overlap-excess estimates use the 2014–2016
  deployments. This test uses different whales, different dates and a
  different annotation team, so it asks a different question: whether
  the pattern transfers beyond the encounters where it was found. It
  keeps the S19A window unchanged. It is not a re-threshold or a mirror
  direction.

## Sources

- [S04](../SOURCES.md#s04-may-recordings): Gubnitsky, Mevorach, Gero,
  Gruber and Diamant (2025), worksheets. Uses `Coda size`, `Focal`,
  `IPI`, `ToA`.
- [S19A](../SOURCES.md#s19a-retagged-deployment): `Tag` and `Date`
  only, to check the day-of-year date convention.
