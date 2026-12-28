# Can an opening warn B before A adds a click?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory T02
[shared rhythm](../../theories/current/shared-rhythm.md) timing audit.

Closest is [#3731](https://github.com/DenisSergeevitch/whales2human/pull/3731)
on the very same 14 Dominica dates below. If the opening already
distinguishes a continuation, its intervals should beat the frequency of
that form at the same click and previous count on other dates and warn
before some of the 14 starts already marked by the extra click.
[#3378](../../theories/failed/count-at-entry.md) censored counts at B's
return. Here we issue at successive **A** clicks without knowing B's
return time. [#3754](https://github.com/DenisSergeevitch/whales2human/pull/3754)
concerns overdue B, excluded here. See [coda choice](../../theories/current/coda-choice-summary.md)
and [joining](../../theories/current/joining-summary.md).

I read these studies or plans, [T-392](../../theories/current/extra-click.md),
the 42-case result and breakdown, [#3388](../../theories/failed/pause-prefix.md),
the CSV header, the ledger, faults, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh synchronized evidence located. No reserve, new scores or
independent test. This can settle how often a specified decoder could
give advance warning on the table clock, no Listener check.

## Same opportunities, earlier decision

Reconstruct from Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Copy [#3731's sampling and clocks](https://github.com/ormeilu/whales2human/blob/fa829669568867f67b504e2dfa2abea604cafaf8/experiments/extra-deadline/plan.md).
Use every excerpt of the first sw tag only. Hold out each date with
all copies, including other tags, S01, S06, S07, S28V and reannotations.
Join March 31 and April 1 across midnight. No partial dates, other
sources or animal generalization. Wearers and groups can recur.

    2014-04-16 106a 106b
    2014-04-24 114b 114a
    2014-04-29 119a 119b
    2015-03-02 061b
    2015-03-19 078a 078b 078c
    2015-03-26 085a
    2015-03-31 090a 090b
    2015-04-01 091a 091b
    2015-04-07 097a
    2015-04-10 100b 100a
    2016-04-12 103a
    2016-04-24 115b
    2016-05-12 133a 133b
    2016-05-13 134a

* Block by Tag, REC, Bout, splitting 091a at 6432 s by start for
  skipped time. Sort by TsTo then line (header 1). Local Whale number
  only. From TsTo add decimal seconds ICI1 through nClicks−1, at most
  40 gaps, stopping before a missing or <15 ms gap. Keep visible marks.
  No offsets, notebook, Focal, IPI, pair, type or Date fields.
* For each A at s take last same-role row R starting strictly before s,
  2–10 s earlier inclusive. Require n ≥3 R marks strictly before s,
  last ≥400 ms earlier. For each different B with two or more starts
  strictly before s take latest t and preceding interval P in [0.5,8] s.
  Require D = t + 1.25P > s. Keep first B start b ≥ s if b ≤ t+12 s,
  else unknown. No substitution.
* With at least one such B, issue once per A at **each** click k = 2
  through n observed by s+1.35 s with every gap through k within 20%
  inclusive of R's corresponding gap. Stop on first violation. The
  binary form is a repeated opening with a prompt extension versus
  everything else. Positive if k=n qualifies and click n+1 arrives
  strictly before click n + 400 ms. Even if A later breaks the match
  or stops short, score every issued prefix. Count extensions after
  the window separately among qualifying n. An extra mark certifies
  at least n+1 recorded clicks, never the final length.

## Distinguishing a forecast from confirmation

Fit outside the held group, separately at each (n,k). Baseline p =
(positives + 1)/(training A rows + 2), the type frequency at this
stage. For q take 25 nearest rows by sum over the k−1 gaps of absolute
differences of natural log A gaps plus absolute differences of log
A/R gap ratios. Tie by lower A line. Use the same smoothing. Below
25 training rows set q=p and flag unsupported. Define first warning
as earliest q giving at least twice p's odds (same multiplier as
#3731). Also count those first warnings reaching 0.5. Doubling a rare
risk need not make continuation the likely outcome. Check false alarms
on all A rows ever issued and give equal-group Brier losses (mean over
issues within A, then A within group, then groups).

Map first warnings back onto **all** #3731 extended A,B pairs.
For each known return compare b to warning and extra mark separately.
Missing warning stays missing. Print line keys, k, p, q and margins.
Direct paths at common speed give excess travel
(AB + B-to-recorder − A-to-recorder)/speed ≥ 0, so a mark ≥ b
has no lead even at zero excess. Count strict leads also after 100 ms
excess (stress, no estimated distance or reaction time) and flag
absolute margins ≤7 ms at zero as uncertain. An echo or missed direct
arrival can reverse this. No sample rate, drift bounds, attachment,
movement, independent voices or audibility inferred.

## Does the cue help forecast a late B?

Use the **first possible** issue at k=2, not selected alarms. Require
issue h < D, no B start in [s,h], no A restart in (s,h] and no A
mark through h within 2 ms inclusive of any other row's mark through
h in block. Lock earliest h then lowest A line per last B line.
Score only known b. Late means b>D. Verify eligibility and features
after erasing later marks and adding a B start exactly at h (must
exclude). Baseline on other groups' scored rows uses 25 nearest
(all if fewer, tie by A then last B line) by summed absolute
differences of ln P, (s−t)/P, (h−t)/P, ln(s−R start), ln n and
ln(1 + all starts in [s−8,s)). Use (late+1)/(neighbors+2).
Double odds if warned at click two. Compare to moving the warning
one scored position forward cyclically within block and ordered role
pair in h,A line order. Average squared errors within group then
across groups. Common pace or A following B could explain both.

Repeat both tests deleting each group with refit, including 061b
(mixed roles and missed marks), and separately dropping whole-row
collisions offline. Drop A if it or R has any mark within 7 ms
inclusive of another row in block. For pair analyses also drop if
either B history or known return does. No replacement of locked
pairs. These [fault checks](../../tools/known-faults.csv) cannot
repair masking, surface gaps or echoes. A missing row never proves silence.

## What could this study detect?

Require ≥.005 Brier saved (one full error per 200, as in #3731)
for each forecast, positive savings after every deletion and collision
check. For the opening also require a strict warning lead among the
14, for B beat rotation with at least one changed bit and both warning
states in six groups. Nonpositive primary saving rejects that update,
otherwise missed gates leave it inconclusive. Report deletion ranges
and maximum possible B saving if all warned predictions were perfect.
Six independent informative signs could still give 1/32 one-sided after
one loss under fair signs, four at best 1/16. Shared training, repeated
animals and unknown detection preclude a power claim. No inference of
absent response. Independently rebuild warning times and decisive counts.

Run Python 3.10+ from root with the external CSV path.

    python3 -I experiments/early-extension/score.py CSV --rows
    python3 -I experiments/early-extension/check.py CSV
