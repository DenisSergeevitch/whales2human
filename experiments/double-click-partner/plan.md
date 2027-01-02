# Do short double-click marks predict another tagged whale's next depth?

2027-01-01 · @linwetalion with Codex · new exploratory forecast.

The closest movement test is [T-163](../../theories/failed/buzz-depth-target.md),
on the same four Norwegian 2019 encounters. It found no improvement
from a feeding-buzz start. [T-3107](../../discoveries/double-clicks-as-blackfish.md)
instead identifies short double/triple-click annotations accidentally
filed as dolphins. We test that different acoustic distinction while
already including ordinary buzzes and regular-click activity. A positive
depth forecast beyond both animals' histories would distinguish an
informative double-click cue from ordinary pursuit/dive activity. A
failed forecast retires only this fixed rule, never communication.

This is a new branch and question, separate from T-5436. All four
encounters are heavily reused; no holdout or biological replication is
claimed. Before this plan we read T-163, T-1655, T-3107, the listener,
dive and slow-click guides, known faults and open PRs/issue #1062.
We saw only input headers, tag and label totals (186 dc marks, including
11/2 on 241a/b, 24/2 on 244a/245a, 47/24 on 255b/c and 5/1 on 259a/b).
We have not joined dc with another tag's future depth or run this score.
Other researchers' movement results are known; this study is exploratory.

## Sources, credit and reuse

Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen,
Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025),
and the 3S-2019-OPS field teams for distinct tagged animals, movement
and acoustic annotations. Revision 0a36e4c7cccc514bf19796b3ae5f087bda9d4904,
Supplementary_data.Rdata SHA-256
aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Article CC BY 4.0, separate repository-data licence not identified;
keep this source file outside the public tree, no redistribution.
Read it with rdata, never execute the supplied R code.

Use Burslem, Miller and Isojunno, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
OSF g698z v1, CC BY 4.0, 3S sound-audit teams. Credit @rskvazh and
reviewers of T-3107 for the permitted [extract](../dc-blackfish-audit/extract/README.md).
Use the existing audit_dw and audit_rc_buzz CSV.gz extracts, respective
SHA-256 17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60
and 68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d.
Do not duplicate the extract. Original source workspace SHA-256
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9.
Publish only original code and derived summaries/row locators, no
source rows, notes, exact positions, audio or contact with researchers.

| Encounter / split group | Pair used in both directions | Same-event views kept together or excluded |
| --- | --- | --- |
| 2019-08-29 to 30 | 241a/b | S160W/S2648R/S429C and field plots share this event |
| 2019-09-01 to 02 | 244a/245a | both tags and reexports one group, despite different attachment dates |
| 2019-09-12 | 255b/c | 255d pressure failed, excluded; other tags/views never independent folds |
| 2019-09-16 | 259a/b | both devices and reannotations one group |

Use no other dates. Pair selection is from published deployment
identities, never synchrony. Distinct devices do not prove proximity:
only 241a/b has positive field evidence of sustained proximity;
244a/245a and 255b/c have large separations during later exposure
intervals, and 259a/b is uncertain ([T-401](../../theories/failed/norway-pair-separation.md)).
Even a prediction cannot establish hearing. No progress-bar listener
check can pass on these records alone.

## Cue, clock, assignment and failure conditions

A is a cue-recording tag; B is the distinct tagged recipient candidate.
The cue is at least one complete label_orig == dc event whose onset is
in A's minute [u,u+60) and whose end is <=u+60. Exclude dc notes containing
the case-insensitive words stranger or noise. Report those counts and
the unrestricted-dc sensitivity. Keep every other recorded dc, including
ambiguous notes, explicit as unresolved source attribution. These may be
double/triple/hiccup clicks rather than a call, and may include another
source or echo. RC containment is a sensitivity, not validation.

Source independence is not established for each dc. We therefore test
an anonymous recorded cue against independently measured B depth,
not an identified emitter's signal received by an identified listener.
The auditory field team's tag attribution and T-3107 short-gap evidence
do not prove a direct path for every event. No raw sound recheck here.

