# Does a change of pace carry across two local roles?

27 December 2026 · @ormeilu with Codex · exploratory · [Shared rhythm](../../theories/current/shared-rhythm.md#does-the-cue-predict-reply-tempo)

Closest is [#950](https://github.com/DenisSergeevitch/whales2human/pull/950) on the same Dominica dates below. If a fresh change matters beyond [shared drift](../../theories/failed/rubato-pull.md), replacing A's older change with its latest **within-type** log stretch should reduce B's next within-type forecast error even where repeat recordings agree on the sign. [#65](https://github.com/DenisSergeevitch/whales2human/pull/65) compares speed-up rates, [#2431](../../theories/failed/rubato-consistency.md) uses absolute duration at B's start. Here the deadline precedes B and we will measure instability by swapping the recorded view of the same calls, without reassigning the roles.

I saw earlier published outcomes, metadata, field values for roles and types, duplicate counts and the row mapping for two missing clicks. No new scores yet. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) offered no fresh assigned exchange for this test.

## Data and clock

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Field work by the Dominica Sperm Whale Project. Link only. One complete annotated tag view per date, following [#2861](../../theories/current/heterogeneous-tempo.md). Use tag codes, never date strings. No fit. All dates already used, one vote each in a combined descriptive comparison. Report the first seven separately too.

| Dates in order | Tags |
| --- | --- |
| 2014-04-16, 04-24, 04-29 | sw106a, sw114b, sw119a |
| 2015-03-02, 03-19, 03-26, 03-31 | sw061b, sw078a, sw085a, sw090a |
| 2015-04-01, 04-07, 04-10 | sw091b, sw097a, sw100b |
| 2016-04-12, 04-24, 05-12, 05-13 | sw103a, sw115b, sw133a, sw134a |

Keep all other tags, S01/S06/S82R views and excerpts with their dates. No partial dates, unseen splits or cross-clock joins. Use [#3074](../../tools/coda-pairs.md) S19A links in tools/coda-pairs.csv (SHA-256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b), line 1 header. Other tags serve only for conflicts and measurement checks. No silence, named whale, hearing or movement claims. No waveform or direct-path, masking, clock drift or travel bounds here. Type and role are retrospective. This tests the information in prefixes of a catalogue.

## One decision

1. Within Tag, REC and Bout (roles restart), order **all** rows by TsTo seconds then line. Take every adjacent P, A with distinct Whale labels. B is P's label. Require P strictly earlier. Find the immediately preceding row of each respective role before its call, Q before P, H before A. Never skip invalid rows. The four starts must be within 60 s of A's start, Q must end before P starts and H before A starts. Require Q,P to have identical (guy_coda_type,nClicks), likewise H,A. A and B may have different types. Also report restricting to one type/count across both.
2. Start at TsTo and accumulate the first nClicks−1 ICI seconds. Duration D is their sum. Require nonempty type, ≥3 clicks and all used gaps ≥15 ms, as in the [duplicate audit](../../tools/coda-pairs.md). Apply to every used row. Exclude [known faults](../../tools/known-faults.md) on S19A lines 52,129 (same starts and REC as [S01](../../theories/current/ending-sound.md) lines 52,129), 901–904, 3785–3788, 3800–3801 ([echo indices plus two](../../theories/current/second-voice.md)), and both ends of any #3074 pair where both are Focal=1. Never use IPI or infer who wore a tag. Reject any two of the four calls sharing a mark within ≤1 ms per #2524. Apply this guard to the optional older call against the four too. Additionally report dropping any scored window where any of its used calls overlap one another (closed intervals).
3. Freeze 0.25 s after the later of P and A's last marks (margin from [#9](../../theories/failed/tempo-forecast.md)). If B has already restarted up to and including this instant, abstain. Other roles may intervene after A. Score the next marked B start within 10 s after freeze in this group only. Count no such return, invalid return and changed type/count separately by sign of A's change. Only score returns matching P's type and count. Each target has at most one such predecessor P and adjacent A. Report a further delay of 0.25 s by dropping returns at or before that later deadline with original horizon fixed. This is a timing stress, no measured arrival guarantee.
4. Predict y = ln(D_return/D_P). Write b = ln(D_P/D_Q), x = ln(D_A/D_H), z = ln(D_H/D_G) for A's immediately preceding G before H if valid, same type/count, ending before H, within 60 s of A by start and passing the sharing check, else z=0. Natural logs. Error = absolute difference ×1000 (about ms per second). No learned coefficients. Regression halfway to B's previous log duration gives −b/2. Allow half weight for continuation of the joint trend (mean of B and A changes). Thus **old** = −b/2 + (b+z)/4. **Fresh** replaces z by x, predicting lengthening for positive x all else equal. Quarter weight asks about modest tracking as in [#2431](../../theories/failed/rubato-consistency.md). Compare also to repeating P (0), pure regression (−b/2), B alone (−b/4) and reversed x (−b/4−x/4). Report actual G subset, and B Focal=1 subset. The old change breaks immediacy while retaining local role, rhythm and trend. Rapid common changes remain a rival.

## Can this design distinguish the forecasts?

Primary gain = old minus fresh mean error within date, averaged over supported dates. Report leave-one-date range and all dates, including dropping sw061b (mixed label 2). A useful candidate needs ≥5 units gain (~5 ms for a second-long call, following [#6](../../theories/failed/recipient-pace.md)), positive gain against every rival overall and positive primary gain after any one date deletion, with real G, under extra delay and in the stable-view subset below. Nonpositive primary gain retires this rule here. Otherwise a failed or unsupported gate is inconclusive. With fewer than two dates deletion cannot pass. Even five all-positive independent signs would only yield 1/32 one-sided under fair signs. Dates may repeat animals. This is a finite measurement and forecast audit, no inference about absent responses or power for fresh animals.

For each S19A pair without a part flag (part=0), report invalid/type-count mismatch and median, nearest-rank 95th and maximum absolute log duration difference ×1000 among valid matching pairs. Include both-focal pairs for that measurement only, ignoring identity and known-fault exclusions there. These are view discrepancies including propagation, selected for some click agreement, not truth errors. For each scored target take the lexically first other tag linking both H and A by non-part links (lowest line per row), require valid same-type/count copies as originals under the measurement rule. Recompute x only. Report sign switches (zero distinct), fresh gain on same-sign cases and before/after swap on all replaceable cases. Also swap P and return together by the same procedure to audit y. No other tag supplies a predictor in the main test.

Run python3 -I experiments/stretch-change/score.py PATH_TO_S19A. Print screening counts, sign breakdowns, paired errors, sensitivity results and source line locators for any fresh miss against old. Check key counts and scores by an independent reconstruction. Test cutoff invariance by changing strictly later calls and inserting B at the deadline.

### 27 December, before the first score

The input reader stopped at missing ICI41. One sw061b row declares 54 clicks in a table with 40 gaps. Keep its onset in order, mark it invalid wherever used and never infer its duration. Focal B subset means Focal=1 on P (known before the return). Older G unavailable or invalid always falls back to z=0. The comparison uses the table's literal type labels including i suffixes.

### After scoring, 27 December

The first run gave fresh vs old 31.4682 vs 33.1260 overall but 34.1648 vs 33.1790 on real G. Keep both. To check a change of date mix, compare G present vs absent on dates with both, scoring each subset separately with those same dates. Also print individual failures of sign transfer, groups, used rows, date breakdown of paired views and the largest loss to repetition. These are diagnostics only.
