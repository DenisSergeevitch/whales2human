# Can one buzz start per positive minute explain both tags?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory measurement check

Two devices on one sperm whale mark feeding buzz starts in
different one-minute bins. Can each positive bin on both devices
contain **exactly one** start from a shared set of times? If
this fails, which particular minutes must contain several starts,
and how many such minutes are necessary in total?

[#164](https://github.com/DenisSergeevitch/whales2human/pull/164)
found zero conflicts allowing arbitrarily many starts. Its 369
and 364 covered positive minutes for 250a and 250b suggest a
possible count mismatch. Coverage may differ at the edges.
Even matching totals can hide opposite local imbalances.
[#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
compared movement. We know those reports, row availability and
clock phases. We have not computed the count bounds or located
any forced minutes.

## Inputs and assumptions

Use the [Wensveen et al. supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
(S160W), SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Use mtab, ind, datetime and BUZZ_pres only. The
[3S-2019-OPS report](https://www.ffi.no/en/publications-archive/studying-the-effect-of-source-proximity-in-sperm-whales-and-continous-sonar-in-pilot-whales-using-operational-sonars-the-3s-2019-ops-cruise-report)
(S164F, Table 3.1 note 1 and Figures 3.8–9) identifies two double
deployments. Take sw19_250a/b as primary, sw19_248a/b with aligned
minutes as control. A is suffix a. Use all phases, since the
biological analysis masks exclude one device in each deployment.

Check one-minute spacing in tenths of a second. Bins include the
left endpoint only of their two boundaries. Assume common event
times, correct bin assignments and complete labelling where
known. Zero forbids a start and one requires at least one.
Unknown flags or absent coverage impose no restrictions. A
missing event, clock error or incompatible annotation can break
these assumptions. This exercise cannot test independent detection,
sound reception, communication or the actual number of buzzes.

## Frozen test

1. Split time at all boundaries. A cell is occupied if at least
   one start falls inside it. One per occupied cell suffices for
   every minimum here. Confirm every positive minute has some
   possible cell even allowing any number of starts. If this fails,
   show a conflicting row and make no count inference for that grid.
2. Link positive minutes on opposite instruments when they overlap
   for a positive duration. Omit whole connected components touching
   any unknown or uncovered opposite time within a positive minute.
   Count omissions by tag. The remaining components are closed.
   Keep aligned overlaps as single cells. Require at least one
   closed component for a test.
3. Over all feasible occupancies on closed components report the
   fewest shared starts, the fewest positive bins containing several
   starts simultaneously, and which individual bins require several
   under **every** placement. Give results by tag and component
   size. Report both directions of any local imbalance. Show the
   smallest failing component and the earliest forced bin, ties
   by time then tag. Give row locators and an example placement.
4. Use a time-ordered dynamic program, then check the bounds
   independently by paths in the overlap graph. Test synthetic
   paths of two, three and five vertices. A three-bin chain A–B–A
   forces two starts in B. In A–B–A–B–A either B can carry the
   necessary extra start. Neither particular B is forced. Combine
   opposite three-bin chains to check that equal totals can fail.
5. Repeat after dropping first and last closed components together.
   Also rerun at B clock offsets −1 and +1 s, and at +24.8 s
   for 250 only to deliberately align boundaries. Small shifts
   preserve overlap structure on 250 unless boundaries cross.
   They do not independently validate the clocks.

One closed component requiring multiple starts rules out exactly
one per positive minute under the shared-events assumptions.
Otherwise report compatibility only. Flag dependence on boundary
components or ±1 s shifts. Aligned 248 should allow one start per
positive minute under its recorded grid. Preserve any failures.
Do not pool deployments, clocks or duplicated labels as animals.

Replay `python3 -I experiments/minute_count.py DIR` with NumPy
and rdata, using `DIR/S160W/Supplementary_data.Rdata`.
