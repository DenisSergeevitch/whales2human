# Which pace forecasts can we check if we start with two whales?

25 December 2026 UTC · @khakhulin with OpenAI Codex · exploratory audit before scoring

[T-2310](../../discoveries/own-pace.md) by @abarsegov finds little added by
another whale's pace after including the apparent listener's own on the
same Gulf of Maine deployments. Starting with two distinguishable tracks
**now**, how often can we check the next pace of one, and could missing
follow-up alone reverse which forecast wins? This asks what can be
predicted at the earlier end of the link. It does not contest the
retrospective regression.

The [listener guide](../../theories/current/listener-summary.md) calls
for controls for earlier behaviour and shared conditions. T-2310 found
+0.68 own and −0.05 other in 144 later tracks with both histories,
and +0.02 for the other in 71 with both in one earlier file. We knew
these and the earlier and interior results. We also saw
[T-2671](../../theories/current/surely-other.md) on mistaken identities,
[T-2444](../../theories/failed/faster-side.md) on subsequent **bearing**,
[#2389](https://github.com/DenisSergeevitch/whales2human/pull/2389)
on company, and [#2845](https://github.com/DenisSergeevitch/whales2human/pull/2845)
on simultaneous pair resemblance. None counts how much a missing
future **pace** could change this forecast comparison. The rival is
ordinary persistence and drift toward a local pace, with selective
reappearance of particular tracks. A second rival is mistaken identity.

## Data and previous use

Use only the 13 [hash-locked tables](tables.sha256) at
[b0a7707](https://github.com/DenisSergeevitch/whales2human/tree/b0a7707034a45e5b70009126d512564daf532780/experiments),
also hashed for T-2444. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
by UNH and JASCO Applied Sciences, 2025, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12).
The archive requests citation and gives no warranty. Credit @yesetsissenov
for bringing the archive here and @abarsegov for direction tracking,
pace and peaks (T-2022, T-2310). No sound redistribution or new audio
measurements. All available dates of the original nine T-2310 deployments,
all previously used. Inventory dates and headers checked here. No
reserved sample, training, selection by outcome or new encounter.

| Deployment and first to last file in the pace table | Prefix of aeon/*pace.csv | station_day without final eight digits | Panel |
| --- | --- | --- | --- |
| 2022 · 20220202–20230209 | sides- | aeon1 | entrance, earlier |
| 2023 · 20230215–20240116 | empty | aeon1-nec | entrance, later |
| 2024 · 20240426–20250409 | last- | aeon1-nec | entrance, later |
| georges2022 · 20220222–20221031 | inner- | aeon2 | inside |
| georges2023 · 20230222–20240213 | sides- | aeon2-ecs | inside |
| georges2024 · 20240410–20241112 | inner- | aeon2-ecs | inside |
| jordan2023 · 20230219–20231020 | inner- | aeon4-job | inside |
| wilkinson2024 · 20240416–20250224 | inner- | aeon5-wib | inside |
| basin2023 · 20230407–20231027 | inner- | aeon3-geb | inside |

No links across deployments. Keep all directions on each UTC date
together, even at different sites. A whale could recur on other days.
The main estimate uses all issued forecasts with equal weight and
reports each panel, deployment, date and whole-week sensitivity.
A separate reconstruction of the older result uses its original panels.

## Reconstruct the published comparison

Recount the three panels from the tables under [T-2310](../who/plan.md)
and its [implementation](../who/who.py) before interpreting differences.
For this recount only, use float64 and the rounded table hour. For each
track subtract from its natural log pace the mean log pace of **all**
tracks in its deployment at absolute time difference <180 hours,
including itself. Use the clear peak and trace rules below but with
binary floating point throughout. Take every clear later track with
both (i) a clear spacing <0.10 ms from it and (ii) a distinct spacing
as defined below, in other files strictly 0.2–1.5 hours earlier.
Regress its centred pace on the two separate means of centred paces
for (i) and (ii), no intercept, one row per later track. Repeat
restricting prior tracks to files containing both kinds for that target.
Neither regression defines the new forecast. Report counts and slopes.

## Issue before looking ahead

Join each pace row to `who/{deployment}-peaks.csv` on recording and
integer whale within deployment. File time is UTC from the name to the
second. One receiver clock, zero relative offset assumed. Use the
[released pace](../adeon/pace.py) as is. The tracker's bearing filter
and copy screen already precede these rows. Pace is the median interval
in seconds from at least 60 steady intervals in a track. The earlier and
later half medians each need 25. Track and peak estimates use the
whole file. The 16 kHz four-channel files last at most nine minutes
[by design](../aeon/plan.md). Issue at file start plus **600 s**.

Use exact decimal thresholds for published peak and angle measurements.
Keep peaks in listed order strictly within 4.3–9 ms. Clear means the
first has height ≥12 and at least twice the next height (missing second
counts as zero). Missing list or missing clear peak gives no identity.
For a trace, look at *all* listed peaks, including those outside the
band. A peak within strictly 0.12 ms of the other's best must reach
both 4 and 15% of its own track's best height. Distinct means clear,
more than 0.30 ms apart and no trace in either direction, as in T-2310.

Take each clear track B once in its file. Exclude B if any other clear
track in that file is within strictly 0.10 ms of it. Among distinct
A's require at least 15° absolute circular separation of mean bearings
and at least 60 s overlap, min(end) minus max(start), as in the
[forward bearing check](../faster-side-plan.md). Use the longest
overlap then lowest integer A. Both directions can qualify. No need
for half-file medians or an eventual match to make a forecast.
A and B are track labels. A pulse interval can recur by chance.
The screens do not establish paths, exclude all copies, distinguish
all voices, or show a particular listener heard the clicks.

Write b and a for the natural logs of the current B and A paces and
c for mean log pace of **all** rows in earlier files in this deployment
whose starts are >600 s and <180 h before this one. With no history
abstain. H = 0.70 b + 0.30 c. Q = H + 0.20 (a − c).
The coefficient 0.70 rounds T-2310's own term. A fifth is its stated
benchmark for a large contribution. The same amount of own history
is retained either way. Also compare b alone, and H with b replaced
by log late B (use b if absent). No fit. To break the time link,
substitute the most recent issued a − c at least 24 h earlier in this
deployment (lowest B number at a tie). On the common subset compare
Q, H and that displaced forecast. The donor need not have a follow-up.
Verify that removing later files changes no predictions.

## Follow-up, selection and controls

In the same deployment look for a file starting **strictly 720 to
5400 s after the original start**. Use the earliest with a clear
track within strictly 0.10 ms of B's peak. Multiple such tracks in
that file mean ambiguous, never go on to a later file. A unique
match supplies y, its log pace. Report all losses from issued cases,
distinguishing no pace rows in the window, no clear peak in them,
no match and ambiguity. Split follow-up by sign of a − c (zero
with positive). Missing means unmeasured, never silence. A result
describes what reaches these selected tables. No continuous coverage,
unambiguous identity, new behaviour onset or direct arrival at B
is assumed. Even with a 60 s relative timing shift the first permitted
file would start after issue, under these duration assumptions.

One case's gain g is |y − H| − |y − Q|. Report mean losses, wins,
ties (absolute difference ≤1e−12), misses, date means, shares of
checked decisions and biggest losses. Multiply log errors and gains
by 100 for display. Resample all UTC Monday weeks of issue with
replacement, across sites together, as many draws as weeks per
replicate. Use 10,000 replicates, NumPy default_rng(2310), sorted
weeks, equal weight per row within the resample. Report percentile
2.5–97.5 limits for checked gain, skipping and reporting empty draws.
Show equal-date gain, largest date and range omitting one week or one
deployment. For a timing check run the same matching algorithm backward
(closest earlier qualifying file) and compare gains on anchors with
both outcomes. This diagnostic uses c containing prior tracks and
cannot be a forecast. For an assignment decoy count matches after
substituting the B peak of the same donor used for displaced pace,
on common anchors. Run without changing our primary decisions.

Recheck eligibility and gains under each of these changes separately.
Require >0.50 ms instead of >0.30 between A and B, as in T-2444.
Tighten only the later match to <0.05 ms. Shift later file starts by
+60 s, then −60 s only for admission to the follow-up window. Finally
use only the earliest issued B per matched future track (lowest
integer B then recording name on ties). This last check conditions on
later data. Report the number gained or lost and any changes of target.

## What can this test decide?

With no model for a missing pace, each unresolved g is bounded by
±|Q − H| by the triangle inequality. Both ends are attainable by
setting y equal to Q or H. Sum actual gains and both limits for the
others, divide by **all** issued forecasts. This is an exact envelope
for arbitrary separate completions, conditional on the links and on
a hypothetical pace existing for every case. It is not a confidence
interval. Also find the fewest checked outcomes whose arbitrary
replacement could erase the sign of the checked total, holding the
issuance fixed. Sort possible decreases in that direction and accumulate.
These are bounds on sensitivity, not counts of errors in nature.

Expect Q to improve upon H. Require at least 50 checked predictions
across ten weeks, positive checked gain with lower week limit above
zero, improvement over persistence, latest-half and displaced rivals
on respective common cases, and a positive lower completion bound
before claiming a robust forecast benefit. If the measured difference
is nonpositive, the prediction loses or ties on measured cases.
If the bounds cross zero, its extension to all issues is undetermined.
No result here interprets an absent response or tests biological power.
The uncertainty this audit can settle is how much the recording and
matching requirements limit an inference from observed forecasts.
Independently rebuild the issue set, links, losses and bounds from
the 13 tables. Run `python3 -IB score.py OUT` then `python3 -IB audit.py OUT`
in this directory, with OUT a new output directory. Never substitute a
different threshold for the main rule.
