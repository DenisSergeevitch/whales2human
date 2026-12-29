# W03 · Can a bottom reflection hide the cue?

28 December 2026 · @ormeilu · exploratory timing audit with Codex

Closest is [#3384](../../discoveries/paired-starts.md#could-surface-echoes-hide-the-first-gap)
on exactly the same two excerpts of sw085a, 26 March 2015. A **single moving
layout** fitting ten marks with B emitting its first click strictly after A's
second click reaches B would break the timing veto for that path family,
whereas a feasible list of independent delays alone would leave it open.

[Shared rhythm](../../theories/current/shared-rhythm.md) asks what B could
use before starting. At first direct receipt of A2, has B already started?
Allow instantaneous action. A surface or bottom path to B takes no less
time. A first-click cue, B's earlier pace, a shared event or preparation
before receipt remain rivals even if there is time. No live prediction or
exclusion of absent responses. Complete trains and depth are retrospective.

## Data already seen

I read the W03 margins, [voice audit](../../discoveries/paired-starts.md#voice-check),
[#233](../../theories/failed/inside-opening.md), [#1355](../../theories/current/w03-delayed-pick.md),
#3384's depth and reassignment results and [#57](https://github.com/DenisSergeevitch/whales2human/pull/57)
on excess distance. [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
requires feasible emissions on S09 and [#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249)
challenges second-click membership with S07 stereo. Neither supplies
localization for these March examples. Issue #1062 already records a Jacobs
request. No new sample, training, holdout or reservation. All tag views,
S19A reannotations and S06 pressure share this one development day.
Omit either excerpt and report the other. Omit the date and nothing remains.
Exclude May A6/b6 (uncertain peaks, no matching depth here).

Rebuild [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) from
the [dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
(SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2,
stop on mismatch, Gero and DSWP collection and annotation, Zenodo copy CC BY 4.0).
Use [#1355's reader](../w03_delayed_pick.py) at 26b27237f9. Header line 1,
1784/1785 in sw085a002_9376 and 1917/1918 in sw085a003_20590. Two different
local Whale roles, nClicks five each, TsTo plus cumulative ICI1–4 in seconds
on one recorder, first row earliest, ten marks separated by >4 ms.
For each role take the latest earlier start in this REC, ending before the
pair and beginning within 16 s of its own next start. Require four positive
opening gaps spanning 360–600 ms, maximum ≤1.5 times minimum. Abstain on
screen failure. Fixed histories are context only. No silence inferred from
missing rows, no second-tag votes or wearer inference from loudness or IPI.
See [known faults](../../tools/known-faults.md). Use only the published
[#3384 depth bounds](../w03-surface/README.md) from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
v2, CC BY 4.0, inside attachment and clear of pressure faults. No new
pressure processing. No independent calibration of path, clock or filtering.

## Score and falsification

Per pair minimize the number k of marks taken from a single flat bottom
bounce rather than direct or single flat surface paths. A bottom pick can
hide its own earlier direct peak. Exactly one mark per emission, no extra
clicks, no double reflections. No constraints on path amplitudes. Keep
both membership and ordinal fixed first (earlier row A), then allow every
bijection of ten marks to A1…5, B1…5, including crossings. Apply the W03
split to **emissions** of each source in ms. Gaps 1–2 each 200–320, 3–4
each 100–200, first two sum times five ≥ last two sum times seven.
Compare k=0, one and more. Expect one bottom pick insufficient at
1917/1918 even with reassignment, but enough at 1784/1785 with fixed
labels. A strict witness defeats insufficiency. Infeasibility even for
ties defeats sufficiency. Otherwise report a bracket, never count a
relaxation as a physical fit.

Assume uniform 1450–1550 m/s, all trajectories ≤10 m/s, common clock,
independent ±2 ms per mark including picking and timing per #233. Recorder
depth at a mark ≤9.688565 or 12.369039 m respectively per #3384 (use
their published surface delay limits rounded up to 13.457 or 17.180 ms).
Bottom depth unknown, constant per excerpt. For a necessary test let each
direct recorder arrival be at most mark+2 and at least mark−2−surface
limit unless counted as bottom, then drop the lower bound. If A2 reaches
B before or at B1, its direct recorder time cannot exceed B1's. For each
source an emission gap g allows a direct arrival gap in
[g·1440/1460, g·1460/1440] by endpoint motion. Test k=0 through 10 in
order using exact linear rational feasibility with discrete assignments.
Repeat with #3384 wider limits 24.975 and 30.011 ms. Dropping the receipt
condition should admit the original direct calls as a control.

For sufficient examples put A, B and recorder at common depth 6 m (first
pair) or 9 m (second), at x=30, 7.5 and 0 m, all translating at 1 m/s
perpendicular to that line. Choose speed sqrt(1500²+1) m/s. Flight time
in ms is the initial direct or image distance divided by 1.5. Hence direct
times are 20, 5 and 15 ms for A to tag, B to tag and A to B. Let A bottom
excess D vary freely above zero, bottom depth h + sqrt((30+1.5D)²−30²)/2
where h is common depth. Search direct picks plus A bottom picks, exact
rational constraints on D, errors and emissions, require strictly positive
receipt slack. Report any witness at the first successful k, check every
path independently including the moving endpoint by squared range.
No assumption this layout or bottom occurred. If bounds differ, preserve
both. Independently check decisive exclusions by arithmetic or a second
solver formulation. Abstain on disagreement. Run with Python 3 and
z3-solver 5.5.0.0 from the root:

    python3 -I experiments/w03-bottom/score.py /path/to/sperm-whale-dialogues.csv

One counterexample suffices for a timing implication. No population power,
translation check or inference of hearing. The next test needs localized
callers, direct peaks and measured reflection paths.
