# Does the 22% ceiling travel to the fastest pairs?

T-2524 / T-2357 · @weals-theater with OpenAI Codex · 25 December 2026

[Second voice](../../theories/current/second-voice.md) infers at most
about 22% cut calls from 262 overlaps, then applies this to
[answering alone](../../theories/failed/answering-alone.md) on 116
pairs on the same Dominica recordings. Test that transfer by matching
the rows and pricing the loss of each suspect start in **both** counts.
A lower ratio still above 1.33 even allowing every unprotected row
to go would support a narrower robustness claim. A deletion reaching
1.33 would show that the mark check alone need not protect the excess.
The [guide](../../theories/current/joining-summary.md) repeats the
comparison. [Known callers](../../theories/current/known-callers.md)
already injected duplicates. This asks which of the real rows can
carry the sensitivity. No new encounter or progress-bar claim.

## Before scoring

Seen the published 965 overlaps, 130 of 262 near pairs with a 1–20 ms
mark separation, 147.3 expected by shifting, the record bootstrap lower
ratio .78, the 116 vs 48.4, 2.40 vs 1.33 comparison and aggregation
rules, prior uses of the data and S04. No new crosswalk, marker counts
for the screened set or row deletion scores inspected. Exploratory.
Expect the 22% reading to depend on a model for two animals. Competing
possibility: the directly marked pairs suffice even without that model.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
Paradise and Diamant, Dominica Sperm Whale Project, aab40e2, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Fix tag choice from the published [T-2357 output](../answer-or-together/output.txt),
one per date, 061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b
119a 133a 134a. No S01 join or caller numbers across conversations.
Reconstruct times from TsTo and ICI. For #2524 use up to 40 marks
and zero for a blank, overlapping spans within REC, sort by start then
file order. For #2357 stop at the first nonpositive gap or after 40
gaps. Focal 1 wearer, 0 pooled other. Omit missing roles there. Use
original precision, count equality cases, repeat in integer microseconds.

**Replay gates.** Reproduce the 965/262/130 counts by the review's
nearest-mark definition, report overlap in exact row pairs. Rebuild
the two #2357 screens: remove each other row if any click is within
1 ms inclusive of ANY wearer click on the tag, or if a wearer start
within 2 s has equal nominal count, equal available gap count and all
gaps within 10 ms. Link sorted starts through gaps ≤30 s from the
latest end. Keep clusters spanning ≥25 s with ≥2 starts per role.
Count each wearer/other pair with absolute start difference <150 ms.
Average the same indicator exactly over uniform shifts of the other
stream in ±[2,10] s wrapped to each cluster span. Require 65 clusters,
2559 rows, 116 and expected rounding to 48.4. Resolve any discrepancy
before reading an effect. This is a retrospective audit of marks on
one recorder. No forecast, behavior, confirmed path or receiver.

## A finite question with a checkable counterexample

A witness means at least one inter-row mark distance ≥1 and <20 ms
(nearest earlier-start row mark to each later-row mark as in the
review, also check all cross distances). For this stress **grant all
witnesses perfect specificity** for two distinct rows of emissions.
This is deliberately favorable to ruling out cuts. Echoes, timestamp
errors or real rapid clicks could violate it. No assumption about
the probability of a witness for two genuine calls.

Keep the wearer history and cluster clocks fixed. An other row with
any near pair is suspect unless any of its near pairs has a witness.
Allow an adversary to suppress any subset of suspect rows, dropping
the entire row and its shifted expectation against every wearer
start in the cluster. Compute the exact lowest retained observed /
expected ratio and least number of rows needed to reach 1.33. Also
find the minimum number of protected rows that must be released to
reach it. At ratio r, rank removable rows by observed minus r times
expected. Delete only positive terms, respecting any budget. Check
the crossing by direct summation of a realizing set. Include the
numbers of distinct rows, pairs removed and both retained totals.
An unconstrained suppression is an algebraic possibility, not a
claim that the merged sequence is physiologically plausible. No
reassignment of the first mark, changes to span or new clusters in
the primary calculation.

