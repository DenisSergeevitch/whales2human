# Does the last other voice add to a forecast of the exact count?

Exploratory extension of #252 (count classes), #251, #257, #269 and #135.
20 December 2026, @eugeneasib with OpenAI Codex. Related work includes #225,
#271, #281 and our within-role count-order study. We have seen these data
and results of other questions. A support-only check before this plan found
264 eligible turns at 10 s and 295 at 30 s on S01, 10 and 11 on sw103a.
We choose 10 s to align with the own-history window in count-order.
We have not scored this contrast. Do not select thresholds after scoring.

## Test

At the first annotated click of the putative wearer's next coda B, forecast
its exact number of clicks. Ask if the count of an immediately preceding
other-role coda A helps after accounting for the wearer's own most recent
coda P, elapsed time, activity and the duration of A. Expect a positive
partial slope and lower absolute error. Repetition and common tempo or
activity can produce apparent matching. Condition on an observed start,
not on a link between individuals. Count each B at most once.

Use pinned Project CETI / DSWP S01 (Sharma et al. 7228c8e) on development
dates only, one selected tag per day in chronological order: sw106a,
sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. Keep other tags from
these dates only for credit checks. Dispute a role 1 mark if another
tag's role 1 that day has equal count and all corresponding intervals
differ by strictly less than 0.002 s. Separately test Assayag et al.
S19A (aab40e2), only sw103a, 12 April 2016, checking that Whale=1
agrees with Focal=1 there. Verify original SHA-256s. Ignore derived
pairs and precomputed history. Neither source is an unseen replication.

Use full REC, TsTo and decimal sums of active positive ICI fields to
reconstruct ends. Sort by start then CSV row, counting the header as 1.
For each B (Whale=1) require no dispute, immediately preceding onset
A of another role, and most recent earlier role 1 onset P, undisputed.
Never skip an intervening A or a disputed P. Require all three starts
unique across all roles in that REC. A and P must each start within
(0,10] s before B and end strictly before B starts. P and A may overlap.
Do not inspect B's count for inclusion except the cross-tag credit check,
a retrospective limitation. Report date support and all exclusions.

## Models and scoring

R copies P's exact count. Fit three linear forecasts of B count minus P
count, adding P count back with no clipping or rounding.
H uses P count, P duration in seconds and B start minus P start in seconds.
C adds B start minus A start, A duration in seconds and the count of all
annotated starts in [A start - 30 s, A start) in the REC. F adds A count
to C. No other gap, speed or endpoint features. Use raw features and
standardize each with weighted training means and population SDs (use
unit scale below 1e-10). Include an unpenalized intercept. Minimize
weighted summed squared residuals plus 10 times the sum of squared slopes.
Give training dates equal total weight, scaling to the training sample
size. Evaluate each S01 date from all other S01 dates, then the extra
date using S01 only. Retain all scorable forecasts.

Primary gain is MAE(C) minus MAE(F), clicks per B. Average absolute
errors within each date and dates equally. Show pooled results, R and H,
day scores, original-unit partial slopes, cases helped/hurt (tie tolerance
1e-10), best and worst turns. Enumerate whole-date sign flips of gains,
upper fraction with ties included (1e-10 on sums), descriptive only
because training sets overlap. Refit omitting each S01 date entirely.

## Guards and decision

Evaluate fixed predictions separately where both earlier codas end
at least 0.100 s before B starts, only two roles occur in the full REC,
P, A, B are adjacent in that order, or P ends strictly before A starts.
Separately refit with a 30 s P window, keeping A at 10 s. Compare R, H,
C, F and an older-cue model D on the same restricted turns. For D,
replace only A count in F by the most recent earlier count of the same
local role as A within the same REC, with unique start in [A start - 30 s,
A start) and end strictly before A starts. Skip the turn if this latest
candidate fails. Refit on this subset. The older-cue model retains
current A duration. Report how often the replacement count changes.
As an additional diagnostic remove A duration from C and F and refit
on the primary sample. These do not replace the primary contrast.

Fewer than 100 eligible S01 turns or fewer than four dates with 10+
is inconclusive. With support, nonpositive primary gain or nonpositive
mean original-unit A slope across S01 folds fails the directional rule.
A candidate needs at least 0.05 click saved per B, positive gain on at
least five days, sign fraction <=0.05, all date deletions and nonempty
guards positive, lower equal-day MAE than R and H, positive 30 s gain,
better than both D and C on >=40 older-cue turns over >=3 dates with
>=10 changed counts, and positive gain on >=10 extra turns. Otherwise
evidence is inconclusive. Check the entire primary calculation independently.
The rule cannot establish individual identity, audibility, intent,
causal adaptation, call meaning or the probability of responding.
