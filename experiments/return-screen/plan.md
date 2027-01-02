# Which shared clicks were knowable before the wearer returned?

T02 · @ormeilu with OpenAI Codex · 26 December 2026 · exploratory timing audit

Closest is [#3159](https://github.com/DenisSergeevitch/whales2human/pull/3159)
on the very same 14 spent dates as [#1807](../../theories/failed/recent-starts.md).
If the forecast loss from dropping whole A codas comes mostly from a
collision with the returning B itself, the loss from conflicts visible
before the forecast should be **less than half** that from full rows.

I saw the parent scores, code in main, #3159's report (+.053138 nats per
return for presence, +.027473 after screening) and #1807's inspection of
double cues. I have not split all the conflicts at the prediction time.
[T-2538](../../theories/current/double-marks.md) repaired clicks and
tested near misses. Here we keep the marked outcomes and ask which
removals require looking ahead. The earlier sensitivity check is valid
as a retrospective check. This audit could establish how much of it
one could reproduce from earlier clicks alone, without interpreting a
missing response or passing a listener check. Respect the
[joining stop](../../theories/current/joining-summary.md#next-test).
No reservation, new data or request in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Exact replay population

Follow [#1807's plan](../recent-starts/plan.md), using its
[code](../recent-starts/audit.py), [#1336](../off-beat/score.py)
and [#737](../wearer_join.py) at a2aac97bdf.
Verify [both hashes](../wearer-join.sha256). Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) supplies all marks,
Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) only dates.
Fieldwork by Gero and the Dominica Sperm Whale Project. Link only.
Join by codaNUM2018, last S01 row per key, normalize day/month/year
with slash or hyphen, assign Tag its modal available date (first seen
breaks ties). Stop on undated tags. Hold out each whole date including
all overlapping tags, excerpts and reannotations, train on the rest.
2014-04-16, 24, 29 · 2015-03-02, 19, 26, 31, 04-01, 07, 10 ·
2016-04-12, 24, 05-12, 13. Only the two tables enter. Individuals
and units recur.

Sort each Tag by TsTo then line (header 1). Focal 1.0 is B, 0.0 A
(pooled local Whale labels), others supply cluster and duplicate checks
only. Sum nClicks−1 gaps up to 40 in 10^-22 seconds, stop before a
nonpositive gap. Reach is last recovered click. Complete requires all
clicks and nClicks ≤40. Join starts ≤30 s past running maximum reach.
Flag both rows on different tags of a date with ≥1 B, equal counts and
all stored gaps through min(nClicks−1,40) within 2 ms inclusive,
irrespective of time. Incomplete A blocks [reach, reach+7 s).

From each complete B end E reject a flagged origin, any flag from start
to reach touching [E−60,E], next B start ≤E or E blocked. Stop at
earliest E+60 s, cluster reach, later block start or later flag start.
Require positive follow-up. Stop sooner at next B start, counted if
in cluster, by limit and strictly before a flag. Each return competes
with all other retained waits on its tag lasting at least that long
minus 1 ns. Parent floating seconds for selection and B due. Exact
t = member E + event onset − event E. Predict just before t which
wait ends in a marked B start at t. This conditional choice has no
fixed bin width. Roles, eligibility and annotation coverage remain
retrospective, even when the features respect t.

## Compare three readings of the same recent start

Use all prior starts on tag. Base includes B due within 0.5 s of t
(origin start plus its spacing from preceding B if same cluster and
1.5–8 s inclusive), separate missing due indicator, log(1+count) for
B in [t−60,t) and A in [t−60,t−1), and any projected A beat within
0.5 s inclusive. Project p and 2p from latter of every successive
same-role A pair spaced p in [1.5,8] s, projection length ≤12 s.

Add log(2) if any A starts in [t−1,t) and survives, else 0. Only
this term changes. P keeps all. H removes A if **both** an A click
and a B click strictly before t on this tag fall within 1 ms inclusive
of one another. F removes A on the same rule anywhere in both rows,
including at and after t. Use every recovered click of every B row,
including flagged and incomplete rows. Counts of multiple survivors
never matter. For each A the first time a conflict becomes observable
is the minimum over qualifying pairs of the later click. At each
actual return separately count lost H exposures restored by ignoring
just that B row in F. Also restore only this subset of actual exposures
at fixed F weights, leaving competitors unchanged, to measure direct
outcome dependence. This asymmetric diagnostic is no forecast.

Fit each model separately on other dates by maximizing summed log
softmax probability of actual returns within their comparisons minus
half squared coefficient norm, no intercept. Score held-out mean log
probability minus base in nats per return. Stop on failure to reproduce
457 flags, 1,002 waits, 959 events, 100,565 members and P and F gains
above within .000002. Require P>F and H−F > (P−F)/2 pooled **and**
after removing 2015-03-02 (most returns) and refitting. Otherwise
reject majority attribution to later information. Require at least
half the H→F lost actual exposures restored by ignoring the target B
row in each sample to attribute it specifically to returning B. Report
equal-date means and range deleting one date from held scores without
refitting, dates, views, wins and losses, event lines and misses.

Controls: shift H's cue window alone back eight seconds to [t−9,t−8)
with both clicks before t−8, refit against unchanged base. Compare H to
this disturbed alignment. Recompute H and F gains shifting all A clicks
and starts ±1 ms including for base, keeping B and cohort fixed. These
are edge checks, not clock bounds. Check H after deleting marks ≥t and
adding a B click exactly at t. Same receiver, no clock correction.
Unverified sources, attachment, echoes, masking, movement already
under way, coverage and direct arrival times preclude a claim about
hearing, silence or two animals responding.

Run python3 -I experiments/return-screen/score.py "$D" --detail and
check.py "$D" with NumPy and SciPy. Independently rebuild the counts and
primary gains from CSV using the alternative #737 reader.

## 26 December, after the primary run

P and H agreed on every presence flag and ignoring the returning B
restored all 47 lost exposures. To explain the equality, count members
where any A in the cue window starts at or before that wait's E, and
those with at least one A already in conflict before t. For each restored
return, report when the last candidate A surviving H first conflicts
with the returning B (maximum of the first conflict times, among
candidates restored by dropping this B). Count at t versus strictly
later. These are descriptive checks only. Keep the decision unchanged.
