# T-5512 · Are the fragment intervals in the other Norwegian tables?

2 January 2027 · @691354-sudo with OpenAI Codex · plan before matching at
61a9556389. [T-5512](README.md#what-this-cannot-show) reports 1,478
fragments, 899 immediately after buzzes. It asks whether S2648R has
them too. We have seen that report, the input schemas, tag inventory,
S299R time precision and [T-2648](../click-imprint/intervals.md) on
different deployments in 2019. No overlap scores seen.

**Distinguish two readings.** If the other table has already removed these
intervals, it could serve as a filtered reference. If it carries most of
the very same boundaries, treating its RC labels as independent confirmation
or using them to bypass the filter would be unsafe. We will call the overlap
widespread only if a majority of distinct fragments match on a majority of
the 12 deployment dates, and the pooled fraction stays above half leaving
any date out. Show numbers even if neither reading fits. This is a data
audit. No caller assignment, future response, new encounter or biological
replication. No sound to distinguish a short search from the tail of a buzz.

## Inputs and comparison

- [S299R](../../SOURCES.md#s299r-regular-search-trains), original file pinned
  by [copies.py](copies.py). All 15 tags including both Focal values.
  Use the date in the tag name, keeping nights intact. sw16 days 126,
  130, 131, 134, 135, 136 and sw17 days 180, 182, 184, 186, 188, 191.
  Group a/b together. All shared with T-5512. No split or model fitting.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), the
  [T-3107 extract](../dc-blackfish-audit/extract/README.md) of RC and
  BUZZ only, SHA-256
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
  No conclusions about labels outside this extract.
- Mark an S299R RC as a fragment if ClickN ≤ 5 or ClickN > 5 × duration.
  Sort on tag and elapsed start, ties in file order. Count after a buzz
  only when the immediately preceding row of that tag is BUZZ. BUZZ?
  stays in the sequence but is no definite buzz. Use first occurrence
  per (tag, start, label) in each source. Also give raw S299R counts,
  and a check on BP before that tag's first CAS, HPS or MPS (all BP if
  none). Ignore heading and wall clocks. No alignment fitted.
- Match on the same tag and label, requiring both start (sfromtot) and
  end (start + duration) within 0.005 seconds, half the finest printed
  S299R start unit. A match needs one candidate in both directions.
  Tabulate fragments, other RC and definite buzzes separately. For
  fragments show how many share a start only, which label_orig the matched
  rows have, and how many still match moving both boundaries by −10 or
  +10 seconds on their own clock. Run the same inventory on the six
  [copies](plan.md#copies) as diagnostics, counting only rows still RC.
- Secondary check on [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  if available (clall.txt SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
  Use sorted distinct sss on the same tag. As in T-2648 compare ±0.1 s
  hits and both 10 s shifts. Require room for both shifts inside the
  first and last listed click. Count intervals with **two distinct** hits
  in order, one at each edge, and separately count just start hits.
  Contrast fragments after buzzes with other RC after buzzes, by tag.
  No clock correction. Missing clicks or tags cannot establish silence.
  These data include tags outside the cue-rate authors' list with sonar
  exposure. They serve only to check shared timing. Report coverage and
  the pre-sonar subset. The products can share annotations.
- Verify key counts separately from the input files. Keep only aggregates.
  Next decisive evidence would be a blind review of raw audio at the
  boundaries. No new test of any earlier behavioral verdict.
