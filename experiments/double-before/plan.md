# Are the double clicks on a search train early enough to predict a pursuit?

2 January 2027 · T-3107 · @weals-theater with OpenAI Codex · Exploratory.

[#3107](../../discoveries/double-clicks-as-blackfish.md) found 186
2019 marks coded dc among DW rows. 92.47% lay within 60 s of a
feeding buzz on that tag. The published distance counts both orders.
**Two seconds after a dc onset, can we predict a new BUZZ in the
next 30 s better than from earlier search on that same tag?** Does
anything similar appear when the target is instead a second tag
already searching? A DC may simply be logged around a nearby pursuit,
including one already underway. Other rivals are normal train age,
local feeding intensity and common prey. I read the published
near-buzz and clock checks, [listener guide](../../theories/current/listener-summary.md),
[#4606](../../theories/failed/buzz-opportunity.md), saw input schemas,
three sample dc rows and the dates of dc events, and reused the
ordinary and pursuit marks in other tests. No reserved observations.

## Inputs

Only [#3107's S2648R extract](../dc-blackfish-audit/extract/README.md),
SHA-256 as stored, OSF v1, CC BY 4.0. No padded minute flags.

* s2648r_audit_dw.csv.gz
  `17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60`
* s2648r_audit_rc_buzz.csv.gz
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`

Use all rows where label_orig is dc. Stop unless 186. Keep one per
tag and onset. For RC and BUZZ use the label field. Use GMTtime in
UTC, separately round float seconds times 1,000 to nearest even ms
for times and durations then add. Discard nonfinite and nonpositive
RC and BUZZ durations. Merge touching or overlapping intervals within
tag and label, start inclusive and end exclusive. Do not use dc
duration or notes to select rows.

Keep these encounter groups together including overnight, other
views, retagging and repeated tags. Prefix sw19_ throughout.

* 241a/b, Aug 29–30
* 243a, Aug 31
* 244a/245a, Sep 1–3
* 248b, Sep 5
* 250a, Sep 7–8
* 253a/b/c and 254a, Sep 10–11
* 255b/c/d, Sep 12
* 259a/b, Sep 16

All 2019, including sonar periods. Dates refer to cue coverage.
S160W, S429C and S300F where available are spent views. No split or
cross-tag training. The S429C alias on 243a is outside these files.

## Eligibility and earlier opportunities

Nominal cue s on tag A. Issue t = s+2 s. On target X require
a continuous RC covering [s−5 s,s), no BUZZ overlap with [s−10 s,t),
and RC or BUZZ records beginning by s−300 s. For A also require
no previous dc in [s−30 s,s). Primary X=A. Separately forecast
X=B when **both** meet these conditions (no prior dc on A only),
using both directions of pairs 241a/b, 244a/245a, 255b/c, 259a/b.
On B exclude any dc in [s−30 s,t). No progression or hearing claim.

Outcome is a new listed X BUZZ start in [t,t+30 s). Require a
mark of RC or BUZZ on X reaching at least t+30 s for scoring.
Reaching that boundary only establishes the span of the list.
Abstain without follow-up. A zero means no listed start.

For each X use only earlier RC runs on the same tag. In each place
s' the same number of milliseconds after that RC start as s after
its RC start on X. Require the same X search, prior BUZZ and 300 s
coverage conditions at s'. Require no dc on X in [s'−30 s,s'+2 s).
Require s' ≤ s−300 s and exclude the current RC. Do not restrict
events after s'+2 s. As the current mark establishes later coverage,
score the same 30 s outcome. Rank by summed absolute differences
from X in three features computed at each anchor.

* log2(1 + seconds since last BUZZ end), cap seconds at 300 and
  use 300 if none. Use only ends at or before the anchor.
* BUZZ starts in the preceding 300 s.
* RC seconds in the preceding 300 s divided by 60.

Both preceding windows include the left endpoint and exclude the
anchor. Ties prefer more recent controls. Use up to ten nearest,
require five. The ordinary risk estimate p is (hits+1)/(n+2).
Compare p with p+.15(1−p), and p−.15p. Score Brier error equal
cases per group then equal groups. Reuse of earlier controls allowed.

## Decision and checks

Vote only on A. Require at least five groups with three or more
scored cues, scoring all represented groups. Otherwise unresolved.
Retire the rule unless the increase beats ordinary and decreased risk
overall and ordinary risk in at least five groups. Any lead must beat
ordinary risk after each group omission, dropping 243a and dropping
all rows whose same-tag dc notes mention buzz (case insensitive,
substring). Also require it to help when the outcome is restricted
to [t+5 s,t+30 s) for both cases and controls with the same histories.
Otherwise unresolved. A lead would describe a timing pattern in annotations.

Show support, errors, examples, UTC dates, control reuse, the same
delayed check and ±5 s A clock shifts on the paired reading, with
all A marks shifted together. Check the primary computation with a
second program. The small group count permits no absence inference.
A decisive next test would assign double clicks from sound blindly
before looking for the next buzz on synchronized nearby tags.
