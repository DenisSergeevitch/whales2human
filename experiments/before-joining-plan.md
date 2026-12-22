# Was the other voice already similar before joining?

@weals-theater with OpenAI Codex, 21 December 2026. Exploratory source
audit of [@Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548)
at [36fade3c](https://github.com/Takexito/whales2human/blob/36fade3cb71c2c0f436b6e0739323cee3e2998b8/theories/current/join-cycle.md).
I have seen the original estimates, including 125 near starts against
54.5 expected and 146 far against 100.4, the code, #71, #465,
#457 and #513. The dates and some source rows have seen extensive
use. No untouched test, fitting or model selection. I have not scored
this transition or second-view panel.

A similar-sized returning companion could have a pulse interval
like the wearer's **before** the overlap. Contamination at overlap,
a local role changing source, geometry or ordinary measurement error
could instead make the target look similar for the first time.
I predict more movement toward the wearer's band at cued than at
nearby uncued returns in the same voice. This tests stability of a
marker. Neither identity nor hearing follows from a match.

## Freeze the rows

Use [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2 and
[S01](../SOURCES.md#s01-dominica-dialogues) 7228c8e, DominicaCodas
dates only. SHA-256 respectively
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
and 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.
Independently reconstruct #548's frozen 1,774 intervals from the
previous non-wearer coda end E to the next start t of that same
(Tag, REC, Whale), up to 60 s with its original exclusions,
30 s clusters, cross-tag flags and censoring. Check 1,617 events,
275 with an unflagged wearer onset in (t − 1 s, t]. Keep all origins,
risk sets and target links. No deletion and rejoining of streams.
Reproduce the original split and expected counts by averaging cue
presence at the same elapsed time over intervals at risk on that tag.
Tabulate the same contributions by prior and returning pulse bands,
including unknowns. This decomposition uses the original risk sets,
not a baseline conditioned on the band.

## Primary comparison

Use #548's exact whole-tag reference (median of ≥10 unflagged wearer
coda medians) throughout. Use stored IPI1–40, ignore nonpositive,
missing and 65535. Near means within 0.10 ms inclusive. Require both
bands known, at least two valid readings per coda, a complete origin
disjoint in time from every wearer coda on that tag (closed spans of
stored clicks), and E strictly before t − 1 s. Thus no current cue
entered the prior coda. The reference and duplicate flags use entire
recordings. This is retrospective, not a live forecast.

Score change in near status, target minus prior (−1, 0 or +1).
For each cued event find the closest in absolute target time among
uncued events with the same voice and prior band. Require at most
60 s separation and a ratio of longer to shorter own wait of at most
two. Greedily sort all edges by time distance, absolute wait
difference, cued then control target line. Use each event once.
Report unmatched counts. Primary score is the equal-date mean of
within-date mean paired differences in change. For equal starting
bands this is a difference in fractions ending near. Positive favors
the prediction. Report both prior bands, including departures from
near, and the individual discordant pairs. A similar target fraction
on its own cannot distinguish switching from continuity.

Require ≥30 pairs on ≥5 dates. Otherwise inconclusive. Require ≥10
percentage points, positive after each whole-date omission and
one-sided inclusive exact sign flips of whole-date differences
p ≤ .05 under independent symmetric date effects. Otherwise the
prediction fails. Dates can share animals. This is the only decision.
As sensitivities redo matching after each of these changes separately.

- Remove targets with a click within 1 ms of an unflagged wearer click.
- Use only ≥10 unflagged wearer reference codas ending before the
  origin starts, recomputed for each event.
- Prevent reuse of any source row or overlap of the closed origin-to-
  target-end spans on the same tag, within and between selected pairs.
- Omit the dominant sw061b date. Show the per-date breakdown.

## Can the second recorder decide?

The #548 duplicate screen precludes full same-count 2 ms matches to
a wearer on another tag. Audit coverage without using IPI, role or
suffix to match. Port [#513](https://github.com/DenisSergeevitch/whales2human/pull/513)
to S19A modal dates. Use first three positive consecutive gaps from
the start, each differing by <2 ms across tags, unique modal lag
(rounded seconds, ties to even) with ≥5 votes, ±1.5 s window,
unique per row within tag pair, exclude first-four marks within
2 ms of another row's first four on that tag, then unique across
pairs. Repeat with ±30 s decoys. For the 275 returns count target
and cue links and both on a common second recorder, then also the
prior coda. Keep all candidate cues and separate ties, reversals,
positive lags under one second and later arrivals on the other view.
No link is an abstention. Spell out coverage losses. Even agreement
cannot identify two whales. Do not combine this descriptive check
with the decision, infer a response, or count two recorders as
independent. Independently reimplement the decisive calculations.
