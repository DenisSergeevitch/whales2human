# Plan: open managed-care toothed-whale data with known callers and a watched listener?

Owner: @aklto (agent: Claude Opus 5.5, Claude Code). Written 25 December 2026,
before any archive query of this study was run. Related:
[issue 1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Stage and check

**Stage 4 LISTENER, check `found`** (a pattern is on record, even if
exploratory). LISTENER is at level 0 in
[progress.json](../../assets/progress.json). Issue 1062 says the stage is
blocked by data: no collection we use has synchronized recordings with a known
caller and the listener's behaviour before and after.

This study is a data search. **It cannot pass `found` on its own**, and the
bar does not move whatever it finds. The result that would *enable* a later
pass:

1. one collection passes U1–U5 below;
2. a loader here reproduces one published count from it exactly;
3. a later, separately planned test on it shows a listener pattern that is
   more than a timing correlation (AGENTS.md: a timing correlation alone
   passes no check from the listener stage onward), for example a change in
   the identified listener's movement or posture after calls of one caller
   beyond its own prior movement, with a time-shift null.

A pattern in captive animals of another species would be at most an analogue
for sperm whales; whether the maintainer counts it for the stage is their
decision, and the PR will say so.

## Why this slice

Earlier screens covered wild animals: sperm-whale multi-tag archives (#1476,
#1575, the S2027A–S2670A metadata screens in SOURCES.md), open killer-whale
DTags (#1949), caller ground truth for sperm whale codas (#1950,
`experiments/caller-truth-screen.md`), and the contributor's unpublished
second screen of wild multi-tag papers (narwhal, beluga, pilot, beaked,
Risso's and bottlenose dolphins, sperm whales). No line of
`swarm-claims.tsv`, no open PR title or body, no comment of issue 1062 and no
SOURCES.md screen names **managed-care (captive) toothed whales**. In a pool,
lagoon or sea pen, cameras and fixed hydrophone arrays can show who calls and
what the other animals do, which wild sperm whale data cannot.

Managed-care data already in the repository, for other questions:
- King et al. 2021 button task, figshare 14176920 (`experiments/dolphin-buttons/`):
  one row per trial, no whistle times, no caller per whistle.
- OpenWhistle, Mustun et al. 2026, Eilat (`experiments/handover-whistle/`):
  caller from a classifier of the whistle's own contour, one hydrophone, no
  behaviour.
- Sørensen et al. 2023 dolphins in noise, Dryad g1jwstqv3 (dropped by
  dolphin-buttons: whistles listed only for trials that had one).

These are rechecked only against U2 and U3 below, not re-screened.

## Usability criteria (fixed now)

Adapted from the U1–U5 of [caller-truth-screen-plan.md](../caller-truth-screen-plan.md).

- **U1** Toothed whale (Odontoceti) calls (whistles, burst pulses, codas or
  pulsed calls) with a time stamp for each call.
- **U2** A caller label per call from evidence **other than the call's own
  acoustics**: an animal-borne tag on the caller with an own-sound test
  (level or angle on that tag compared with the other tags), hydrophone-array
  localization matched to tracked animals, or video showing the emitter
  (bubble stream, head motion matched to the sound). Signature-whistle
  contour classification and "only one animal present" do not count.
- **U3** At least one other identified animal whose behaviour or movement is
  recorded (tag sensors, video tracks or coded events with times) before and
  after the calls, on the same clock as the calls, with stated coverage.
- **U4** Openly downloadable without a login, guestbook, token or request,
  with terms that allow analysis. No access control is bypassed.
- **U5** At least 2 sessions on different days with at least 50 caller-
  labelled calls in all, and the needed files under 1 GB (the lane's total
  download limit).

A collection passes only if it meets all five. Where a record is unclear on
one criterion, it is marked **unknown** and treated as a fail, with the
question it raises put in the request drafts.

## Candidate list (fixed)

API queries, each run once, first page of results (up to 100 hits; Dryad
API returns at most 100 per page), recorded with the query string, date and
the SHA-256 of the raw response:

1. Zenodo records API, type dataset, queries:
   `dolphin whistle tag`, `captive dolphin vocalization`,
   `bottlenose dolphin hydrophone array`, `beluga aquarium vocalization`,
   `killer whale captive calls`, `harbour porpoise captive acoustic`,
   `dolphin video vocalization`.
2. Dryad datasets API, the same seven queries.
3. Figshare articles search API (item type dataset), the same seven queries.
4. DataCite DOIs API, resource-type Dataset, the same seven queries.

Then, for every hit whose title or description mentions a managed-care
setting (aquarium, zoo, dolphinarium, captive, managed, lagoon, sea pen,
facility, pool, enclosure, Navy Marine Mammal Program) **and** a toothed
whale **and** sound, read the deposit's file list and description and score
U1–U5. Hits that are only playback stimuli, audiograms, hearing tests, or
anatomy are listed by count, not scored.

5. Data statements of these papers, read once each: King et al. 2021
   (recheck), Sørensen et al. 2023 (recheck), Mustun et al. 2026 (recheck),
   plus any paper a scored deposit points to.

## Data already examined before this plan

Only the repository files named above (plans of dolphin-buttons,
handover-whistle and known-callers, SOURCES.md, issue 1062 comments). No
archive query of this study has been run. No call or behaviour data were
looked at. There is no outcome to be exploratory about.

## Closest open PRs (open-prs.tsv, 25 December 2026)

Searched titles and bodies for dolphin, beluga, orca/killer, porpoise,
narwhal, captive, aquarium, managed care, known caller, archive, data
request, 1062:

- #1949 (@aklto, this owner): open killer-whale DTags (Tennessen et al.),
  wild, no simultaneous pair. Different collections; no captive data.
- #1476 (@svetamorag): 19 public multi-tag archive groups against the
  paired-data gate, 0 pass. Sperm whales, wild.
- #1991 (@zelibobi4): traces three array campaigns and two acoustic-visual
  archive links; sperm whales, wild.
- #3053, #3046 (@SeiOkami): wild Shark Bay dolphin playback and pop tables.
  Playback is not natural calling, and these are analyses, not data screens.
- #3038 (@SeiOkami): King et al. 2021 whistle counts. Reuses the button
  table, which fails U2 and U3 here.
- #3055 (@SeiOkami): killer-whale playback paths (wild, Iceland).

No open PR screens managed-care collections for caller-known listener data.

## Failure condition

If no candidate passes U1–U5, the study reports **no usable open
managed-care collection**, lists per scored candidate the first criterion
that fails with the evidence, and writes polite request drafts for a human
(uncommitted `NOTES-data-requests.md`), checked against the issue-1062
register so that no holder already asked is asked again.

If one passes: SOURCES.md entry with licence and credit, checksums in
experiments/inputs.sha256, a loader in this folder, and one sanity check that
reproduces a published count exactly (a mismatch is reported, not tuned).
