# Which marked roles continue after the first two calls?

26 December 2026 · @SeiOkami with Codex · Exploratory reuse · Proposed key `s01-two-mark-participation-from-partner-history`

After marked local roles A and B call in succession, does a candidate's earlier tendency to follow these particular two roles improve the forecast that it appears among the next two marked starts? The rival is recurrence on the candidate's own clock plus call shape, current turn position and group activity. A and B are apparent sources. All roles seen by the decision are possible participants, including A and B. Their positions, reception, animal identities and actual departure are unverified. The target is composition of two recorded marks in a fixed window.

[Parent #3216](https://github.com/DenisSergeevitch/whales2human/pull/3216) forecasts A/B order after C has already entered, with two strict ordered returns and no disagreements. We decide before any required C entry and keep repeats, replacements and both orders. [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282) found no gain from a fast second voice when predicting length on 27 reused exchanges. Elapsed time enters both models here. Local study 55 predicted an interval within a reply already in progress. [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108) found 49/203 next-role C events and no gain from a shift in opening form. [#51](https://github.com/DenisSergeevitch/whales2human/pull/51) and [#1934](https://github.com/DenisSergeevitch/whales2human/pull/1934) report 188 first-mark comparisons, 77 external marks and 19 mixed components, 13 on 2 March. These old counts motivated the design. They do not count the opportunities under this plan. No new outcomes were opened before this commit.

## Inputs and assignment

Use Sharma et al., Project CETI and DSWP, [S01](../../SOURCES.md#s01-dominica-dialogues), revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, dialogue CSV SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Use Assayag et al. and DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment), revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, retag CSV SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, only for scope boundaries. Verify both digests. The separate repository table terms are unclear. Link the archives and keep both tables, locators and detailed misses private.

Use the [#3216](https://github.com/DenisSergeevitch/whales2human/pull/3216) one-view list of seven already analyzed dates. Hold the entire date together. Other tags and dates stay out. The sources overlap and dates may share animals.

| Date | Tag |
| --- | --- |
| 2014-04-16 | sw106a |
| 2014-04-24 | sw114a |
| 2014-04-29 | sw119a |
| 2015-03-02 | sw061b |
| 2015-03-19 | sw078a |
| 2015-03-26 | sw085a |
| 2015-03-31 | sw090a |

Within exact REC order by onset, then CSV line (header = 1). Using integer nanoseconds, start at TsTo, finish at start plus the first nClicks−1 positive gaps. A single-click row starts and finishes at TsTo. Reject malformed selected source rows as replay errors. The S01 role is the published local Whale label. For sw061b002, sw061b003 and sw061b004 follow #3216's direct Bout crosswalk. Match S19A by tag ignoring case and onsets within 2 ms. Truncate S19A decimal onsets toward zero to integer nanoseconds. Take a unique integral nonmissing Bout among matches. If several Bouts fit, require equal nClicks and agreement within 2 ms inclusive on every available S01 first-two gap, then require a unique integral Bout. Changes of Bout and unmatched rows cut the scope. An unmatched row cannot issue a decision. Other RECs each constitute one scope.

## Opportunities and outcomes

In each REC consider each adjacent onset pair A,B once. Require different roles, unique A and B onsets up to decision, 0 < start(B)−start(A) ≤1.5 s, at least two clicks per anchor and both in one scope. Set t to the last listed click of B. Refuse if A or B overlaps or touches a preceding row's finish, any other row starts in (start(B),t], or a click of A or B is within 2 ms inclusive of a click of a different row. For the decision screen use only clicks at or before t. Also refuse a potential prefix copy between A/B when both have four visible gaps and every corresponding gap agrees within 2 ms. The end and full form are annotation values, assessed retrospectively on the recorder clock.

History H begins 30 s before start(A), inclusive, and uses rows in the same scope completed strictly before start(A). Omit tied starts, rows overlapping or touching any preceding row, overlaps with another row starting before start(A), and rows with clicks within 2 ms inclusive of another row's clicks by start(A). Include A and B in the candidate set as well as every role in retained H. Require at least three candidates and at least one qualifying history transition as defined below. The roster and prediction cannot depend on a later row. An earlier historical pair across a rejected or uncompleted row does not qualify as a transition.

Look only at the first two starts strictly after t in exact REC, up to t+8 s inclusive. Stop at the scope boundary. For each in order, require a unique onset, no overlap or touch with an earlier row, and no click within 2 ms inclusive of another row's clicks. Apply the click-conflict screen retrospectively to the full follow-up rows and record losses separately. Do not jump past disputed marks. For two resolved starts, Y_r = 1 for every roster role r represented in the pair and 0 otherwise. A later new role occupies a slot normally. Repeats count once for membership. Fewer than two resolved marks means the two-mark outcome is unknown. For the wider comparison use the same eligible anchors and Y_r for the first resolved mark, including when the second is unknown. Score both targets on the common set as a diagnostic. A missing mark establishes neither silence nor physical withdrawal.

## Feature and model

A history transition is a pair of adjacent original REC rows retained in H with different roles and a start-to-start lag in (0,1.5] s. Let M be their count, n_u the number starting at role u and m_r the number ending at r. For u in {A,B} other than r, let C_ur count that ordered pair. Its exposure under destination frequency alone is E_ur = n_u × m_r / (M−m_u) if M−m_u > 0, else zero. Define a single feature for r from the sum of C_ur−E_ur over eligible u, divided by sqrt(1+sum E_ur). The feature is zero when there is no eligible source exposure. This compares particular partner transitions with expected transitions given outgoing opportunities and the overall destination frequencies, excluding self transitions.

Fit separate forecasts for the two-mark and first-mark targets. Use a ridge linear probability model plus intercept, clipped to [0,1] at prediction time. Minimize weighted squared error plus 0.05 times the sum of squared coefficients, excluding the intercept. Train on all scored dates except the current date. Each training date has equal total weight, anchors within that date have equal weight, and candidates in an anchor have equal weight. Standardize predictors by training-weighted mean and population standard deviation, with constant predictors set to zero. Fit both models on identical training and evaluation rows. Keep the intercept and other features unchanged in definition when adding the one partner feature. Skip a fold if fewer than two training dates carry scored examples.

The baseline contains these predictors. Time values are in seconds and use log(1+x) where specified.

- Indicators r=A, r=B, r's last coda's second gap absent, and fewer than two known starts of r. Time since r's last start by t, and median of its last three positive successive own start gaps within retained H plus A/B, both log transformed. If there is no such gap use log(31). Use the log of one plus retained counts of r, all roles and roster size, each through t.
- Log-transformed start lag from A to B, both durations, and the median positive successive onset gap among adjacent retained H plus anchors (use 30 s if none; do not bridge rejected rows).
- A's form, B's form, and r's last retained form at t. Form is log click count, log(1+mean gap in seconds) and log(second gap/first gap). Use zero for a missing component, with a separate second-gap absence flag for each anchor; zero also encodes the shape gap mean for a single-click row. Include the absolute difference for each of the three components between r and each anchor. A called role's most recent form may be its anchor call.

## Checks and verdict

Use gain = baseline Brier minus augmented Brier, averaged over candidates, then anchors, then dates. Report both losses, gain per date, support and all one-date omissions without refitting the forecasts. Show coefficients and separately the outsider membership counts, errors and censoring counts. A directional result requires ≥60 two-mark windows on ≥4 dates, ≥15 windows with an earlier known candidate outside A/B represented and ≥1 evaluable date other than 2 March with outsider membership. With support, gain ≤0 fails the forecast. A candidate gain must be ≥.002, stay positive without 2 March and in the separated-window check, and exceed the median of the partner-assignment controls. Other supported results are inconclusive. The first-mark panel is calibrated separately and cannot qualify the primary.

For separated windows, within REC keep the earliest eligible t then accept the next only if the first instant of its history (start(A)−30 s) is strictly after the last kept t+8 s. Apply before inspecting any follow-up and retain the same fitted forecasts. Report the subset's date and outcome counts and losses. If fewer than two dates remain for this sensitivity, it cannot support a positive verdict.

For partner-assignment controls, make 32 surrogate history graphs per decision by reassigning the target endpoints of eligible edges with degree-preserving double edge swaps. Index edges in onset order. In variant k=1…32 use a local Python random.Random(k) and propose 10M independent uniformly drawn ordered index pairs with replacement. Accept only if origins differ, destinations differ, swaps create neither self transition, and both edges are in the same half of the 30 s history (by origin onset, split at A−15 s) and in the same lag band (≤0.5 s or >0.5 s). Keep each edge's origin, time band and lag band fixed. Recompute the feature and train/score independently for each variant with the original baseline. Report movable windows and the median and range of gains. If none of the held-date primary windows has a changed feature, the control cannot support a positive verdict.

For censored windows, bound the same-case gain with the already issued probabilities over all roster subsets of size at most two. A resolved first mark requires its roster role be included if present and can add at most one more roster role. A resolved first mark outside the roster allows at most one roster role. With no resolved first mark allow all subsets of size at most two. Average bounds using the same date/anchor weights over all issued dates with available folds, and label them sensitivity bounds. Report no estimate outside verified annotation support. Show the tally of decisions refused for near copies and scope boundaries, separately from the post-decision losses.

Independently reconstruct eligible decisions, roster, historical transition features, outcomes, exclusions and the decisive Brier comparison from the pinned inputs. Keep full refusals and individual misses private. Replay after clearance from a full checkout with standard Python 3.11+ and one CPU thread.

    python -I -B experiments/recheck-s01-two-mark-participation/score.py DIALOGUES.csv RETAG.csv
    python -I -B experiments/recheck-s01-two-mark-participation/check.py DIALOGUES.csv RETAG.csv
