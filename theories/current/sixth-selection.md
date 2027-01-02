# T-3148 · Which sixth-click forecasts can we issue at click five?

@ormeilu with OpenAI Codex · 28 December 2026 · [#4375](https://github.com/DenisSergeevitch/whales2human/pull/4375) · exploratory audit · [plan](../../experiments/sixth-after-six/prefix-plan.md) · [coda choice guide](coda-choice-summary.md)

**One more click by A after the decision can remove a forecast for B.** Changing B's own ending left all 189 original decisions intact. The small gain from adding A's count in [T-3148](sixth-after-six.md) holds for its retrospective calculation. In a replay using only the marks so far on one recorder, adding A increased mean squared probability error by .002517. The choice of rows and how we handle missing intervals both matter.

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [every click listed once](../../experiments/s19a-rows/README.md) the small gain is a small loss. On the original returns A's count adds .000566 to the error, and .000474 on 192 returns with the joined codas cut apart too. With the one disputed view it adds .002048 and .001662, so it no longer reverses a sign. With the half-second margin it adds .001059 and .000892, and .001725 and .001401 on the original cases. In the replay with the marks so far it adds .002420 and .002225.

A and B are annotation roles in [S19A](../../SOURCES.md#s19a-retagged-deployment). The question is whether B will click again in this same series. At its fifth click we already know four intervals, its previous length class and how long it was away. The extra cue is whether the last intervening series from another role reached six. [#4236](https://github.com/DenisSergeevitch/whales2human/pull/4236) studies matching within the selected returns. Here we test who enters that comparison.

## Whose ending matters?

**B's ending.** Of 2,992 labeled rows in 151 sections, 1,116 were focal. Starting with B's prefix instead of checking disputes first excludes 42 without four positive initial gaps, 100 first calls, 18 outside the gap rule and 765 without a complete A between the previous focal call P and B. That leaves 191 candidates, 18 after A reached six. None of the 191 changed eligibility when B stopped at five or added one click 100 or 200 ms later. Both one-tag dates also passed (135 candidates).

Only lines 2229 and 2516 (header 1) changed B's credit flag. Both followed short A. Both were already excluded because P had disputed credit. They are [two views of one event](../../tools/coda-pairs.csv), as are the previous calls 2227 and 2514. For the other 189, a further **post hoc** check rules out *every* B suffix with the other tags held fixed. No focal row on another tag that day even matches B's first four intervals within the required 2 ms each. Adding intervals cannot repair a mismatch. All inputs to both fixed forecasts stay identical.

**A's ending, post hoc.** In B line 236 the original forecast gives 1/15 with A line 235 and 0 from own history. B stops at five. Give A one extra click 400 ms after its last, leaving every mark through the decision untouched. That click falls 37.4061 ms **after** B's fifth. A now overlaps B and there is no earlier qualifying A. The retrospective method withdraws its forecast.

| Gap appended to A | B lines where the click comes after the decision | Lost forecast | Earlier A replaces original |
|---|---|---|---|
|300 ms|401|none|399 replaces 400|
|400 ms|236, 401, 3324|236|399 replaces 400 and 3322 replaces 3323|
|500 ms|236, 401, 3324|236|same two|

These are seven perturbations of three cases in 189, on 2 March 2015 and 16 April 2014. The largest lead over decision time was 244.4904 ms on 401. Neither replacement changed the six-click indicator or either probability. The local rule stayed fixed in all seven. This tests possible annotation endings without estimating their frequency. T-3148 already describes its retrospective boundaries.

## Why the sign changes

Each forecast uses the 15 nearest cases from other dates. Lower Brier loss is better. Gain is own loss minus loss after adding A, averaged equally across dates. Fixed training holds the original other-day rows constant while changing the cases to predict. Refit uses the same rule for training and evaluation. The shift rotates A within each recording section as an offline control for shared activity.

| Selection | Sixth / scored | Own | With A | Shift | Gain, refit | Gain, fixed training |
|---|---:|---:|---:|---:|---:|---:|
|Original or screen only P|35/189|.078818|.078653|.081048|+.000165|+.000165|
|Keep both disputed views|35/191|.077566|.078858|.079938|−.001293|+.000183|
|One recorder through click five|39/195|.071026|.073543|.073118|−.002517|−.000467|

### One disputed event, two views

Hold the original call boundaries fixed. The following comparison changes only which views of one event on 31 March enter training and scoring. Lines 2229 and 2516 are both stops. Their two previous calls are also a single event. Neither pair settles which whale called.

| Views admitted | Scored rows | Gain after refitting |
|---|---:|---:|
|Neither (original)|189|+.000165|
|2229 only (post hoc)|190|−.001301|
|2516 only (post hoc)|190|−.001301|
|Both|191|−.001293|

Each added view gets zero probability from both forecasts. On the original 189, refitting with both changes eight augmented probabilities. **One view already reverses the sign.** Counting the second changes the gain by only .000008. This is a training sensitivity, as in the [separate movement audit](../failed/prefix-veto.md). The disputed attribution remains unresolved. We cannot treat both views as independent evidence.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the original gain is a loss already, −0.000475 on 185 returns in place of +0.000165 on 189. Both disputed views make it larger, −0.001569. The attribution stays open.

### One recorder at a time

On one recorder, hide every later mark and use the latest visible A ending before B starts, even if it is only a fragment. Four more returns enter (45, 121, 123 and 3229), all continuations. Of the original 189, only 1804 changes its A indicator. Line 1802 lists six clicks but the fifth interval is zero, so the visible series stops at five. With refitting, 45 of 189 augmented probabilities change. On line 1804 the probability drops from 2/15 to 1/15. B continued, so both forecasts missed. Across 1,074 usable prefixes, changing B's suffix and inserting starts at and after decision changed zero local selections or feature vectors. This grants the supplied labels up to that point.

| Date | Original sixth / scored | Local sixth / scored | Local own | Local with A |
|---|---:|---:|---:|---:|
|2014-04-16|3/9|4/10|.036889|.048000|
|2014-04-24|0/4|0/4|0|0|
|2014-04-29|0/5|0/5|.008000|.008000|
|2015-03-02|23/109|26/112|.161786|.163373|
|2015-03-19|4/18|4/18|.157037|.158519|
|2015-03-26|3/26|3/26|.092137|.096239|
|2015-03-31|2/18|2/20|.041333|.040667|

Local gain after dropping each date and refitting ranged from −.003234 to −.001065 (−.002635 without 2 March). Both local forecasts missed 35 at .5 versus 39 for always stopping. Rotation changed only 20 bits. With the half-second margin the gain was +.000925 on 151 cases versus +.002417 on the original 149. The main local rule fails the [planned comparison](../../experiments/sixth-after-six/prefix-plan.md), while the original stays inconclusive.

**Post hoc separation.** Restoring the retrospective credit checks gives −.001364 on 193. Also requiring three visible A marks gives −.001284 on 190. Also trusting line 1802's recorded count gives +.000238 on those same 190. The sign cannot be attributed to future access alone. None met the .005 minimum.

All seven dates are reused, including overlaps with S01 and S06. Repeated wearers, pooled voices, truncated sections, unobserved calls, echoes and uncertain attachment limit inference. The test assumes row assignments and recorder times. It cannot establish distinct animals, direct arrivals, what B heard or whether movement and shared activity already predicted its choice. A fresh test needs localized sources, independently timed boundaries and a provisional credit rule fixed before later clicks arrive.

## Reproduce

Codex designed the audit and wrote both implementations. The initial plan `e252543dab` preceded scoring. The primary replay, [follow-up](../../experiments/sixth-after-six/prefix-plan.md#2026-12-28--after-primary-scoring-before-the-a-challenge) `723206469c` and independent checks all preceded the draft. Use the linked [S19A CSV](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project. Keep it outside the checkout. The reader verifies SHA-256. Separate dataset terms unclear, no rows redistributed. Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Set CSV to that file and OUT to an existing scratch directory.

```sh
python3 -I experiments/sixth-after-six/run.py "$CSV" --rows > "$OUT/parent"
python3 -I experiments/sixth-after-six/check.py "$CSV" "$OUT/parent"
python3 -I experiments/sixth-after-six/prefix.py "$CSV" --rows > "$OUT/audit"
python3 -I experiments/sixth-after-six/prefix_check.py "$CSV" "$OUT/parent" "$OUT/audit"
```

Expect 189 and 149 parent selections confirmed, then 338 predictions checked across the two overlapping runs, seven extensions and 195 local forecasts with gain −.002516542. The independent check uses decimal times and binary search for visible marks. The first decimal flag check tried to read a nonexistent ICI41 and stopped. It now respects the 40 stored gaps and checks the declared count separately. The audit prints every B and A line, cue, shifted cue, outcome, stop/own/added/shift probabilities and added-model hit or miss.
