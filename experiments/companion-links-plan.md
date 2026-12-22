# Can the paired movement contrast survive a change of clocks?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[AnvarBakiyev's #539](https://github.com/DenisSergeevitch/whales2human/pull/539)
reports regular openings on 142/338 vs 70/653 non-wearer rows near
descending vs level wearer calls (H8). Its post hoc D2 reports 2/3
regular with the wearer descending and the companion level vs 0/4
in the reverse states. I have seen those numbers, the code at
[f298f395](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02_companions.py),
the directed links in #297, the timing checks in #488 and #513,
and earlier motion analyses on these dates. No new holdout.
The seven row identities and their intersection with #297 have
not been counted for this test.

## Primary falsification

Can the same annotated coda be placed on the other recorder for
all seven D2 comparisons? D2 compares two characters of a three-digit
day and raw file seconds. A chance near-coincidence on another day
or at a different moment could produce an apparent movement contrast.
Predict that at least one comparison will fail. Audit the exact D2
order, any-length other wearer marks within strictly 0.2 s and
the original motion lookup. Enumerate every candidate if tied.
Record CSV lines (header 1), calendar dates from the deployment
names, native onsets, counts, opening gaps, and the two states.

Report the number of the seven with any candidate on the same
calendar date, then with a directed [#297](pair-range-plan.md)
match to that very candidate. A different date alone rules out
a common event. For same-date pairs compare the raw lag to the
#297 anchor and its ±1.5 s window. Missing anchor or failed rhythm
check leaves identity unsupported. If all seven have directed
matches, the challenge fails. Repeat the D2 selection requiring
the full date, retaining the original clock test. Independently
reproduce H8 totals and mean tag difference, separately from D2.
No new significance calculation for H8.

## A replacement check, conditional on finding a paired event

Use only the same 20 [S06](../SOURCES.md#s06-depth-and-posture)
v2 records and [S01](../SOURCES.md#s01-dominica-dialogues)
dialogues as #539, with its [hashes](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02-companions.sha256).
Freeze H8 as the denominator. Each non-wearer row on tag A at
least five clicks, paired with its nearest qualifying A wearer
call in the same REC within 60 s either side, counts once.
Use the published exclusions and first-in-input tie rule.
Require a unique directed #297 link to a role 1 row on a second
tag B with sensors here. Veto reuse of either row between pairs.
Use all S01 rows for linking. Repeat with ±30 s displaced anchor
windows, keeping the original anchors. This changes neither H8
selection nor the catalog of calls.

At A's wearer onset on A and the matched B wearer's own onset
on B use the original trailing five-sample median depth and mean
pitch. Reproduce #539's speed from −6 to −1 s and pitch over
the last 5 s, steep descent ≥0.5 m/s and ≤−20°, level absolute
speed <0.3 and absolute pitch <20°. A regular opening has each
of four gaps between 20 and 30 percent of their sum inclusive
on the A recording. Check B's version too. List the two by two
table by date and other or uncovered cases. Show how many A calls
started after the companion and separately check A's motion at
the companion onset. For 091 repeat with the coda-to-motion join
on 091a advanced by 11.27 s or on 091b delayed by 11.27 s, holding
the original pairs and selected rows fixed. These are alternative
joins only. Report the loss when dropping 091 entirely.

Ask whether openings are more often regular for descending A than
level A when B is level. Require ≥3 per cell on ≥2 dates, mean
within-date difference ≥0.20 and positive on every qualifying date
to retain this descriptive direction. Insufficient support is
inconclusive. This is a retrospective association at the fifth
click with ±60 s context, no forecast horizon, recipient assignment
or inference about a reply. The companion could follow its own
movement. Links use rhythm and local labels and cannot validate
emitter identity, hearing, time alignment or independent encounters.

Run with Python 3.12+, NumPy and SciPy from the root. Use
`python3 -I experiments/companion_links.py DATA` on original files
in DATA/S01 and DATA/S06. Independently recount the decisive
date and clock checks. Preserve both old and new results.

## Challenge after recovering none of the seven

All seven raw comparisons crossed dates. H8 reproduced and 66
nearest-context rows had directed #297 links. No matched B was
level, including both April clock alternatives. Two checks before
concluding that coverage is inadequate follow. These use the same
data, without changing the original verdict or support criterion.

1. Check the dates of the 14 rows directly using the S19A
   crosswalk (REC, onset rounded to 1 ms, count), then S01
   DominicaCodas.csv by codaNUM2018 as in #297. Abstain on missing
   or conflicting keys. Report all disagreements with the tag dates.
   These are related annotations, not a second biological source.
2. A full rhythm match could exclude a regularity-dependent set
   of calls. Replace only the link set with the locked four-click
   pairs of [#513](https://github.com/weals-theater/whales2human/commit/384559913d63eaf97315c53895e93780f2dd9e54),
   verifying the published ID digest. Apply the same opposite wearer
   labels afterwards. Keep a short B if linked, flag missing and
   disagreeing B regularity separately. Compare the same date cells
   and the same level-B requirement on native onsets. Give the number
   shared with #297 and report link losses and additions. Four-click
   selection still uses three gaps of the measured shape.

### Note after both checks

Eight calendar lookups succeeded. Six 100b rows failed because
the REC suffix differed. A reviewer independently found that the
same tag, exact onset, count and every gap uniquely link each of
those rows to a 10 April 2015 catalogue entry. This additional
metadata printout is post hoc. It changes no selection or outcome.
The prefix match retained all 66 and added two, one with B level.

## Does scoping the carrier screen change which rows are paired?

After [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/539#pullrequestreview-6437824315)
of f298f395, 21 December. The reviewer reproduced the seven date
mismatches and found that the H8 carrier screen also groups unrelated
file times. They report identical printed H8 results after correcting
the screen, 508 earlier companion starts and eight positive contrasts
with two-sided tag sign-flip p=2/256. All aggregate H8 contrasts and
the original two matched panels are known. This is a retrospective
implementation check with no new data or change to the original
tests. A matching total can hide substitutions.

Keep every rule fixed and replace only the global time key by
(REC, rounded onset at 0.1 s). Because REC already embeds tag, this
disables the cross-tag veto and cannot identify acoustic duplicates.
Count affected wearer rows before movement selection. Expect the same
991 (companion, nearest wearer) row pairs, including states and
regularity, same chronological directions, same 66 full and 68 prefix
triples. Compare exact sets, list any differences and repeat the two
tables if any change. A single changed assignment rejects invariance.

As a descriptive check on the unit of dependence, average corrected
H8 tag contrasts on each calendar date, then average dates. Enumerate
all sign flips of whole-date values under an independent symmetric
date-effect null, two-sided and inclusive. Show date means, omission
range and eligible-date count for the main and post hoc D1 splits.
This is a reference distribution only. Repeated individuals or
shared selection may violate its assumptions. No new significance
claim, acoustic mechanism, listener forecast or revised H8 threshold.
