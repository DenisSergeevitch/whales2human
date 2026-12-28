# Directed local-role choice, group participation and sequence order

**T-2937 follow-up VIII — 25 December 2026. Verdict: insufficient empirical support; no predictive fit.** [Frozen triadic audit](triad-order-plan.md), commit 24656928, before counts. [Prospective three-claim design](triad-prospective-plan.md), commit 95db8e84, after the audit and before hypothetical assurance computation. No new encounter, raw waveform, behavioral outcome or verified addressee. This is a material new question on the parent recordings: distinguish one of two previously active local alternatives, test whether earlier order adds information beyond recency, current cue and the same unordered pair, and establish what new recordings would be needed to distinguish recipient-specific from collective actions.

Closest: [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) selected the closer opening in 11/33 vs most recent role 25/33; [#1333](https://github.com/DenisSergeevitch/whales2human/pull/1333) found return timing non-specific; [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) found zero paired-tag two-candidate prior maps in 497 focal marks; [#1506](https://github.com/DenisSergeevitch/whales2human/pull/1506) tried choosing which of two peers buzzes using coarse triad minute records; [T-1852](../../theories/current/coda-order-reversibility.md) studied single-caller order. Unlike earlier rhythm resemblance and single-caller sequence statistics, compare a position-sensitive contrast of two completed earlier forms against their unordered aggregate while holding current A form and candidate activity fixed. Parent adaptation and repair audits remain unchanged.

## 1. Which previously active alternative makes the next marked call?

Use original clean runs of S19A; all 1,549 clean marks (14 dates), including final run rows; 1,503 lack two other prior roles within 60 seconds. Of 1,139 clean marks excluding exact REC sw061b00 (count from the same extractor), only 23 have two qualifying alternative roles. Roles are local annotation labels; candidate B most recently active, C second-most recently active. Issue at A's end, outcome the next row within 0.05–10 s in same clean run conditional on a resolved row. No mark does not establish no response. A-repeat and third/other alternatives are not silently removed from opportunity counts; the binary order test is explicitly conditional on B or C.

| Scope | Prefix risk anchors / dates | A | B | C | Other | No next row | Outside gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| All, includes suspect REC | 46 / 5 | 12 | 10 | 1 | 2 | 16 | 5 |
| Primary, excluding sw061b00 | 23 / 5 | 7 | 4 | 1 | 1 | 9 | 1 |
| Focal anchor only, excluding suspect REC | 6 / 3 | 1 | 2 | 0 | 0 | 3 | 0 |

Among only the five primary B/C outcomes, recency chooses four correctly, not a held-out score or an addressee result. All-suspect-inclusive 10/11. Only 13/23 primary prefix anchors have any scoreable next mark; in three of those the next local role differs from anchor and the immediately preceding local role (six of 25 including suspect REC). That is an annotation participation measure only, not group movement, recruitment, hearing or nonresponse. **Post-score clarification:** the frozen flag can be true even when the immediately preceding mark Q is from A. Requiring Q and A themselves to differ in the source Whale column leaves only 1 of 3 flagged primary anchors (398) and 2 of 6 flagged all-scope anchors (398, 467) with three distinct consecutive marked roles. Recount directly by zero-based row IDs in the result: for each row with third=true, compare source Whale at q and anchor; no frozen flag or verdict changed. All five primary B/C cases are from two dates: 2015-03-02 and 2015-03-19. See JSON date breakdown.

## 2. Can ordered forms predict which candidate is next, beyond recency?

Two immediately preceding completed marks P/Q and older own-voice templates for both B/C before P, all within the 60 s window, keep the target definition above. Four acoustic similarities (exact source type/count, absolute log duration/first ICI distances). Baseline contains candidate recent activity, timing, role position, current A form, and sum of similarity to P and Q; ordered block is the chronological difference. Swapping P/Q acoustic forms leaves the baseline unchanged and reverses the order block. Feature invariance verified on all eligible prefix anchors; speaker/timing not swapped.

| Scope | History-qualified prefix anchors | B/C outcomes with history | Dates | C outcomes |
|---|---:|---:|---:|---:|
| All | 28 | 8 | 2 | 0 |
| Primary | 14 | 3 | 2 | 0 |
| Focal sensitivity | 3 | 1 | 1 | 0 |

All order-eligible conditional outcomes are B. In primary, the only C outcome (anchor 398) lacks an older candidate template. This is a selection problem and exact support ceiling, not evidence that order does not matter. The planned score-entry floor 20 cases / 6 dates and accepted-candidate coverage floor 50 / 8 (including both labels >=10) fail across every scope. No model fitted, no Brier, bootstrap or permutation score; no outcome for held-out encounters. Do not relax thresholds on these spent dates.

## 3. Is the choice reproducible in another annotation?

S19A/S01 mutual full-shape tag/onset/click-count/all-ICI link protocol, 3,521 links at .5/1/2 ms with unchanged audit cases. Require anchor and both prior candidate marks, prior role credit, same alternate REC, distinct role partition, focal flags consistent, linked identical first successor in 0.05–10 s. For sequence-eligible cases check linked P, Q and both older templates' equality partition/relative order. Primary four of five B/C outcomes jointly scoreable, all four have strict same-REC prior role credit, one candidate link missing; two of three grammar cases retain full sequence partition (one missing candidate link). Including suspect REC, 10/11 jointly scoreable, nine strict; 6/8 full grammar sequence (one candidate link, one sequence link missing). No evidence that the earlier role labels are independent physical identities or that B or C heard A. The 3005 paired-tag audit is a distinct, stricter measurement failure, not repaired by cross-export role agreement.

Independent SQL reconstructs all 1,549 clean anchors, 46 risk anchors, 588 scalar feature checks (maximum abs discrepancy 8.33e−16), 33 conditional case/tolerance crosswalk checks and 24 sequence checks. Zero fits. Same parser and clean-run rules, not independent source validation. Deterministic rerun byte identical.

## 4. Data readiness for actual recipients, behavioral meaning and group coordination

Inventory from the existing source ledger, the [paired-data proposal](../../theories/current/paired-data.md), related PRs and [request register #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). This is a documentation review, not a reservation or claim that other datasets do not exist. No new source acquired or requester contacted. Highest priority is a steward-confirmed continuous, independently assigned three-animal recording with synchronized movement plus acoustic direct-arrival evidence and multiple independent dates.

| Existing source/lead | Available / documented | Specific missing qualification |
|---|---|---|
| [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. | Public tag depth/posture data; collection overlaps already-used Dominica encounters; four further arrays by request. | #3005 zero paired-tag two-candidate maps from its tested groups; need separate independently identified caller plus both recipients, known arrival bounds, coverage; movement sensor corrections. No new unscored triad established. |
| [S147M](../../SOURCES.md#s147m-mauritius), Adam et al. | 25 h 33 min audio/video described for 2017–18, surface approaches/social behavior plausible. | Access/terms, synchronized coda onset and independent source, both candidate visibility and follow-up. Coordinate existing #147/T-1711 inventory, not duplicate contact. |
| [S05](../../SOURCES.md#s05-birth-encounter), Aluma et al. | 17 segments / one collaborative birth encounter; annotated key events. | Audio/video alignment, role/echo verification, two observed recipients and additional independent encounters; one birth cannot transfer. |
| [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno et al. | Three tagged whales 18 July 2005, coarse minute movement/feeding flags, already used in #1506. | No exact coda arrivals, fine recipient reaction timestamps, or independent triad dates. Cannot use feeding flag as coda. |
| [S174G](../../SOURCES.md#s174g-gulf-trio), Jochens/Biggs and SWSS field teams | Simultaneous depth traces, 11 September 2002, candidate creaks; prior studies. | Raw synchronized sound, verified sources/arrival and comparable new triad days, clock reconciliation. |
| [S07](../../SOURCES.md#s07-wham-clips), Paradise et al. | 1,501 short extracted clips, possible links to spent recordings. | Continuous context, complete physical outcome coverage, speaker identity; no inferred silence. |
| [S1818M / #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762), Watkins tapes | Derived click times/directions, 22 tapes on 12 dates, three with common-clock four channels. | Tape access permission only for original contributor currently; no separate request per #1062. No verified three-animal continuous movement and coda attribution; detector misses openings. |
| [S09 / #1064](https://github.com/DenisSergeevitch/whales2human/pull/1064), WhaleSonic | Multi-channel 3D localization, click-pace tracks; prior 35-date test. | New steward-reserved groups, independently distinguished three sources, coda/reception and movement verification; prior result not behavioral meaning. |
| [S300E](../../SOURCES.md#s300e-virginia-pair), Engelhaupt et al. | Reported paired tag deployments; existing VACAPES request allocated in #1062. | No approved recordings, some lost tag data; no demonstrated qualifying trio. |

None established a fresh qualifying set with the required three separately observed whales, source arrivals, sequence forms and behavior. More public ICI tables alone cannot solve the physical endpoint. The intended recipient question is addressed by predicting selective B-only vs C-only actions while retaining both/neither. Group coordination tests the both outcome; ordered form must add value over unordered pair after controlling context. Need prospective opportunity eligibility, not just condition on future marked response as in this audit.

## 5. Prospective three-claim assurance calculation

[Protocol frozen before calculation](triad-prospective-plan.md). Candidate claims: recipient-specific action, collective action, and order-specific predictive increment. Use all prospectively covered windows and extend "different recipient" to independently observed B/C states. Research protocol must be frozen with a steward after a blinded inventory and development-only calibration: in particular, competing post-issue codas should be represented as competing events/censoring in the denominator rather than silently exclude later behavior; the provisional no-new-arrival clean-window restriction is not a validated risk-set rule. Verify clock/path bounds and already-underway behavior. No predictions based on the actual test outcomes.

Synthetic design extends [T-2340](../../tools/listener-family.md) to three related claims on the same groups with arbitrary between-claim dependence. Per-group win defined by predeclared margin and controls, all missing/abstentions/ties nonwins. Need observed coverage ≥80%, one-sided exact binomial fair-coin null, alpha .05/3, and probability ≥.933333 for each claim to guarantee ≥.8 simultaneous power by union bound (under hypothetical independent identically distributed encounter groups). Conditional on covered group, let p=P(win) and c=P(coverage); exact calculation over coverage count C and W|C. No real data or actual power estimate; this is a design-assumption sensitivity, not prediction that whales respond at these rates. No animal experimentation.

| Coverage c | Hypothetical conditional win p | Min groups for one test 80% | Min groups for all-three ≥80% guarantee |
|---:|---:|---:|---:|
| 100% | 60% | 223 | 330 |
| 100% | 65% | 101 | 145 |
| 100% | 70% | 55 | 80 |
| 100% | 75% | 36 | 50 |
| 90% | 60% | 1378 | Not reached ≤2000 |
| 90% | 65% | 311 | 457 |
| 90% | 70% | 132 | 195 |
| 90% | 75% | 71 | 105 |
| 80% | 60–75% | Not reached ≤2000 in all four | Not reached ≤2000 in all four |

At exactly 80% true coverage, the probability of passing the observed 80% coverage gate sharply limits assurance; even p=.75, maximum marginal in search ≈.528. At 90% coverage and p=.70, 195 independent groups vs 80 under complete coverage shows why prioritize coverage rather than another reused-data model. Null family union bound ≤.05 across scenarios if group-win null defensible; test conditions and group independence must be validated prospectively. Actual encounters may be correlated by social unit, and attainable effect not known. These are conservative sample requirements for the hypothetical rule and no universal lower bound. No claim that 195 recordings are available. Separate checker conditions on wins first then covered non-wins, searches all tested n, reproduces every selected threshold (30 minimal-n/null checks; maximum abs discrepancy 9.99e−16); rerun byte-identical.

## Reproduce

Same pinned and credited sources as [prior crosswalk](opener-crosswalk.md): Assayag, Gero, Paradise, Diamant and DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, Sharma, Gero, Payne, Gruber, Rus, Torralba, Andreas and DSWP/CETI [S01](../../SOURCES.md#s01-dominica-dialogues), `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`; parent `3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065`. Source terms and links unchanged; only original code and derived checks. See [README](README.md) for run commands. No new discovery or change to progress.

- triad-order.json SHA-256 `3209b166a93eb45fff628008eb8ba5141116753ada923f6cd5412c498f3ea974`
- triad-order-check.json `afe124f1f7bf17705ef433963330c4352f46b609e7bd4bc3d3fec9ed348747f4`
- triad-prospective.json `2a85176ab8a22f87ea919ee95b83ccfe43fa8eba1837ed75175a31fb60763bad`
- triad-prospective-check.json `6f26ed7d6d99852d25f2e4dab617a25767c70cca3b88c24ed734d552cad886eb`