1.33 is a published **upper central simulation endpoint** for a
particular answering-only model, not a physical limit or a test
refitted after deletion. If the minimum exceeds 1.33 both overall
and after dropping any one date, call this comparison robust under
the stated assumptions. If the pooled minimum reaches 1.33, the
witness alone is insufficient. If only a deletion of a date changes
the decision call it date-sensitive. Repeating with 1 and 1.94
(shifts alone and a different published end-response stress) is
descriptive. No inference that 150 ms is a reaction floor.

## Challenges and calibration

- Compare with taking 1−observed/shifted as a cut fraction. Derive
  the conditional limit under upper bounds on witness rates for
  genuine and cut pairs. Show model dependence with exact mark shift
  integrals (move the later row uniformly by ±[30,300] ms and keep
  overlap), then also keep near starts, then enforce the ≤1 ms
  veto against the paired row. Report unsupported pairs. Compare
  original and screened panels. Bootstrap original by REC and target
  by tag, 10,000 draws seed 2524. Describe resampling spread only.
- Show how much is from the two opening clicks alone. Repeat with
  lower/upper limits 1–10, 1–15, 1–25, 2–20, 5–20 ms and exclude
  first-first or require a nonopening mark from each side. Count
  effects of relaxing either #2357 screen, requiring at least two
  disjoint witnesses, and disallowing removals if the two rows merged
  would exceed 10, 15 or 20 clicks. These are stresses, not biological
  cutoffs. Rebuild the clusters after the primary minimizing deletion
  as a sensitivity. Report omission of 061b and every date, and
  check paired dates 090a/091a jointly. No per-tick inference.
