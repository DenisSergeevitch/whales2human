# T-tempo-momentum · Plan: does a whale's own tempo trend carry into its next coda?

Owner: unassigned (contributor's GitHub handle to be filled in at submission) · Agent: Claude Code (Claude Opus 5.5) · Plan written 26 December 2026, committed before any duration of a target coda was read.

## Question

Stage 2, PATTERN, seen from the next call. When one sperm whale gives three
codas of the same click count in a row, does the signed change in duration
between the last two (getting slower or getting faster) forecast the duration
of the next one, beyond simply repeating the last coda, the whale's usual
tempo for that click count, the time since its last coda and how far into the
record it is?

Sharma et al. (S01) describe *rubato*: coda duration drifts smoothly from one
coda to the next. A smooth drift predicts **momentum**: the next coda keeps
moving in the direction of the last change. The usual alternative is a level
that wanders with independent noise on each coda; it predicts the opposite
sign (a change partly reverses). The test separates the two.

## Which check this could pass, and what would pass it

The lane asks for Stage 2 PATTERN, check **settled** (the bar is at 3 of 4:
found, held, transferred for W01 call endings). Settled requires the
strongest rival to be ruled out. Seen from the next call, the rivals named for
this lane are: repeating the last coda, the whale's usual repertoire, and the
time since the last coda. This study asks whether any own-history structure
in tempo survives exactly those rivals on a collection the fit never saw.

**Exact result that would pass** (all required, on the primary held-out set):

1. The momentum coefficient `e` fitted on the development set is positive.
2. Held-out mean log-likelihood gain of the momentum model over rival R is
   above 0 on S04, with the clip-cluster bootstrap 95% interval above 0.
3. The gain is positive on at least 2 of the 3 S04 tags.
4. Within-group permutation p < 0.05 (999 permutations).
5. The momentum model also beats the two simple rivals R0 (repeat last) and
   R1 (usual tempo) on S04.
6. Secondary: gain > 0 on the S19A later dates.

Honest limit stated in advance: S04 is two dates and three tagged whales.
Even a full pass would be a new next-call pattern that *held* on a second
annotation team's tags; it would not by itself rule out W01's counting rival,
which is what the bar's settled check for W01 needs. I therefore expect the
bar not to move even on a pass, and will say so in the PR text; the maintainer
decides. A failure leaves the bar where it is.

## Data

- **Development (fit):** S19A retagged table (Assayag et al. 2026,
  `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605…9856`, as in
  `experiments/inputs.sha256`), rows with `Focal == 1`, on the seven S01
  development dates 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02,
  2015-03-19, 2015-03-26, 2015-03-31. The `Date` column mixes `DD-MM-YYYY`
  and Hebrew month names (`מרץ` = 03, `מאי` = 05); both are parsed.
  Tag `sw133b` is excluded (no `Focal`).
- **Primary held-out collection:** S04 May 2018 worksheets (Gubnitsky et al.
  2025), 20 and 23 May 2018, tags sw140a, sw140b, sw143a. The 27 launch
  worksheets of `experiments/inputs.sha256`, first sheet only, minus
  `sw140b_Coda_27` and `sw143a_Coda_8` (source-uncertain, rule of
  [#33](https://github.com/DenisSergeevitch/whales2human/pull/33)); the eight
  blank-role sheets contribute nothing. Rows with `Focal == 1`. Header cells
  stripped of leading and trailing spaces. Date from the tag name (day 140 =
  20 May, 143 = 23 May). The overlapping views sw140b_Coda_19/21/26 are not
  in the launch list, so the known overlaps with sw140a_Coda_15/16 are kept
  once.
- **Secondary held-out:** S19A `Focal == 1` rows on the later dates
  2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-12,
  2016-05-13. These dates are already spent for many questions (see
  `experiments/README.md#which-recordings-count`) and T-1111 used S19A
  duration bins on all 14 dates, so this is within-collection only.
- S04 and S19A are different years (2018 vs 2014–2016) and different
  annotation teams (Haifa annotators vs DSWP/Assayag retagging). Tagged whales
  in 2018 may include animals tagged in 2014–2016 (same Dominica units); the
  whale identity is not known across collections, so "new whales" is not
  claimed, only new encounters.

## Definitions (every rule and constant)

- **Coda duration** `d`: S19A = sum of `ICI1 … ICI(nClicks−1)`; S04 = last
  `ToA` minus first `ToA` of the row. `y = ln d`. Codas with fewer than 3
  clicks or `d <= 0` are not usable (neither target nor history).
- **Start time**: S19A `TsTo`; S04 first `ToA`.
- **Record**: S19A `REC`; S04 one worksheet (clip). Sequences never cross a
  record.
- **Wearer sequence**: the wearer's usable codas in one record ordered by
  start time.
- **Target n** qualifies when its two immediately preceding wearer codas in
  the record, p1 and p2, both exist, all three have the same `nClicks`
  (S04 `Coda size`), and start(n) − start(p1) ≤ 60 s and start(p1) −
  start(p2) ≤ 60 s.
- **Disputed credit**: a wearer coda on one tag is disputed when, on the same
  date, a different tag has a wearer coda with the same click count and every
  ICI within 2 ms (S04: consecutive ToA differences). A target is excluded if
  n, p1 or p2 is disputed. Disputed codas stay in the sequence (they keep
  their place for "immediately preceding").
- **Features** (only information before n starts, except M_whale, see below):
  - `L = y_p1` (repeat-last).
  - `M_whale`: mean `y` of the same tag's same-count wearer codas in OTHER
    records (S19A: other `REC` of that `Tag`; S04: other clips of that tag).
    If none, the development-set mean `y` for that click count (fitted on dev
    only); if that count is absent in dev, the dev mean of `y` over all
    targets. This "usual tempo of that whale" may use records later in time;
    that can only help the rival.
  - `M_early`: mean `y` of same-count wearer codas earlier in the record than
    p2. If none, `M_early = M_whale` and indicator `I_none = 1`, else 0.
  - `g = ln(start_n − start_p1)` in seconds (floored at 0.1 s).
  - `gd = g × (L − M_whale)` (time since last weakens or strengthens the pull
    of the last coda).
  - `r = ln(1 + number of earlier wearer codas in the record)`.
  - **Cue** `Δ = y_p1 − y_p2`.
- **Models** (OLS on development targets, homoscedastic Gaussian, σ = dev
  residual SD with ddof = number of parameters):
  - R0 repeat-last: `ŷ = L`, σ from dev residuals (ddof 0).
  - R1 usual tempo: `ŷ = M_whale`, σ from dev (ddof 0).
  - R full rival: `y = a + b1 L + b2 M_whale + b3 M_early + b4 I_none + b5 g
    + b6 gd + b7 r`.
  - Mo momentum: R + `e Δ`. Momentum predicts `e > 0`; noise around a
    wandering level predicts `e < 0`.
- **Score**: mean Gaussian log-likelihood per held-out target (nats; also
  bits). Gain = LL(Mo) − LL(R). Models are fitted once on dev and never refit
  on held-out data.

## Uncertainty and controls

- S04: clip-cluster bootstrap (2,000 resamples of clips, seed 20261226), gain
  per tag and per date. S19A later: date-cluster bootstrap (2,000, same seed),
  gain per date.
- Within-group permutation: permute `Δ` among targets within (tag, click
  count) groups, separately in dev and held-out, refit Mo on permuted dev,
  score held-out gain; 999 permutations, seed 20261226; p = (1 + #perm gain ≥
  observed) / 1000.
- Leave-one-dev-date-out sign of `e` (stability of the fitted direction).
- Counts at every level: codas, wearer codas, usable, qualifying targets,
  disputed exclusions, records, tags, dates.

## Strongest competing explanations

1. **A shared drift through a bout** (all whales slowing or speeding as a
   bout goes on, e.g. with depth or activity). `r` (position in record) and
   `M_early` take part of it; a residual common drift could still make `Δ`
   look like momentum. What would separate it: momentum present in the
   wearer but equally predictable from another whale's recent change
   (not tested here; named as a limit).
2. **Measurement error in click marks** (clipped wearer clicks on S04,
   T-2524 shared clicks on S19A). Independent timing error on p1 pushes `e`
   negative, so it works against momentum, not for it.
3. **Click-count lumping**: two rhythm types of one count in one run
   (e.g. 5R1 vs 5R3) could create apparent jumps. Not split, because S04 has
   no type labels; named as a limit.

## Abstain rules

If S04 has fewer than 40 qualifying targets after exclusions, or fewer than 2
tags with ≥ 10 targets, the primary test abstains and only the secondary set
is reported as exploratory.

## What I have already seen

- S04: per-clip counts of wearer codas and of same-count triples with the
  60 s gap rule (274 wearer codas, 135 triples before dropping
  sw140b_Coda_27 and sw143a_Coda_8 and before the dispute screen). No
  durations or ICIs examined.
- S19A: list of tags and dates. No durations examined for this question.
  Earlier studies have read S19A durations (T-1111, T-435, T-1866, T-2068),
  not this cue.

## Closest work

Merged: [T-34 rubato following / one duration per call](../../theories/failed/rubato-consistency.md)
(listener toward heard duration, S01 dev dates), [T-435 overlap tempo](../../theories/failed/overlap-tempo.md)
(wearer vs its own latest same-count coda, S19A), [T-1055 reply shortening](../../theories/failed/reply-shortening.md)
(S01 dev), [T-1111 coda context](../../theories/failed/coda-context.md)
(own last coda predicts next, type × duration bins, S19A 14 dates),
[T-1866](../../theories/current/tempo-agreement-scale.md) and
[T-2068](../../theories/current/tempo-agreement-windows.md) (tempo agreement
at short vs long scales, S01 + S19A). None tests the sign of the own change
(momentum vs reversal) against these rivals on a separate collection.

Open PRs searched (terms: momentum, trend, rubato, tempo, duration, next
coda, own next, May 2018):
- [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283): own coda two back does not improve the next coda **type** forecast on May 2018. Same held-out tags, different outcome (type, not duration).
- [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192) T-1443: earlier sequence and next coda **form**; repeat-last as good. Form, S19A only.
- [#950](https://github.com/DenisSergeevitch/whales2human/pull/950) T-950: **cross-whale** rubato drift did not improve next-coda forecast. Other whale's drift; here own drift.
- [#1277](https://github.com/DenisSergeevitch/whales2human/pull/1277) crowd tempo; [#2931](https://github.com/DenisSergeevitch/whales2human/pull/2931) duration variability scaling; [#3181](https://github.com/DenisSergeevitch/whales2human/pull/3181)/[#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) closing-gap scaling within a coda. None forecasts the next coda's duration from the own change.

Encounters shared with the closest result: S19A dev dates are those of T-34,
T-435, T-1055, T-1111; S04 tags are those of #3283. The observation that
separates momentum from a wandering level is the sign of `e` and whether it
adds held-out likelihood on S04.

## Dated notes before scoring

- 2026-12-26, settled while coding, before any score was printed: the S19A
  table has only `ICI1 … ICI40`; rows with more than 41 clicks cannot give a
  duration and are unusable (neither target nor history). As for every
  unusable row (the plan's "wearer sequence" holds usable codas only), such a
  row is removed from the sequence and so does not separate its neighbours.
  The count of such rows is printed.

## Commands (to be added with the scorer)

`python3 -I experiments/tempo-momentum/score.py D --out experiments/tempo-momentum/results.txt`
where `D` holds `S19A/dswp-2014-2016-retagged-maor-2025.csv` and `S04/*.xls`.
A separately written recount, `recount.py`, will rebuild targets and the
primary gain from the raw files.

## Dated notes after the score (26 December 2026)

The plan above is unchanged. These notes correct what it says about earlier work and data.
Details are on the [result page](../../theories/failed/tempo-momentum.md).

- **Owner:** @aklto.
- **Closest work missed.** [#1748, pace after pauses](../../theories/current/pace-reset.md) had
  already added a multiple of the last change to the last pace on S19A, inside one type and
  count (.03612 against .03515 for repeating the last pace). So "None tests the sign of the own
  change" is wrong, and this study is a re-check on other dates.
- **Disputed credits.** The plan counts the overlaps with sw140a clips 15 and 16 "once".
  That removes the second view, not the doubt about the caller: nine sw140a codas in those
  clips are [credited to both wearers](../reply-gap-audio-checks.md). The planned screen
  cannot see them, because the other sheets are outside the launch list.
- **Rhythm types.** Competing explanation 3 was left as a limit because S04 has no type labels. S19A has
  them, so it could have been checked on the fitting dates. It matters for the sign of `e`:
  [type_mixing.txt](type_mixing.txt).
- **Already seen.** The owner had scored the click counts of these S04 wearer codas for #3283 the
  day before this plan. What the plan says about durations stands.
- "The lane" means the theme assigned to this run: Stage 2 seen from the next call.
