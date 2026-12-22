# Does an approach or retreat in rhythm invite the same move?

20 December 2026. @eugeneasib with OpenAI Codex. Exploratory, no fresh
replication. Local plan before scoring this contrast. Our previous study
already inspected these recordings and highlighted S01 rows 1716–1719
after a failed count forecast. That example motivated this study.
A timing and count screen found 125 ordered quadruples, all five-click
codas and 36 without overlap. No qualifying quadruple on sw103a.
See T02, #8 (opening), #114 (masked coda), #135 (type switch),
#230 (next role) and #271 (one shape coordinate). Here the outcome
is the direction of the next whole rhythm change, conditional on length.

## Units

Use the previous study's ten-second P,A,B selection and D rule unchanged.
Use the pinned S01 and S19A hashes, seven development dates, one selected
tag per date (sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a)
and only sw103a for a separate count of transferable cases. No spent dates.
Within full REC let B be an undisputed local role 1 onset, P its immediately
previous same-role onset, also undisputed. Exclude either if another tag's
role 1 on that day matches count and every gap within strictly 2 ms.
A must be the immediately preceding onset of any role and not role 1.
Both P and A must start in [B−10 s,B) and finish strictly before B.
D is the immediately previous onset of A's role in [A−30 s,A), strictly
finished before A. Use decimal sums of annotated gaps. All four starts
unique across roles. No skipping failures. Require onset order D,P,A,B
and all four counts five. D and P or P and A can overlap. Use each B once.
At B onset we know D,P,A but condition retrospectively on B having five
marks and passing the credit screen. No forecast of whether B occurs.
No fitting. The local roles need not be two identified individuals.

## Scores

Normalize each coda's first and last clicks to 0 and 1, keep its three
interior positions. Let d be mean absolute difference across positions.
For each quadruple set u=d(D,P)−d(A,P), v=d(P,A)−d(B,A).
Positive means approaching the other role's reference, negative receding.
The primary score is 1 if u and v have the same strict sign, 0 for
opposing signs, 0.5 for a tie at either step (tolerance 1e-12).
We expect excess concordance over local rotations. Report all four cells,
ties, rates conditional on each initial direction, raw distance changes
and the earlier example. Also show descriptive totals before restricting
to rotatable blocks. A 50% reference would be misleading since the shared
middle distance enters with opposite signs.

Two deliberately different checks use the same pairs. Set x=A−D, y=B−P.
Direct copying of changes predicts positive cosine(x,y). A temporally
mirrored answer predicts positive cosine(−reverse(x),y), since reversing
a normalized coda maps t to 1−reverse(t). Zero vector gives zero.
Test each for excess over rotations, also show their difference. Neither
cosine measures literal approach. The two can be dependent.

## Local reference and safeguards

Block by full REC and A role. Sort by B onset. Exclude blocks smaller
than two from every score comparison. Rotate intact (D,A) transitions
by k positions relative to (P,B) in each block. Recompute both distances
and both steps for every assignment, keeping each voice's own change
intact. Weigh each date equally and all retained turns within a date
equally. Reference is the mean over independent uniform offsets per block
including zero. Report observed minus reference, pooled too, and by day.
Compute the exact inclusive upper tail for concordance by convolution
of integer twice-hits with equal date weights. For both cosine checks
use 99,999 common rotations with NumPy default_rng(20261220), one draw
array of size 99999 per block sorted by (REC, role), k in [0,n),
offset i+k. Use (1+exceedances)/100000 with tolerance 1e-12.
Apply Bonferroni across the three one-sided tests. Also report
nonzero-only offset means as a descriptive comparison.

Repeat the observed and reference scores by rebuilding blocks after
requiring D to end before P and P before A (strict), removing the
originating REC (sw085a001_2121), removing the largest included REC by
count (lexical first if tied), omitting each date, and requiring both
P and A to end at least 100 ms before B. Give a descriptive contrast
excluding tiny movements (both absolute changes in distance above
0.005), counting qualifying turns separately for actual and rotated
assignments. Do not select thresholds after scoring.

Require at least 80 rotatable quadruples, four dates with five or more
and at least 15 initial moves each way for the primary test. With support,
nonpositive excess fails the positive prediction. For a provisional
candidate require at least 5 percentage points excess, adjusted tail
<=0.05, positive excess after each deletion, on strict nonoverlap and
with the margin, and an excess of both types of concordance separately.
Otherwise inconclusive. For cosine checks require the same overall support
and adjusted tail, positive observed and excess scores and positive
excess in the same safeguards. Nonpositive observed or excess fails
that specific prediction. Never call a negative result evidence for
the opposite without another test. Rotations do not remove local drift,
changing callers, selection, annotation bias or shared circumstance.
Their tails are conditional reference ranks, not independent samples.
Verify separately before reporting. No inference of hearing, intent,
causality or meaning. New evidence requires identified callers and
independent encounters.
