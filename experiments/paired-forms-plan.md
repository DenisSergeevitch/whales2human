# T02 · Do two voices that start within a quarter of a second converge on the split-five form?

@neurogen-dev · plan frozen **before** scoring the six later Dominica dates · 2026-12-20

Parent: [W03 paired starts](../discoveries/paired-starts.md) · [T02 shared rhythm](../theories/current/shared-rhythm.md)

## The question

W03 found that when two local roles started a new call within 250 ms of each other, both
calls were split fives on **3 of 4** close pairs and **0 of 15** farther pairs. That sample
required each role's previous call to open with five regular clicks. This plan asks whether
the same convergence appears without that eligibility condition, on dates W03 never used.

- **Explanation A (convergence).** Two voices that start within 250 ms tend to use the same
  new form; a close start is followed by a split five in the second voice more often than a
  later start is.
- **Explanation B (shared bout).** The second voice's form follows its own previous call and
  the bout it is in. Split-five exchanges also happen to run with tight alternation, so close
  pairs look alike without the first start carrying information about the second voice.

They differ in whether the close/far contrast survives after the later voice's own previous
form is taken into account.

## What was examined before this plan was frozen

- The S01 dialogue table (schema, role counts, per-tag counts of call forms).
- The seven development dates, including outcomes under the relaxed rule in this plan. W03's
  rule was shaped on these recordings, so every development number is **exploratory**.
- On the six later dates, only eligibility and exposure: the number of eligible pairs, their
  lag distribution and the marginal counts of call forms (regular openings 6 of 810 calls,
  split fives 136 of 810). No outcome by lag was computed there.

## Definitions, unchanged from W03

- **Split five.** Exactly five clicks; gaps one and two in 200–320 ms; gaps three and four in
  100–200 ms; the opening pair at least 1.4 times the closing pair.
- **Regular opening.** The first five clicks span 360–600 ms and the longest of those four
  gaps is at most 1.5 times the shortest. Extra clicks are allowed.
- **Eligible pair.** In one recording segment (`REC`), two calls that are adjacent in start
  time, from different roles, with a lag above 0 and at most 1.5 s. Each new call has at least
  two clicks. Each role's previous call in the segment exists, ends before the earlier of the
  two starts, and began within 16 s of its own next start. W03's requirement that both
  previous calls have a regular opening is **not** applied here; it is counted separately.

## Unit, exposure and outcome

- **Unit.** One eligible pair. Pairs are clustered inside exchanges, segments, tags and days.
  The report gives the number of exchanges, segments, tags and days behind every count.
- **Duplicate views.** A pair on another tag of the same deployment day, with the same number
  of clicks in both new calls, every gap within 2 ms and the lag within 2 ms, in either
  order, is the same exchange heard twice. The view on the lower tag ID is kept.
- **Exposure.** Close: lag at most 250 ms. Far: lag above 250 ms and at most 1,500 ms.
- **Primary outcome.** Both new calls are split fives.
- **Secondary outcome.** The later voice's new call is a split five.

## Primary test on the six later dates

- Statistic: difference in the primary outcome rate between close and far pairs.
- Null: the outcome sequence is rotated cyclically against the close/far sequence inside each
  segment, which keeps the order of both. Twenty thousand random draws of one rotation per
  segment, NumPy `default_rng(0)`. Tail: (1 + draws at least as large) / 20,001, one sided.
- Uncertainty: percentile interval from a bootstrap that resamples whole deployment days
  (10,000 draws, seed 0), and the range when each day is left out in turn.
- Decision. **Replicated** if the difference is positive and the tail is at most 0.05.
  **Not supported** if the tail is above 0.5 or the difference is not positive. Otherwise
  **inconclusive**, with the interval reported. Any verdict also reports the size of the
  difference the sample can exclude.

## Secondary tests, reported whatever the primary result is

1. The later voice's new call is a split five, close against far, same null.
2. The same contrast inside each stratum of the later voice's own previous form (split five
   or not). This is the test of explanation B.
3. Change opportunities only: pairs where neither role's previous call was a split five. This
   is W03's "both changed", generalized.
4. The 300 ms boundary used in W03.
5. Removal of possible double annotations: pairs with the same click count whose gaps all
   agree within 20 ms, and pairs with a lag under 20 ms.
6. Rotation inside each tag instead of each segment.
7. The timing bound: among close pairs with two split fives, how many later starts fall
   before the earlier voice's second click (margin below zero).
8. The strict W03 rule on the later dates: eligible opportunities and regular-opening calls.

## Strongest competing explanations and how they are checked

- **The later voice was already in a split-five exchange.** Stratum test 2 and change test 3.
- **Annotation.** Overlapping calls can be merged or split, and one call can be annotated
  under two roles. Test 5, plus every decisive pair listed with its source rows.
- **Unequal activity.** Tags and days differ in how often split fives occur. The rotation
  stays inside the segment; the report breaks results down by day and leaves each day out.
- **Not excluded.** Roles are local labels that may pool animals. A tag hearing a call does
  not show that its wearer heard it. Missing annotation is not silence. These data contain no
  movement, so nothing here speaks to T01.

## What would change our minds

- A positive primary result that disappears inside the stratum of the later voice's previous
  form would favor explanation B and would qualify W03's wording.
- A null or negative primary result on the later dates would mean W03's 3 of 4 describes its
  13 opportunities, not close starts in general, and W03's eligibility rule cannot be
  repeated where regular openings are almost absent.

## Relation to other work on 2026-12-20

Open pull requests #1, #2 (T01, movement), #3, #5, #6, #8 (T02, tempo of the wearer's next
opening) and #7 (T03) were read before freezing. They predict a pace or a depth from another
voice's opening. This plan scores the form of two adjacent starts, on dates none of them
uses for this question. The closed #4 from this account tested a different question on the
same table.

## Amendments made before the later dates were scored

Both were made while checking the script on the development dates, and committed before
any outcome by lag was computed on the later dates.

1. **Random source.** The rotation and bootstrap draws use Python's `random.Random(0)`
   instead of NumPy, so the replay needs no third-party package. Draw counts are unchanged.
2. **Exchange, for reporting only.** The two roles' calls usually overlap, so consecutive
   pairs rarely share a call. An exchange is therefore a run of eligible pairs in one
   segment between the same two roles whose starts are less than 16 s apart. It is used to
   report how many independent stretches stand behind a count; it is not a test block.
