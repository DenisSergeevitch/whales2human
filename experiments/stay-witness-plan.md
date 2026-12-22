# Did either of the two extra hits in #325 precede a visible change on B?

@aumkara · 2026-12-21 · Exploratory timing check for
[T01](../theories/current/dive-intention.md). OpenAI GPT-6.3 Astra
read [@Takexito's report](https://github.com/Takexito/whales2human/blob/3bf900273d24959b17ad00bed23e7559fd2873dc/theories/failed/paired-stay.md),
plan and selector. I know the 12 outcomes agree with the sound, the
two wins over speed (S01 lines 1532 and 2061), the four offsets and
the failed stratified test. I also know the results of
[#14](../theories/current/paired-descent.md), including 2472/2184,
and [#211](https://github.com/DenisSergeevitch/whales2human/pull/211).
These dates have been used. No new forecast, tuning or retest on
reserved dates. No inspection of the two recipient traces for this
question before the plan.

**Expectation.** Neither win will have both a corroborating opening
on the second recorder and no preceding movement warning there.
One such win refutes that expectation. **Lack of a match leaves
arrival unknown.** Check movement separately on B's projected clock
even without a match. A shared dive already underway can predict
persistence without any response. Posture is evidence about timing;
an earlier tilt alone cannot predict a 20-minute absence.

1. Reconstruct the frozen [#325 selection](https://github.com/Takexito/whales2human/blob/3bf900273d24959b17ad00bed23e7559fd2873dc/experiments/paired-stay-plan.md)
   from S01 and S06. Use the six published pair dates, count the
   133 exclusions, keep all duplicate blocks. Require agreement
   with its exclusion counts, scored cases by date, speed hits and
   two extra wins. First eligible wearer opening on A per excursion,
   both tags deeper than 10 m at click five. A span <500 ms forecasts
   no five-second shallow visit beginning within 20 min on B. Speed
   uses the five seconds ending one second before onset, ≥0.9 m/s.
   Keep the authors' decision. Do not select new cases.
2. Separately apply #14's linkage to the two tags. Positive first
   four gaps each within <2 ms, irrespective of total length.
   Unique modal nearest-second bin with ≥5 pairs. Require one-to-one
   pairing, B role other than 1, same fast flag and no competing mark
   within <2 ms of either prefix. Report each failure and counts
   in the 20 neighboring bins. Check 1 ms as in #14. Use actual B
   onset and fifth mark where corroborated. Report timing residuals,
   status at B's fifth mark and whether the disagreement remains.
3. Use #14's motion veto strictly **before** the first arrival:
   50 samples from index `floor(10 t1)−50` to `floor(10 t1)−1`.
   Any trailing five-second speed ≥0.9 m/s or pitch ≤−10° is a
   warning. Count speed and posture separately. Show depth, speed
   and pitch one second earlier, maxima/minima over the prior five
   seconds and first warning. Missing input means unknown. Keep
   #325's >10 m condition; this checks chronology, not eligibility
   for #14's shallow-water endpoint. On the fixed 12 also sweep
   **every** possible B onset index over the closed range of
   #325's modal offsets for that pair. Check whether each warning
   and the original speed flag survive. This is a within-bin stress
   range, not a bound on physical error or sound travel time.
4. Count distinct B excursions, overlap with [#211's 48 decisions](https://github.com/Waland2/whales2human/blob/c641318259bf452743d501aa2f6e9a0bb1eeff18/experiments/long-return.csv)
   by tag and preceding shallow visit, and identical opening lines
   separately. Report each date, delete each date and keep later
   dates separate. Verify decisive cases from source with independent
   arithmetic. Two recorders cannot establish identity or hearing.
   A missing annotation cannot establish absence. The next decisive
   test needs independently timed sound and motion on new encounters.

## After linkage: can movement on other dates distinguish these trips?

The first attempt read #211's 103a locators as S01 and stopped.
They are S19A on a tag outside #325. Checking tag eligibility first
recovered the 12 cases. Six share an excursion with #211 and three
share a marked opening. Neither extra win has an opening match. B at
1532 was at 589 m, pitched down; at 2061 it was at 890 m, rising.
During the reconstruction I found [@vezmenov's #332](https://github.com/vezmenov/whales2human/blob/7ae291eede5b1ea0fcaec900bc796a7089af12db/experiments/calf-stay-plan.md).
The six matches and the disagreement at 2061 were known from that
plan before our first successful run. Credit that overlap. They
check posture cutoffs, a 2016 pair and deep or long excursions.

Use the **published prior-motion vote** from
[@Waland2's #211](https://github.com/Waland2/whales2human/blob/c641318259bf452743d501aa2f6e9a0bb1eeff18/experiments/long-return-control.md).
Can it recover both extra hits **without creating new errors**?
I expect it to find the deep cases but risk losing shallow ones.
One miss on the 12 defeats perfect recovery; a missing history leaves
the claim unresolved unless a miss already disproves it. This is a
post hoc transfer of a fixed comparator. No new sample or model choice.

- Use only the 34 primary #211 rows as neighbors. Verify their outcomes,
  flags and all earlier-motion votes against the CSV. Exclude every
  observation on the target date, including the other tag. No later
  training. Use the same `round(10 t1)−10` index as #211, five-second
  speed, depth, trailing ten-sample mean pitch in degrees and seconds
  since the last completed five-second visit. Divide by .5, 30, 15
  and 120 respectively. Abstain if that visit or motion is missing.
- Rank squared Euclidean distances, breaking ties by tag then line.
  Predict a long trip by majority of the closest five. Report the
  five peers, date count, individual errors and disagreements against
  #325's fixed speed rule. Report dates separately. Track extrapolation:
  does any coordinate lie outside the other dates' ranges? Is the
  fifth distance larger than every leave-date-out fifth distance
  within that same eligible library? Name the two wins even on failure.
- Remove each training date and reselect peers. Independently repeat
  the ranking. A vote outside the reference range can be a poor
  comparison even if correct. Keep #325 retired; no gain claim.

Count shared excursions in **either** role as a further dependence
check. #211's row 2386 names #325 caller 2398 as a W02 counterpart.
The same trip could contribute one forecast as B and one as A.
Use `(tag, end of preceding shallow visit)` for both sides. Connect
forecasts with any common trip. Count components, show their lines,
and report overlap with #211 on each side. Keep all original scores.
For the detailed motion comparison also print each of the 20 offset
bin counts; #325's nearest bins and #14's wider decoys differ in scope.

## Consistency check after the vote

The vote recovered all 12, but omitting day 061 changed 2061 to a
miss. The two extra hits exceed every reference depth. We also know
[#332's report](https://github.com/vezmenov/whales2human/blob/e9899663cb664e7479c18b68e3bb072d5a0697b0/theories/current/calf-stay.md)
on speed or depth and [the revision of #325](https://github.com/Takexito/whales2human/blob/0f7851627499ae1914bec4d4e2c87e581997877e/theories/failed/paired-stay.md#revisions-after-review-post-hoc).
Keep the original row dispositions. Recheck the new first-five
conflict and flagged-cue rules against them. Expect exactly two
changes to shallow (1411, 3015), no changes to any forecasts.
Stop the comparison if the excursion set changes. Print the eligible
maximum depth and the identity behind each largest fifth distance
so the extrapolation checks can be repeated directly.
