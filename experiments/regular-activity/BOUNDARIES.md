# Do very short marks explain the mismatch?

2 January 2027 · supplementary diagnostic after the main scores in
[a071681](https://github.com/maximlafe/whales2human/commit/a07168192384092845cee25e7786dc6d04290a9a)
were known. Freeze before matching tables or rerunning the forecast.
Same recordings, no independent labels or change to the primary verdict.

The nearest marked opening for 709 extra detections followed too short
a break. One short mark could split a longer break.
[#5512](../norway-trains/README.md) found that the authors of
[S299R](../../SOURCES.md#s299r-regular-search-trains)
required more than five clicks at no more than five per second.
Thus they required at least 1.2 s, though duration alone cannot
establish eligibility. Does removing such brief marks explain at least
half the 709 cases or change the sign of #5368?

1. Check the connection on all available S299R tags. Use Supplement_data.csv
   at e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a, SHA-256
   6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d.
   Take RC rows, including both values of Focal and all sessions. Apply
   ClickN > 5 and ClickN ≤ 5 × duration using decimal inputs. Report
   before and after keeping the first row per tag and exact start.
   Match to raw S2648R RC marks by tag and both local endpoints at
   [the original precision](PLAN.md) of 1 ms. Count only unique matches
   in both tables after that deduplication. No fitted shift.
   Split matches by duration below 1.2 s and by the full rule.
   Report matches by year and number of unmatched or ambiguous keys.
   These annotation tables may share a source. No transfer of ClickN
   to unobserved marks or inference about who produced them.

2. Leave both detectors exactly as fitted. Compare the same starts on
   the same 20 tags with the original overlap limits held fixed.
   Remove individual S2648R marks before merging, first those with
   duration exactly zero and separately those strictly below 1.2 s.
   Use unrounded decimal durations. For each rerun, count hits at 2 s
   after the 20–120 s pause, reference total, recall and precision.
   Revisit each of the 709 learned starts defined in the report
   (nearest ineligible RC opening within 2 s, earlier if tied, gap
   below 20 s). Count it recovered only with an eligible RC start
   within 2 s of that same detection. Split by 2017 and 2019 too.
   A recovery is agreement with a changed definition.

3. Rerun #5368 on its own annotated data with each removal rule.
   Keep the [original pressure model and clocks](PLAN.md) on all four
   groups. Apply the filter to both A and B on the raw rows before merging,
   separately on training only, 241 only and both. Use the extract row
   number for the duration test. At zero clock shift report training
   and target counts, restarts, overlap with the original target keys,
   changes of restart class, C and F Brier and binary disagreements.
   Include results for both on shared target keys. A zero denominator
   leaves the comparison open. No guard G here. Check joins and scores
   with the second reader and QR as in the main replay. A reversal would
   put interpreting short marks ahead of a tighter clock correction.
   Otherwise report remaining sensitivity and retain both limitations.

## Further check after seeing 486 of 709 recoveries

The join found all 4,339 deduplicated S299R openings in 2017 in
S2648R, with 21 ambiguous keys. Before projecting the full rule,
restrict to the eight 2017 tags and keep the original overlap and the
two original detectors. For each S2648R RC key matching on both local
endpoints, apply the first S299R row per exact start as above. Apply
its decision to all repeated S2648R copies of that key. Confirm that
any colliding S299R keys after deduplication agree, else stop.
Retain unknown keys and count them. Repeat with all multiply recorded
or unknown S2648R keys retained regardless of qualification. Compare
with applying the full rule directly to S299R deduplicated rows,
where unknown S2648R rows are absent. Count recall and precision,
including how many of the 233 mismatches are recovered in each case.
Do not infer missing 2019 counts.

Check whether deleting as many marked spans indiscriminately could
give similar agreement. For each 2017 tag sample without replacement
as many distinct S2648R (start, end) keys as the full projection
removed there, among **all** its distinct RC keys. Delete all copies
of sampled keys. Sample from sorted keys, tags sorted, Python 3.12
random.Random(5733), 200 repetitions outermost. Report median and
maximum recovery of the original 233 and maximum total learned hits.
This is a size control. It does not preserve duration or dive context.
No test of a listener. No new forecast selection.