Use S160W datetime as minute-start UTC seconds; require 60 s spacing
within each tag (absolute tolerance 1e-5 s). Audit GMTtime is UTC Unix
seconds; use it directly, no offset fitted from B behavior. For each tag
print median and range of GMTtime-sfromtot as a clock diagnostic. No
cross-tag alignment estimated or parameter chosen from synchrony.

At B minute start t, choose the latest A minute starting at u with
u+60 <=t-30. Thus donor-minute end precedes t by [30,90) s. All donor
features refer to completed measurements through u+60; B motion ends at
t. Forecast y=B.depth_first(t+60)-B.depth_first(t), positive down.
Layer=(A.depth_first(u)+A.depth_first(u+60))/2; s=sign(layer-B.depth(t)).
Both layer and B depth must be >=100 m, with |gap|>=50 m. We are
predicting signed movement, not actually reaching a whale horizontally.

Use both directions of each pair. Require five consecutive prior
minutes on each tag, current B depth, finite A depth at u+60, finite
depth_first and fluken in all feature windows, and baseline mask true
from B t-300 through t and from A u-300 through u+60. Do not require
B's future baseline or future behavior for eligibility. Missing/nonfinite
future depth or absent t+60 is a separately reported unscored follow-up.
Reject nonfinite timestamps, negative sound duration and duplicated
tag/time keys. Report exclusions in that order: B history/mask, A
coverage/mask, missing inputs, depth/gap, missing follow-up.

Never use native BUZZ_pres (known 257 incorrect zeros), model state,
NF_prob, LRS_prob, DW_2h, BF_2h, tt_reco_bf, GMOO_tsince, headings,
coordinates, or S2648R zero-valued strokes. Build BUZZ starts from
audit_rc_buzz, counting complete events starting in the half-open bin.
Build RC marked time as the union of RC intervals overlapping that bin,
clipped at its end. Completion/continuation marks are annotations, not
verified recording coverage. Report native versus rebuilt buzz flag
disagreements on selected input minutes; the native flag never decides
eligibility, training or the primary score. This avoids repairing a
broken field by interpreting a zero as silence. No continuous absence
of buzzing or dc is inferred from an unmarked bin.

## Baselines and the one frozen update

For history of either tag at minute start k, use: current depth; five
previous depth differences newest first; absolute latest difference;
sum of latest three differences; latest stroke count and five-minute
mean strokes; latest BUZZ count and five-minute mean BUZZ count;
latest RC seconds and five-minute mean RC seconds. These 14 features
only use completed bins. B-only H uses that vector. Context C adds
A's same history, A's completed minute depth change, stroke count,
BUZZ count, RC seconds, layer-minus-B-depth, its absolute value and
its sign. Add log(1+elapsed seconds/60) from each tag's first row to C
to absorb slow progress through a recording (two features).

In each leave-one-whole-encounter-out fold fit ridge on all eligible
training rows, training population means and SD (zero ->1), free
intercept, penalty 30 on summed squared slopes. Equal rows for fitting.
H and C predict displacement; a third ridge with identical C inputs
predicts cue flag q, clipped to [0,1]. No target-group fitting/scaling.
No event from the held-out group informs fitting in either direction.

F=C+5*s*(dc_flag-q) metres. Five metres is one tenth of the minimum
layer gap, copied as the update scale from T-163 for a different cue.
Predict more toward A's recorded depth after an unexpected dc mark,
less after an expected mark is absent from the annotation. No fitted
multiplier. Compare H, C, F, persistence (last B depth difference),
reverse C-5*s*(flag-q), and unconditional C+5*s. Score MSE within B,
then equally over two directions and four encounter groups. Report RMSE
as square root of this same weighted MSE, not an average of square roots.

