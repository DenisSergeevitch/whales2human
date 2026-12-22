# Plan · Does a reply shorten the caller's next coda?

**Frozen before any duration change was computed.** Input: `sperm-whale-dialogues.csv` from [S01](../SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. No other source is read.

## Where the idea comes from

In human dialogue a signal is compressed against what the partner already knows. When two people refer to the same thing again and again, the description gets shorter, and the pieces drop out right after the listener has confirmed understanding (Clark & Wilkes-Gibbs 1986; Hawkins et al. 2020, arXiv 1912.07199). Compression is also argued to shape animal signals in general (Ferrer-i-Cancho et al. 2013, arXiv 1303.6175). Of these I read the two arXiv abstracts; the 1986 paper I know from a search summary only. None of them is about whales, and nothing here assumes that codas refer to anything.

The whale version is narrow. A whale makes two codas in a row. If another voice called in between, is the second coda shorter relative to the first than when nobody called?

## Prediction, in this repository's terms

- **Acoustic distinction:** another role's coda starts between two successive codas of one role, at least 0.5 s after the first one started.
- **Prediction time:** the start of the second coda. **Caller of the cue:** the other role. **Recipient:** the role that made both codas. **Behaviour:** the duration of its second coda relative to its first. **Horizon:** the next coda, at most 8 s later. **Unit:** one pair of successive codas; recording dates are reported beside it.
- **Expected direction:** shorter after a reply.
- **Strongest competing explanation:** a shared state. Codas may shorten while a chorus is under way whoever calls when, so a reply would mark the state without causing anything. Regression to the mean is the second: an unusually long coda is followed by a shorter one for no reason at all.

## Definitions

- **Recording:** one `REC` value. **Role:** the `Whale` value inside it; a role is not an identity. **Date:** from the deployment code, with the seven development dates and six later dates of [the launch rules](README.md#which-recordings-count).
- **One view per exchange.** Two recordings from different tags on one date are the same exchange when at least four onsets, and at least 80% of the shorter recording's onsets, coincide within 0.03 s after removing the most common onset difference. Recordings linked this way form a group; the recording with the most rows is kept (ties: first name) and the others are dropped.
- **Pair (p, q):** consecutive codas of one role in one recording, q starting more than 0 and at most 8 s after p starts, both with a positive `Duration`.
- **Context (required):** some other role starts a coda between 20 s and 0.5 s before p starts. This keeps the comparison inside stretches where other voices were being annotated.
- **Answered:** another role's coda starts in [p start + 0.5 s, q start). **Unanswered:** no other role's coda starts in [p start − 0.5 s, q start) and none is still sounding at p start − 0.5 s. **Co-onset only:** everything else; reported, not compared.
- **Outcome:** d = ln(Duration of q / Duration of p).
- **Strata:** date × gap from p start to q start (≤3 s, 3–5 s, 5–8 s) × click count of p (≤4, 5, ≥6).
- **Statistic:** T, the weighted mean over strata of (mean d of answered − mean d of unanswered), weights n_a·n_u/(n_a+n_u); strata missing a class drop out and are counted. **Null:** the answered label shuffled within strata, 10,000 times, seed 20261222, two-sided p = (1 + count of |T*| ≥ |T|)/(1 + 10,000).

## Steps

**P1 · Primary.** T on the development dates.

**P2 · The same thing with a reply the caller had not heard.** For each pair, *followed* means another role's coda starts in [q end, q end + L), where L = q start − p start − 0.5 s, the length of the window that defined *answered*. T is recomputed on the P1 pairs with *followed* in place of *answered*. A reply after q cannot have changed q.

**P3 · Each held fixed for the other.** P1 with strata further split by *followed*, and P2 with strata further split by *answered*.

**P4 · Unit.** T by date, for dates with at least five pairs in each class; T and p with each date left out in turn; the largest date, 2015-03-02, named.

**Secondary outcomes.** (a) Clicks: mean of sign(clicks of p − clicks of q), same strata and null. (b) Tempo alone: d on pairs with equal click counts.

**Sensitivity, each changing one thing.** S1 the reply must start at least 0.3 s before q. S2 strata by tercile of p's duration instead of p's click count. S3 strata also split by the sign of the same role's previous change (pairs that have one). S4 one tag per date, the tag with the most rows, in place of the duplicate rule. S5 without the context requirement. S6 only pairs made by role 1. S7 mean d of the co-onset-only class beside the two compared classes.

**Descriptive only.** Among answered pairs, the share with q shorter than p, split by whether the last reply was shorter or longer than p; the same split using the first other-role coda after q. No reading rests on it: p enters both sides of that comparison.

**Later dates.** P1–P3 repeated unchanged on the six later dates, whatever the development dates show. Those dates have been scored for other questions and are not an unseen test.

## Readings, fixed here (development dates decide)

| Reading | Condition |
| --- | --- |
| **Shorter after a reply** | P1: T < 0, p < 0.05. P3: answered given followed, T < 0, p < 0.05. P4: T < 0 on at least five qualifying dates (on all of them if fewer than six qualify) and T < 0 without 2015-03-02. |
| **Longer after a reply** | The same with T > 0. |
| **Shared state, not a reply** | P1 p < 0.05, P2 p < 0.05 with the same sign, and P3 answered given followed p ≥ 0.05. |
| **No reply effect detected** | P1 p ≥ 0.05. The central 95% of the null's T is reported as the size this test could have seen. |
| **Mixed** | Anything else. |

**Abstain** if either class has fewer than 100 pairs on the development dates, or fewer than four dates qualify for P4.

## What the test cannot show

- An unanswered pair may be an unannotated reply. The table is a partial annotation; the context rule narrows this and does not remove it.
- A coda on the recording is not a coda heard by the role that made p. S6 keeps the role usually treated as the tag wearer, which is the closest available check.
- Shuffling pairs treats them as exchangeable within a stratum. Successive pairs share a coda, so the pair-level p is optimistic; P4 is there for that reason.
- A shortening would be a pattern in one collection. It would not show what a reply means, and it moves no progress-bar check unless a maintainer judges otherwise.

## Data already examined

I have worked with this file in T-955, T-970, T-978, T-1002, T-1027 and T-1034: onset timing, co-onsets, roles, duplicate views and ornaments. I have not computed a duration change between successive codas. For this plan I counted eligible pairs only. On a first pass, development dates gave 937 answered, 310 unanswered and 376 co-onset-only pairs with context, with 5 to 151 unanswered pairs per date; later dates gave 232, 67 and 118. The duplicate rule linked 38 recording pairs, all at one clock offset per tag pair. No outcome was looked at.

## Revision 1 · 2026-12-22 · before any real pair was scored

The steps above were frozen in the first commit and are kept as written. Before scoring I ran both that instrument and the one below on synthetic worlds whose answer is known (`reply_shortening.py --calibrate 200`; four rules, 200 worlds each). No real duration change had been computed when this revision was written; the only real numbers seen were counts of pairs by flag.

**Why the first version is superseded.** I first worried about a shared state. The first version mostly survives that world (a direction in 10 of 200). It fails a different one. When a long coda merely *draws* a reply and the reply changes nothing, the first version reads "shorter after a reply" in 111 of 200 worlds: the answered codas are the long ones, and a long coda is followed by a shorter one anyway. It also finds a real 8% shortening in only 164 of 200.

**What changes.**

- **Outcome.** e, the residual of ln(duration of q) after predicting it from ln(duration of p) with one slope and an intercept per click class of p. For each date the line is fitted on the other development dates; later dates use the line from all development dates. The flags are not used in the fit. This asks whether q is shorter *than p alone predicts*.
- **Windows that mirror each other.** With G the gap from p start to q start, and counting starts of other roles: *reply* in [p + 0.5, q − 0.5); *before* in [p − G + 0.5, p − 0.5); *after* in [q + 0.5, q + G − 0.5); *with p* in [p − 0.5, p + 0.5); *with q* in [q − 0.5, q + 0.5). A reply must now start at least 0.5 s before q. Pairs need G over 1.5 s.
- **Pairs compared.** Only pairs whose surroundings look the same in both directions of time: *before* equals *after*, and *with p* equals *with q*. A state that codas merely share has no direction in time, so on these pairs it cannot make q differ from p on average; a reply that changes the next coda can.
- **Strata.** Date × gap bin × *before* × *with p*. The click count of p moves into the fitted line. Statistic, null, seed and permutation count are unchanged.
- **Context rule, duplicate rule, pair definition:** unchanged.

**Steps.** P1: T on e, reply against no reply, development dates. P4 as before. Secondary outcomes as before, on the same pairs and strata. Sensitivity: S1 the raw change d in place of e; S2 *with p* and *with q* not required to match (both become strata); S3 every pair, strata by all four neighbour flags; S4 one tag per date; S5 role 1 only; S6 strata also by click class of p; S7 strata also by the sign of the role's previous change; S8 without the context rule. The old P2 becomes a description of the other direction: whether a coda that is longer than p predicts is more often followed by another role's coda. The first version's P1 to P3 are computed once and printed for the record, with the reading its own table gives.

**Readings.**

| Reading | Condition |
| --- | --- |
| **Shorter after a reply** | P1: T < 0, p < 0.05. T < 0 on at least five qualifying dates (on all of them if fewer than six qualify). T < 0 without 2015-03-02. S1 also has T < 0. |
| **Longer after a reply** | The same with T > 0. |
| **No reply effect detected** | P1 p ≥ 0.05. The central 95% of the null's T is reported as the size this test could have seen. |
| **Mixed** | Anything else. |

A date qualifies with at least five pairs in each class inside strata that hold both classes. **Abstain** if those strata hold fewer than 100 pairs in either class, or fewer than four dates qualify.

**Why S1 is in the rule.** One line cannot fit every role. Where a role's codas follow its own last coda more closely than the line says, e keeps a trace of p and a long coda that draws a reply looks like *lengthening*; the raw change d errs the other way. A reply effect has to show the same sign under both.

**Calibration of the revised instrument** (200 worlds per rule): nothing planted, a direction read in 5 (3 shorter, 2 longer); a shared state that shifts durations, 3 shorter and 1 mixed; a long coda draws a reply, no direction read, 26 mixed; a reply shortens the next coda by 8%, found in 199.

**Counts under the revised definitions, flags only.** Development dates: 1,602 eligible pairs with context, 726 of them symmetric; the strata that hold both classes contain 262 pairs with a reply and 309 without, of which 164 and 215 are from 2015-03-02. Four dates qualify (2015-03-02, 03-19, 03-26, 03-31), which is the minimum. Later dates: 30 and 33, so the later dates will abstain and are reported only for completeness.

**Self-test note.** The hand-worked expectations for the window test were wrong on the first run: I had listed the pairs of one role and forgotten that the replying role's codas form pairs too. The code was right and the expectations were corrected.
