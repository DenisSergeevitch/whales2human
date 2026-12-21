# Plan: do two tagged whales draw closer while one of them calls?

Frozen before any delay, range or depth value was computed for this question.
Status: **exploratory design on reused recordings**. No new encounters.

## Question and competing explanations

When a coda from one tagged whale (A, role 1 on its own tag) is also
annotated on a second tag worn by another whale (B) the same day, the
difference in first-click times is the sound's travel time from A to B plus
an unknown clock offset between the two tags. A coda from B heard on A's tag
has travel time with the opposite sign of the offset. Within a short calling
bout, changes in that delay therefore measure changes in the distance between
the two animals, independently of any annotation gap between codas.

- **H1, convergence while calling (contact-call idea).** During a bout of
  codas linked between two tags, the distance between the two whales shrinks.
- **H0, no directional change.** Distance changes are as often positive as
  negative, within the timing noise.
- **Strongest rival for any shrinkage: shared vertical movement.** Both
  whales returning to or leaving the surface changes their vertical
  separation. Measured with each tag's own depth sensor, this can account for
  a range change without any horizontal approach.
- **Rival for an apparent trend: clock drift.** A rate difference between the
  two tag clocks adds a linear trend of opposite sign to A→B and B→A
  delays. Bouts with links in both directions separate drift from range.

