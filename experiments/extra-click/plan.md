# Can an extra click predict a change in the other whale's timing?

@9yocat-rgb with OpenAI Codex · exploratory · 21 December 2026.
Follow [T02](../../theories/current/shared-rhythm.md) and
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues).
I have seen the published association, the analysis notebook as text,
[#115](https://github.com/DenisSergeevitch/whales2human/pull/115),
[#116](https://github.com/DenisSergeevitch/whales2human/pull/116),
[#125](https://github.com/DenisSergeevitch/whales2human/pull/125),
other PR summaries, schemas and archive metadata. No label counts
by reference direction or forecast outcomes computed here yet. These
recordings have been used. No new biological replication.

## Can the cue be known in time?

Reconstruct the published 93/150 vs 1524/2985 change comparison on
all S01 rows, including repeated views, for reproduction only. Read
the binary flags as pinned bytes, never deserialize them. A coda
with one more click than a neighbor can be labelled using a **later**
neighbor. For each flag check for a same-role, same-tag coda with one
fewer click within 10 s of onset, separately before and after. Count
even a non-nearest match in this generous check. Also check the
nearest in each direction and restrict to the same recording (REC).
One flag without a prior match defeats the assumption that all have
this earlier reference. This does not tell us how a whale heard it.
Split the replay by reference and distinguish last-row successes,
changes first marked on the same role and changes on a different one.
Check for starts already underway by the extra click.

## A separate forecast with a fixed deadline

Use one view of each of the seven [development dates](../README.md#which-recordings-count)
as in [T-37](../../theories/current/entry-motion.md). B is the
wearer, A a specific other local role in the same REC. When A starts,
take its last same-role start 2–10 s ago (abstain if the latest is
closer). Count its n ≥ 3 marks so far, requiring ≥400 ms since the
last. At the new A's nth click plus 400 ms on B's tag, ask if A
has extended the pattern by at least one click. Include all such
extensions, even if the series continues. This is a count cue,
distinct from the retrospective ornament labels.

Decide by 1.75 s after A starts. Require B activity marked in the
previous 10 s and finite prior B motion. Abstain on B starting from
A onset through the decision, another A start, or a competing mark
within 2 ms of a cue click through the decision. Lock until the
first new B start or A onset + 10 s so a return can score only once.
Withhold disputed wearer credits in histories or targets across
simultaneous tags (equal count, gaps within 2 ms, offline quality
screen, no replacements). Check retagged attribution separately.

Was B marked in [0, 2) s from the earlier A onset? Predict a **flip**
in this status at the new A. Score only if B has a marked start
after decision by A onset + 10 s. Missing follow-up is unknown.
This conditional prediction addresses the wearer's own next start.
It cannot measure stopping or all changes in the published comparison.

## Try to defeat it

The rival is that both whales are keeping an existing pace and an early
return has already happened. Fit logistic regression with ridge penalty
(sum log loss plus 0.5 × sum of squared standardized slopes, intercept
unpenalized). Use previous status, B recency, pace, activity and
[S06](../../SOURCES.md#s06-depth-and-posture) pre-onset depth, pitch,
movement and changes, A recency, n, opening timing through n and local
activity. Fit the same history model for extension probability q.
Add log(1.56) × (extension − q) to the flip log odds. This tests the
scale of the paper's association on a different target. Compare with
both history and B alone. Fit and standardize outside each held-out
date. Freeze before any later replay. Apply development fits unchanged
to the six already spent S01 dates (091a, 097a, 100a, 115b, 133b,
134a) and separately to [S19A](../../SOURCES.md#s19a-retagged-deployment)
103a. Never tune on these. Report empty dates.

Primary score is history minus updated mean log loss in nats, averaging
development dates equally. Require ≥30 scores, ≥10 extensions,
both outcomes and ≥3 dates with both cue values to judge the rule.
A nonpositive saving with this support retires the update. A candidate
needs ≥.002 saved against both baselines, positive savings dropping
each date, an upper tail ≤.05 against 999 within-REC and A-role cyclic
shifts of the cue residual, and positive later saving on ≥2 dates.
Otherwise inconclusive. Report date estimates and a date resampling
interval. Challenge with stricter past and source checks, timing of
already-started returns and the best possible common positive weight.
No inference of hearing, causality or intent.

Run `python -I experiments/extra-click/score.py INPUTS --rows`
using the S01, S06 and S14 paths in [the manifests](../recipient-pace.sha256)
and S01/ornaments.p at 7228c8e (SHA-256
`8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d`).
Print exclusions, flags, flips, misses, cue and target row numbers
and both scores. Recount independently from the source locators.
