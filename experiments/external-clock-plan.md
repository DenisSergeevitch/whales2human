# Do outside clicks predict how the wearer's clicks divide between two upcoming windows?

T02 · [Shared rhythm](../theories/current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory transfer on reused dates

**Prediction.** Given how many outside continuations arrived in 200 ms, a higher proportion in the first half shifts probability toward more wearer marks in the first half of a future 200 ms window. Keep the forecast for every future total fixed, including no marks. Issue on the recorder clock through all pauses. No future total is supplied.

The [earlier two-bin test](https://github.com/DenisSergeevitch/whales2human/pull/1569) issued at B clicks. Its apparent gain depended on density and a single B call. #1513 used a completed gap to predict another gap in an overlap. #1534 forecasts the amount of subsequent clicking after a surprise or overdue click with both calls already underway. #794, #829 and #879 used external clocks for wearer starts, #1028 tested a half-second cue in selected return intervals and #1341 forecast a new start from movement. Here the cue excludes openings, the decision requires no active row, and both predictions assign exactly the same probability to every amount of B clicking. The question is whether its timing is predictable beyond its amount. #1542 and #1549 tested cues for the gap at an opening and #1551 asked when an ongoing call would finish. This forecast includes openings, internal clicks and all no-mark windows.

## Data and clock

Follow the two-bin mark decoder and verified inputs. S19A comes from Assayag et al., S06 from Jacobs et al. and S04 from Gubnitsky et al., with credit to DSWP and Project CETI. Train once on 106a, 114b, 119a, 061b, 078a, 085a and 090b. Freeze for 091a, 097a, 100a, 103a, 115b, 133a and 134a, then score May 20 and May 23, 2018 separately with the same fit. Repeat the later panel replacing 091a by 091b and 100a by 100b separately and together. Use #794's 17 binary-role launch files in May. Report May 20 using each tag alone as well. Files on a date may share encounters. No alternate view adds a date.

Use one tag-wide stream per S19A deployment and one per S04 file. B means Focal=1 and A pools Focal=0. Unknown roles contribute to neither stream. In S19A start at TsTo and add up to min(nClicks−1,40) positive finite gaps. In S04 take first-sheet absolute times from column five onward. Stop before the first missing, nonfinite or nonpositive interval. Keep the valid prefix. Use decimal CSV times and shortest round-trip decimal strings of worksheet values. Use row labels, role and mark index as if available at each arrival, while acknowledging retrospective annotation. Do not expose final row length, type, duration or endpoint. A first mark means an opening. A continuation has index at least two.

Use milliseconds from recorder zero to an external limit T. For S19A compute T in seconds as min(len(p)/fs−60, flagged release−30), omitting the second term with no release flag. Use the S06 v2 pressure sample count and sample rate only. For S04 use verified audio sample count divided by sample rate. Convert limits to milliseconds before issuing. Freeze the boundary table, file exclusions, clock mapping and hashes before the census. If a necessary limit cannot be verified, report that stream as unresolved. Never set T from the last annotation.

An independent boundary audit before this plan found that almost all of the later deployment clock lies in long annotation gaps. The estimand is timing in the **exported table**. Neither sensor duration nor a clip header establishes uninterrupted annotation. A zero means no decoded mark. We cannot infer actual silence, a listening opportunity or the forecast's field performance per hour of acoustic monitoring.

At t = 200j + φ, issue if 4400 ≤ t ≤ T−200. This common warm-up also fits the stale control. No gate on either role, REC, overlap, silence or a subsequent return. Process ties as a batch. For any window (a,b], include b and exclude a. Use all phases φ in [0,200) with uniform measure. Pool losses and exposure **before** division. This equals integrating over t with weight dt/200. One unit of weight is called a clock equivalent. For a stream of duration T the total is max(0,T−4600)/200. Also score the fixed 0 and 100 ms grids without refitting. On those grids each eligible tick weighs one.

### Frozen file limits and provenance

Use [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag et al. for marks, [S06](../SOURCES.md#s06-depth-and-posture) v2 by Jacobs et al. for sensor length and rate, [S01](../SOURCES.md#s01-dominica-dialogues) by Sharma et al. for one REC crosswalk, and [S04](../SOURCES.md#s04-may-recordings) by Gubnitsky et al. for the May excerpts. Credit the Dominica Sperm Whale Project and Project CETI. These programs and dates overlap.

Start each S19A tag at file second zero. Use TsTo directly, with no TagOnTime or cross-device adjustment. Substitute the unique S01 sw061b REC at the exact same onset for each of the 838 sw061b00 entries. On 091a the codas and sensor clock appear to share a skip near 6,432 s. The separate search-click correction does not apply here ([#488](../theories/current/coda-clock.md)). On 133a the S01 time shift also does not apply to S19A ([clock check](../theories/failed/recipient-pace.md#may-12-clock-check)). Use only the listed tags. In particular 133b lacks reliable roles.

Following the [#1341 sensor limits](own-start-plan.md), take the earlier of n/fs minus 60 s and the [W02 suspected release flag](dive.py) minus 30 s. The flags below are before subtraction. An empty flag means only the sensor limit applies. Require the whole forecast through t+200 ms to fit. Retain the original table line numbers, including after excluding out-of-domain marks. Dates with two tag choices supply one date each.

| Tag | Pressure samples n | Hz | Flag s | End T in s |
|---|---:|---:|---:|---:|
|106a|329232|10|30655|30625|
|114b|410724|10|23390|23360|
|119a|413790|10|33470|33440|
|061b|350694|10|26830|26800|
|078a|436158|10|35600|35570|
|085a|379118|10|34260|34230|
|090b|361218|10|32485|32455|
|091a|403041|10||40244.1|
|097a|265737|10||26513.7|
|100a|210494|10||20989.4|
|103a|446952|10||44635.2|
|115b|94948|10||9434.8|
|133a|299658|10||29905.8|
|134a|327187|12.5||26114.96|
|091b|356556|10||35595.6|
|100b|382230|10||38163|

Use [#794's May selection](../theories/failed/marked-grid.md#selection-and-coverage). Of 27 launch sheets, omit sw140b 27 and sw143a 8 and the eight sheets without binary roles throughout (sw140b 7, 8, 28, 30, 31, 33, 36, 38). The launch set already omits sw140b 19, 21 and 26. Use one clock per file, with zero at the beginning and T in seconds equal to the exact FLAC STREAMINFO sample count divided by 60000. Within each row of this table counts follow the clip order shown.

| Tag | Clips | Samples per file |
|---|---|---|
|140a|2 3 15 16|8287293 3341437 10143647 8552487|
|140b|11 12 13 14 25|7690608 7070719 4110498 3967956 9613260|
|143a|1 2 3 4 5 6 7 9|1798012 12066299 7279559 2651934 4246409 6643094 12596686 9745857|

The [offline reader](external_clock_input.py) uses 3 × 10¹⁸ integer units per millisecond. Each 60 kHz interval spans exactly 5 × 10¹⁶ units. Missing inputs or checksum failures leave the affected clock unresolved. Do not substitute a final marked time. Sensor and audio file bounds do not certify tag attachment or annotation coverage.

| Pinned reader or input manifest | SHA-256 |
|---|---|
|[burst_input.py](burst_input.py) for numeric sheet parsing|6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26|
|[inputs.sha256](inputs.sha256) for S01, S19A and S04 worksheets|abfb251c4ff4c7c1f829f58b80ade22aa461e92de0a74318303d6a3f29e0c6a4|
|[dive-depth.sha256](dive-depth.sha256) for S19A and S06|10a3b599520fbb55ba42a43ca9f1745fc32e05d160bcd2827b355e08265aab28|
|[may-audio.sha256](may-audio.sha256) for S04 FLACs|79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86|

## Issue and settle

For the primary forecast put s=t. For the stale forecast put s=t−400. Only the A windows use s.

* Count m A continuations in (s−250,s−50]. Let X be the proportion in (s−250,s−150] when m>0. Expose both halves' **opening** counts to both forecasts. Ignore A marks later than s−50. Keep simultaneous marks and multiple continuations. If m=0 there is no timing update.
* At issue B history extends through t. Predict (N,K), the number of B marks in (t,t+200] and the number of those in (t,t+100]. Every n≥0 and 0≤k≤n is possible. Only at t+200 resolve the outcome. A secondary target counts B continuations alone in both windows, with all past fields unchanged.

Build nested keys. Counts are uncapped except where specified. Age bands [a,b) refer to mark windows (clock−b,clock−a].

1. Coarse key consists of m and A opening counts in the first and second halves.
2. Middle key adds B mark counts in four consecutive 50 ms age bands from 0 to 200 and B openings in [0,200).
3. Full key adds B mark counts in age bands [200,400), [400,800), [800,1600), [1600,4000) and A mark counts in [250,450), [450,850), [850,1650), [1650,4000). Cap each of these eight counts at five.

No recent A recency, individual gap, within-window continuation order or ending flag enters a key. The only extra field in the updated forecast is X. Row IDs and REC labels are for audits only.

## One joint probability forecast

Each earlier training cell contributes its clock weight w. Within each key let W be the sum of weights, Wₙ the weight with total n, Wₙₖ the weight with outcome (n,k), and Sₙ the weighted sum of X at total n when m>0. Pool training time across dates. Start with p(n)=2^(−n−1), qₙ(k)=1/(n+1), πₙ=.5. At each successive key, coarse through full, replace the previous values by

    p(n)   ← (Wₙ  + 20 p(n)) / (W  + 20)
    qₙ(k)  ← (Wₙₖ + 20 qₙ(k)) / (Wₙ + 20)
    πₙ     ← (Sₙ  + 20 πₙ) / (Wₙ + 20)  when m>0.

An absent key inherits all preceding estimates. A total absent from a populated key inherits only qₙ and πₙ. Its p(n) shrinks by 20/(W+20). These are deterministic smoothing rules, with nested reuse of training data. No target-date information enters fitting. Define

    uₙ(k) = Σ_{i<k} qₙ(i) − Σ_{i>k} qₙ(i)
    r(n,k) = (X−πₙ) uₙ(k) if m>0, otherwise 0
    P(n,k) = p(n) qₙ(k)
    Pλ(n,k) = P(n,k) [1 + λ r(n,k)].

Use λ=.5. The reverse control uses −.5 with exactly the same tables. Pairwise cancellation gives Σₖ qₙ(k)uₙ(k)=0. Thus each law sums to one, factors are between .5 and 1.5, and Pλ(N=n)=p(n) for every n. The multiplier is one when n=0. Both predictors issue a function on **all** totals before settlement. Evaluating only the realized entry afterwards is equivalent. Never refit, choose a key or supply the realized n at issue. For totals absent throughout training the prior allocation and timing mean suffice. Sparse counts plus the geometric prior specify the infinite tail.

The own-history comparator uses the identical p and q recursion with an empty coarse key, B fields alone at the next two keys and no update. The stale pair refits every table on its shifted A windows. The continuation-only target refits p, q and π on its own earlier totals and allocations. All fits share dates, clocks, warm-up, weight units, prior strength and issue set. Replacements, fixed phases and concentration checks use the frozen corresponding fits. Stale and real **incremental** gains each use their own masked comparison. Against own history compare absolute joint log losses on the same primary target.

### Why use a different πₙ for each possible count?

For a fixed trained rule and full masked history H, suppose X and K are independent given H,N. X may predict N perfectly. Where m>0, conditioning on H,N gives

    E log(1+.5 r) ≤ .5 (E[X]−πₙ) E[uₙ(K)].

Use log(1+z)≤z and conditional independence. The upper bound is zero if either πₙ is the true conditional mean or qₙ is the true conditional allocation law. This protection can fail when both fits are inaccurate. The statement concerns recorded counts. Conditioning on N can itself induce dependence through selective annotation.

## Computation and checks before the field census

For each mark translate its time to each relevant issue boundary, including the stale offset. For a mark at z and a window (t+a,t+b], the only changes are at z−a and z−b. Sort boundaries and clip to the fixed clock. Each open cell has constant histories, reveal and outcome. Sum exact lengths once per cell. Use the literal inclusion rules at fixed-grid ties. Empty time can be aggregated. A sweep with running counts and sparse keys avoids one pass per possible offset. Store training sums by key, total and allocation. For omission checks accumulate each cell's gain once per distinct row involved. Neither training nor testing requires an array indexed by every millisecond.

1. Compare a synthetic sweep with direct enumeration at every unit-cell midpoint on short integer schedules. Check elapsed weight, empty streams, silent tails, equal timestamps and marks on every edge. Append marks after t and verify the issued laws stay identical for every tested n, including an unseen n. Split cells at extra outcome boundaries and confirm predictions and integrated exposure stay identical. Verify that changing X alone preserves p, q, π, every key and each total mass.
2. **Pure density.** In one context with m=1 draw fair binary X. Let P(N=1|X=1)=.75 and P(N=1|X=0)=.25, otherwise N=0. Given N=1 draw K independently of X with probability .75 of 1. Enumerate exactly. With q₁(1)=.5 and a pooled π=.5 the expected gain conditional on N=1 is .625 log(1.125)+.375 log(.875)>0. Replace π₁ by .75 alone, then q₁(1) by .75 alone. Each correction gives nonpositive gain.
   Repeat with two equally weighted histories, exchanging .75 and .25 in both conditional laws in the second history. With both estimates fixed at .5, the two pooled residual means vanish and the positive expected gain remains.
3. **No direct response.** Create three-click motifs at 6,000, 14,000 and 22,000 ms with consecutive gaps (410,480), (460,430) and (450,470) ms. End at 30,000 ms. A follows the latent schedule. B follows that same schedule 250 ms later for motifs one and three and skips motif two. Never read A to generate B. Deleting A leaves B unchanged. For every phase with m>0, the spacing ensures m=1. In copied motifs N=1 and K=X. In the skipped motif N=0. Strict smoothing makes the gain positive at every copied exposure, whatever the fitted context. Verify this over all phases and after exchanging which motifs are copied. This is a whole-stream counterexample to a causal reading of a positive forecast.
4. **Selective recording.** In a single context with m=1 draw X and the actual early or late B choice V as independent fair bits. Record B only when V=X. Then P(N=1|X)=.5 for both timings and every observed singleton has K=X. Verify a positive gain with unchanged silence probabilities. Matching total density cannot exclude this mechanism.

## Flow and decision

First run a prefix-only census, without training or testing any future targets. Report per-date clock weights, empty cue windows, m, opening counts, X, recent B history, distinct A rows and recordings, and training overlap at each masked key. For each half count A rows with positive m=1 exposure after a B mark in (t−1000,t]. Require at least two distinct rows per half on at least four later dates and each May date. One row can supply both halves at different phases. A failed gate leaves that comparison descriptive. Never tune windows or smoothing after the census. A later prefix can contain an earlier outcome. Do not join earlier exposures to those later labels during this phase.

At settlement report weights by m,N including all zeros, number of rows supplying m=N=1, S19A REC and May file contributions, support Wₙ at each key, and the two residual means X−πₙ and uₙ(K) by n among m>0. Give weights lacking training support at each level. No dropping unsupported contexts. Report absolute losses and gain d=log(1+.5r). For additive REC contributions split d equally among the m A continuation marks and credit their REC labels. Terms at m=0 vanish. On date j let Dⱼ=Σ w d, Wⱼ=Σw, Eⱼ=Σ w 1{m>0}. The full-clock gain is 18,000 Dⱼ/Wⱼ nats per hour of the stipulated clock. Average these rates equally by date within later S19A and May separately. Show every date including zero gains, pooled totals and 1,000 Dⱼ/Eⱼ where defined. A required date with no physical clock makes that panel unresolved. Include N=0 throughout.

For a lead require all of the following.

* Positive mean full-clock gain on later S19A and each May date. In **each** panel require both ΣDⱼ≥log 2 and 1,000 ΣDⱼ/ΣEⱼ≥1 nat. These practical thresholds require one cumulative bit and roughly a .1% geometric probability improvement per exposed tick. They are design choices, with no independent-trial interpretation.
* On both panels beat reversal, stale incremental gain and own-history-only. Require positive m=N=1 contribution with original full-clock denominators and positive gains on both fixed grids. Report the continuation-only comparison separately. Only a positive result there on both panels supports a claim about continuations in B.
* Keep positive full-clock gain after each later date omission, every alternate-view substitution and each May 20 single-tag restriction. Separately neutralize each single test row by setting d to zero on every clock whose primary A cue, A or B history or B outcome contains a mark on that row. Retain the original weights and fits. Require the worst single-row neutralization to stay positive on each panel. A zeroed row changes neither the context nor the forecast elsewhere.
* For retrospective stress, flag disputed B rows using the two-bin cross-tag credit rule. Separately flag both rows of any cross-row mark pair in one stream within 2 ms, then 10 ms inclusive. In each stress remove flagged rows from the earlier streams and rebuild all primary tables on the original external clocks. On the untouched test streams use the refitted pair and neutralize every issue involving any flagged row as above. Report all three. Require positive gains on both panels under the disputed-credit and 2 ms challenges. Completed-row and collision flags may use future marks. They cannot gate a live forecast.

For any failed primary comparison report the slope at zero of the same weighted mean of log(1+λr). It is the weighted mean r. Concavity rules out a positive gain at any λ in (0,.5] if that slope is nonpositive. This diagnostic cannot rescue a failed forecast. No count of cells, overlapping windows or alternate views supplies a sample size for an independent-trials test. A passed rule would motivate testing independent sources and measured coverage on new dates. It would leave shared scheduling, mistaken labels and direct influence unresolved.

## Checks on interpretation fixed before the census

* Within each date cross the empirical margins for X and K independently in each stratum h defined by the exact full masked key and N. Sum W_hx W_hk d_h(x,k)/W_h over all h, x, k, where W is clock weight and d is the primary log gain. This gives D_product, with zeros for mN=0. Report D, D_product and Δ=D−D_product using the same denominators. A constant X or K in a stratum implies zero Δ there. Show weight and distinct A and B rows supporting variation in both, even if none. For a conditional timing lead also require positive average full-clock Δ on each panel. Do not loosen the keys. A shift in the phase of a single pair can produce both allocations. No inference from exchangeability.
* Report own-history joint gains split into the contribution from log p(N) and the contribution from log qₙ(K) including the update. The two sign controls have summed gain log(1−.25r²)≤0, so a positive gain already beats reversal. Compare stale gains also where both updates have m=1 and N=1 using the original denominators.
* On S19A report REC and on May report file neutralization as a sensitivity by removing each unit's additive share of the primary gain under the stated A-mark credit rule. Report how many such units contribute gains or losses. Retain all denominators.
* Use retained rows within the frozen endpoints for the credit screen. Flag any B row with at least two marks when a row of either role from another tag on that date has the same number of marks and each corresponding interval differs by at most 2 ms. Use all retained tags before replacements. Do not compare May excerpts on the same tag with each other for credit. Use each complete retained stream for the two within-stream collision screens. For involvement in neutralization count any mark used in the A cue or in the A or B history bands even where counts saturate, and any B mark in the outcome. Include the A opening fields. Ignore the final 50 ms of A, as in the main prediction.
* Show sensitivity to padding with empty cue windows. For primary and stale incremental gains, every level keeps m fixed. Adding or removing m=0 training cells alone has no effect on predictions where m>0. Holding all active histories and labels fixed, bound each reported primary date rate by dividing Dⱼ separately by Eⱼ and Wⱼ, times 18,000. Take the smaller or larger rate per date before averaging, with zero rate for zero exposure. This addresses only changing the amount of m=0 time. It cannot correct missing annotations during active exposures or changes to the own-history baseline.

The primary panel on May 20 pools the clocks from both tags before taking a date rate. For pooled S19A gains, each tag is used once per chosen view. Rate comparisons, shared subsets and sensitivities use the same equal-date aggregation unless designated pooled. The training and testing sides are fixed in time. No later calendar is used to tune a threshold.