- On the 17 binary S04 sheets of [#794](../README.md#fixed-clock-for-wearer-marks)
  from Gubnitsky et al., recompute the same per-file rule and screens
  with bounds given by first through last annotation in each cluster.
  Apply the same cluster gates, retain file edges, no continuity
  assertion. Two reused dates give a transfer diagnostic only.
- Check false witnesses on random splits of isolated S19A codas
  (no same REC overlap, ≥5 marks), random binary allocations, ≥2
  marks each, first mark assigned to wearer, retain near starts
  and pairwise screens. Compare before and after eligibility, also
  ≥3 per side. Seed 2357, 100 splits per coda. Repeated draws from
  one row are not new calls. Include artificial positive and negative
  controls for optimization and interval arithmetic. A second agent
  reconstructs counts and the bound from this plan without the first
  code. Preserve failures and commit additions before new scores.

## What could this study detect?

One deterministic comparison. It can find a removal certificate
or prove none exists under fixed clocks and the specified protections.
No absent listener effect is inferred. The number of additional
protected rows needed measures sensitivity to marker failure. No
multiple-testing vote or significance claim from the diagnostics.
Estimate operating characteristics separately with synthetic panels
of 116 pairs, true split fractions 0 and .45, two-voice witness
probabilities .562, .75 and .95, cut rates 0 and .01, independent
Bernoulli witnesses (52 cuts for the .45 panel). Report how often
the plug-in 1−witness share/.562 falls below the true cut fraction
and how often a perfect-specificity count could exclude 52 cuts.
Use exact binomial convolution. This is not calibrated biological
power. Next, blind independent source checks on the influential
pairs and matched controls from other recordings.

Replay: python3 -I experiments/near-start-bound/run.py D
with external D as in #794. No source recordings or new data requests.

## Extra controls specified before the primary scorer

- If the pinned S07 stereo material (Paradise et al., DSWP) is
  accessible, use [T-914](../stereo_caller_label.py)'s published
  unchanged rule on sw061b. Report the overlap between the two
  protections. Protect rows with two measured directions as well as
  mark witnesses. Do not treat the same direction as proof of a split.
  No survival claim from one recording day. No requests to researchers.
- For a more literal split, take the primary minimizing set. Restrict
  to isolated one-to-one near links in the original target graph.
  Merge each pair into the wearer row using all marks in time order,
  allowing the wearer onset to move earlier. Reapply tag screens and
  rebuild clusters. Compare restricting to cases with the wearer first.
  These concrete examples are not optima for resegmentation.
- Report class-specific leverage, all-row and witness budgets, exact
  ties and shifts admissible under each comparison. Additional diagnostics
  cannot change the main decision. The matched 1 ms shift screen
  concerns the focal pair only. Do not interpret it as full reselection.

## After the first results

[First output](first.txt) was made with S07 still absent, before the
following diagnostics. A synthetic check initially expected .040 s of
admissible shifts, forgetting that each 0–1 ms sliver is excluded.
Corrected the fixture to .038 before scoring. We found 46 witnesses and
70 removable rows. The fixed 1.33 crossing uses 56. Only dropping
061b prevents it in the date checks. All 70 real merges give 1.041.
Independent budget checks already found that 14 well-chosen new
protections or any 15 suffice on fixed clocks. Record this as a
follow-up, not a selection rule fixed in the original plan.

Two limits motivate more work. Threshold 1.33 may change with the data.
Also a set of mathematically admissible cuts need not resemble real
single calls. Before calculating either extra comparison:

1. Use the published T-2357 answer-only simulator, its original 150 ms
   floor, seeds ('primary' for all panels), tuning and 1000 final draws.
   Restore original local voice numbers for its simulated history only.
   Match its original unedited control first. Refit after merging all
   70, only wearer-first, all except those on 061b with that date out
   of both data and simulation, and the unedited smaller panel.
   Reapply screens after changes. Also do the 56-row crossing example
   (smallest expected contribution first, ties to 10 decimal places
   by CSV line). Report failures to match the two flanks and counts
   within 3%. Do not interpret a post-selection tail area as a test.
2. Check temporal overlap with other wearer calls. Compare merged
   strings of the 70 and isolated calls on the same tag with the same
   count and duration within a factor 1.5. Apply the merged ordering
   of role labels to lone strings. Require the artificial halves to
   pass the pairwise screen, near-start and no-witness rules. Compare
   median absolute log change between successive gaps **after the
   first gap**, using the median over each matched set. Repeat
   allowing other tags on other dates. Limit conclusions to support
   and description. The absence of a match cannot rule out one whale.
3. Publish which rows need verification to restore the benchmark
   under fixed clocks. Show minimum further protections after the
   optional stereo comparison. No new significance vote.

## Stress after the matched comparison

All 39 merged sequences with a comparison on other dates were more
irregular than the median of their controls. Only four matched on
their own tag. Challenge this descriptive lead by replacing the median
by the **largest** roughness in each donor pool. Give the adversary
all unmatched candidates and all candidates within that envelope.
Count how many outside it must still be merged to reach 1.33.
Repeat after relaxing the split and near-start filters for controls,
then relaxing duration too. Keep count and isolation on other dates.
Repeat on the same 17 May sheets separately, using the 14 earlier
tags for donors. Report joint support and compare the original two
pieces with their union. A merged series outside the observed range
is a target for listening, not an impossible call. A cut chosen
precisely because one series was irregular could defeat this check.

The first three full-model fits are already known. No further
re-tuning. In the code controls the second synthetic example originally
locked an extra row that happened to have the same expectation as the
protected fixture. Changed the guard to select the intended row.

## Last stress after the acoustic join

On the single stereo day T-914 assigns two directions to 16/17,
including nine missing the mark test. This leaves five targeted
or six arbitrary verifications to exceed 1.33 under both protections.
Show how the number changes at 1.35, 1.36 and 1.50 (published or
observed endpoints of sensitivity scenarios) and if one, two or five
protected rows can fail. At each size give failures to the adversary,
rank them by reduction in the margin. Print a row-level audit table
with the prospective review order. This is an allocation aid only.
Keep the actual review blind and do not contact anyone.

The 39 cross-date comparisons all exceeded even the largest control.
A separate analyst found only 14 could use distinct controls. Verify
that capacity. To check specificity in the broadest control, compare
each isolated single sequence with the largest irregularity on the
other dates for the same count. Restrict counts to those of the
70 candidates. Show support, errors and the same control with a
first gap <150 ms among the tested singles. Any error removes a
literal reading as a hard separator. Do not use this timing screen
as another source label.

## Refit with the stereo rows held

The preceding 56 and 70 merge examples can combine pairs with
different measured directions. Before fitting new worlds, restrict
the last comparison to the 61 pairs with neither protection. Merge
all 61, then retain the top five, then the top seven of the row
list, merging the other 56 or 54. Keep the same refit rule and
seeds. This distinguishes the fixed 1.33 arithmetic from the model's
tail after new fitting. No claim that these are optimal for the
refitted simulator or that the five or seven are verified.