Numerical candidate requires at least 1% lower MSE than H/C/persistence,
positive gain on >=3 of 4 groups and no loss on 241a/b, beating reverse
and unconditional, plus rotation p<=.05. Before interpreting that rule,
support requires >=100 scored forecasts overall, >=20 cue-positive
forecasts overall, and >=3 groups with >=3 cue-positive and >=20
cue-negative forecasts. Insufficient support is INCONCLUSIVE regardless
of score. With support, nonpositive overall gain versus C or >=2 group
losses retires this rule; otherwise incomplete guards mean INCONCLUSIVE.
Any numeric pass remains source-limited, exploratory, not a listener
discovery. Do not equate repeated minutes with independent whales.

## What this design can detect, before the actual score

Four reused groups cannot provide a one-sided .05 exact sign test even
if all signs agree (minimum 1/16); no biological absence is inferable.
After selecting predictor rows but before using actual future depths,
simulate outcomes from 40 m Gaussian minute noise with within-direction
AR(1)=0.5 and a shared group intercept SD 10 m. Effects are 0, 2.5 and
5 m times s*(flag-q), with q the other-groups fitted cue probability.
Run the complete H/C/q fitting, score and decision rule for 300 draws
per effect, seed 5460; repeat for 5 m after dropping the largest group
(candidate requires all remaining three positive) and after removing
each tenth selected recipient minute by sorted time (index 0,10,...).
Count candidate detections, unsupported draws and errors over all 300;
report Wilson 95% intervals. This measures only declared synthetic
scenarios and pipeline sensitivity, not empirical whale power. Failure
to recover the 5 m update in >=80% means no exclusion of that effect
from an empirical miss. Proceed as a forecast test, retaining that limit.

## Challenges and independent check

Primary null: 999 rotations, seed 5461, of A's unsigned flag-q residual
within each direction and uninterrupted joint-baseline run. Use uniform
nonzero cyclic offsets; singleton runs stay fixed. Keep layer direction,
all baseline fits and eligible B outcomes fixed. Report movable groups,
null median and add-one upper-tail of C-minus-F saving. Rotations can
break slow shared context; even passing cannot prove reception.

Report every encounter/direction and removal of the largest group with
full refitting. Repeat after B was not moving toward the layer in the
last minute (s*last_change<=0); when only 241a/b is graded using other
groups' training; and with a uniform extra 60 s donor lag, rebuilding
selection and fits. Also give unrestricted-dc and dc whose onset lies
within an A RC interval; neither may rescue a failed primary result.
Report original versus variants and all named errors. No tuned cutoff.

Synthetic invariants before scoring: a donor bin cannot extend into t;
change every later B stroke, depth beyond current and donor mark after
u+60 and confirm unchanged issue keys/features/cue; insert a mark exactly
u+60 and verify it belongs to the next bin; plant a correct 5 m update
and compare with an agreeing zero-effect case; signs/gap and missing
coverage controls. Future endpoint absence changes follow-up status only.

An independent program reconstructs eligibility and features using
Python lists/bisect and decimal integer-microsecond times, fits by a
separate Cholesky ridge solver and independently scores all six models.
It can share a checksum-verified R-to-primitive adapter but not the new
selection, fitting or scoring functions. Finish its calculation before
importing the scorer for comparison. Compare all source row keys,
features within 1e-6, forecasts within 1e-6 and weighted MSE within 1e-5.
Directly recount all cue-positive locators and top winning/losing cases.
Both implementations authored in one session; no external review claimed.

Commit this plan before code scoring. Open one new draft, use its real
PR number and preserve this commit. Complete result/argument, all three
ledgers and indexes, privacy/link/replay checks, and mark complete work
ready even if negative. Stop after these fixed tests. No threshold
search, raw-audio hunt or modification of T-5436.

~~~sh
python -I experiments/double-click-partner/score.py /external/Supplementary_data.Rdata --output /external/result.json
python -I experiments/double-click-partner/check.py /external/Supplementary_data.Rdata /external/result.json
~~~

Python 3.11+ with numpy, pandas and rdata; no supplied R code executed.