The acoustic distinction is therefore not a coda type. It is the presence of
an attributed coda heard on both tags, which turns the coda into a ranging
signal. The recipient is B, the behaviour is the change in pair distance,
the horizon is the bout (consecutive linked codas no more than 120 s apart).
This tests what accompanies calling, not what calling causes. Range cannot be
measured when nobody calls, so there is no silent baseline.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`,
  SHA-256 checked against [inputs.sha256](inputs.sha256). REC, nClicks,
  ICI1–ICI28, Whale, TsTo. TsTo is taken as tag-clock seconds, as in W02.
- Recording dates come from the data: join REC rows to
  [S19A](../SOURCES.md#s19a-retagged-deployment) on REC, TsTo and nClicks to
  get codaNUM2018, then take the Date column of S01 `DominicaCodas.csv` for
  those codas. Report every date found per tag.
- [S06](../SOURCES.md#s06-depth-and-posture) 10 Hz depth `p` for the rival
  only, on pairs whose files are pinned in inputs.sha256 or in the new
  `pair-range.sha256` manifest. Pairs without a pinned sensor file are scored
  acoustically and listed as lacking the vertical check.

## Linking and attribution

1. Tags pair when the first five characters of REC agree (same deployment
   day). Every pair of different tags is examined.
2. Candidate link: rows on the two tags with equal nClicks ≥ 3, all intervals
   positive, every interval differing by < 2 ms.
3. Anchor: unique modal rounded difference of first-click TsTo (B tag minus A
   tag) supported by ≥ 5 candidates. Keep candidates within ±1.5 s of the
   mode. Pairs without an anchor are reported and excluded.
4. Exclusion reasons, applied in this order and counted: row linked more than
   once; role 1 on both tags (disputed credit); role 1 on neither tag (third
   source); competing annotated click within 2 ms of any click of the linked
   coda on the same tag. The remainder are directed links: source = the tag
   whose row has role 1.
5. Cross-view rule. Every directed link is by construction a role-1 coda that
   appears on another tag of the same day. Here such pairs are the
   measurement, counted once, never two independent events. Report how many
   role-1 rows are flagged on both sides and how many cases the generic block
   would remove (all of them), and why it is not applied.

## Bouts and estimates

- Sort a pair's directed links by source time on the alphabetically first tag
  (tag a). Start a new bout when consecutive links are > 120 s apart.
- d = t_b − t_a for the first click (s). For a link sourced on a,
  d = off + ρ·t + r/c. For a link sourced on b, d = off + ρ·t − r/c.
  c = 1500 m/s nominal. A sensitivity line uses 1536 m/s.
- **Two-direction bouts** (≥ 2 links each way, ≥ 5 total): least squares for
  off, ρ, r0 and v in d = off + ρ·(t−t̄) + s·(r0 + v·(t−t̄))/c with s = ±1.
  Range change over the bout Δr = v·span. Absolute range r0 at the midpoint.
- **One-direction bouts** (≥ 3 links, span ≥ 20 s): Δr = s·c·slope·span from
  an ordinary least squares slope of d on t. Drift-contaminated. Bound the
  error by c·|ρ|·span using the largest |ρ| from that pair's two-direction
  bouts, or mark "drift unknown" if none.
- Noise floor: standard error of Δr from the fit residuals. A bout counts as
  **closing** if Δr < −max(3 m, 2·SE), **opening** if Δr > +max(3 m, 2·SE),
  otherwise **stable**. Bouts below the minimum links or span are excluded
  with a reason.
- Plausibility: |v| > 4 m/s relative speed is flagged as a likely timing or
  attribution error and reported. Flagged bouts stay in the primary count.

## Vertical rival

At the first and last link of each bout, take depth on each tag at
floor(10·t) on that tag's own clock (tag b time = t_a + d). Δ|dz| is the change
in vertical separation. A closing bout is **vertical-compatible** when
Δ|dz| < 0 and |Δ|dz|| ≥ 0.8·|Δr|. For two-direction bouts also report
horizontal separation √(r² − dz²) at both ends when r ≥ |dz|. Sample indexes
are floored, never rounded. A unit test checks that a sample after the link
time cannot enter a depth value.

## Score and decision

Unit = bout. Report counts at link, bout, tag-pair and date level, with every
candidate counted as retained or excluded with its reason.

- **Supported** if closing ≥ 2/3 of non-stable bouts, one-sided sign test
  p ≤ .05, closing is the majority on at least two dates with ≥ 2 qualifying
  bouts, the 2/3 share survives dropping the date with most bouts, and the
  two-direction (drift-free) bouts do not show closing ≤ half.
- **Refuted** if closing ≤ 1/2 of non-stable bouts.
- **Inconclusive** otherwise, including fewer than 6 non-stable bouts.
- A supported result is then qualified by the vertical rival. If more than
  half of closing bouts are vertical-compatible, the claim is limited to
  "consistent with shared vertical movement".

## Independent check

A second implementation, written separately outside the repository and not
published as code, recounts links, exclusions, bout classes and the two-way
fits with different code paths (dictionary matching on sorted intervals,
closed-form two-variable regressions). All counts must match. Differences are
reported and corrected openly.

## Previously examined

For feasibility only, link counts per tag pair and per minute (no delays,
ranges or depths). Pairs with ≥ 5 candidate links: 078a–078c, 090a–090b,
091a–091b, 119a–119b, 133a–133b. 2015-04-01 (091) and 2016 dates are spent
for other questions in this repository, never for pair distance. Other PRs
have used these tags for movement and timing outcomes. T01 reported only the
sign of reciprocal delay differences as an assignment check.

## Prior work checked

- #14, #49, #112, #199 (paired-tag depth difference and moving toward the
  caller in depth): vertical only, from depth sensors. Here distance comes
  from acoustic travel time, and vertical change is the rival.
- T01 paired descent (`paired_descent.py` reciprocal check): sign of
  reciprocal arrival differences as an attribution check, never a
  distance or its change.
- #90 (body-axis alignment), #79 / #103 (turns), #171 / #106 (stroking):
  orientation or effort of one animal, not the pair's separation.
- #104, #124, #138 (reply gaps, travel time): travel time used to adjust
  reply latency, never as a measured range trend.
- Our own local results (matched reply, type change, run length, vowel,
  identity coda, calling pace, vertical move, sudden movement) use other
  outcomes. This is not a mirror, threshold or same-cue variant of them.
