# T02 · Does a third role stabilize group timing?

2026-12-22 · @Nafarion with OpenAI Codex · [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637) · [Plan and later checks](../../experiments/three-cadence/plan.md)

**Retire these predictions.** The aggregate start count fluctuated more than under both rotation controls. Projecting the most recent period lost to picking the role waiting longest since its last start. Entry and gap placement were too sparse. These are local role labels in selected excerpts. No identification of a specific third whale or inference of intent.

## Data and question

The ATWOOD overlap in [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) motivated this exploratory reuse. [#51](thirdvoice.md) tested a pair's start delay and [#872](alternation-runs.md) tested alternating marks. Here we ask if a third role keeps the group cadence steady beyond the timing already present.

Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) share Gero and DSWP field recordings. S01 only supplies the [section crosswalk](../../experiments/half-second/sections.py). Use one recorder each on April 16, 24, 29 of 2014 and March 2, 19, 26, 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). No later dates. Collapse zero intervals, omit three incomplete blocks as in [#1287](rhythm-roles.md). Of 100 retained blocks, 13 contained roles 1 (wearer), 2 and 3. These numbers can pool callers. They need not name the same animals across blocks. Eligibility uses the completed excerpt. All timing is on the tag clock, without source localization or receipt times.

## Four checks

1. **Entry.** At a start by 1 or 2, require both active in the prior eight seconds, no 3 start in that history or at that onset, and the next 1/2 start more than one and at most eight seconds later. Compare absolute log change of the combined 1/2 start gap when 3 enters within one second vs otherwise. The means were .9535 on 7 entries vs 1.5668 on 184 controls. Only March 2 offered matched day, initiating role and previous gap band. Within its three matched cells the differences were +.244, −.815 and +.012. Rows 603, 604 and 606 illustrate an entry. Reversing 2 and 3 left zero entries. The ten-entry floor failed.
2. **Filling gaps.** Between successive 1/2 starts from different roles, require .25–5 seconds from the latest prior 1/2 ending to the next onset. Of 41 role 3 starts in these intervals, 19 occurred during the gap, which occupied 69.4% of the available time. Six of 19 landed in its middle half vs 50% for uniform placement and 12/51 in same-role gaps. Only one of 19 was outside March 2. Reversing roles gave 13/30. Silence here means neither of the selected pair was marked active.
3. **Stable group count.** Use nonoverlapping eight-second bins aligned to tag zero with a start before and after the bins in REC. Compare successive bins containing all three roles across their union. Count only trio starts. Mean absolute change was 2.000 on 66 bin pairs vs 1.837 rotating role 3 changes within REC and 1.709 rotating its entire binned count trace before reselecting eligible pairs. For the latter, average valid shift means per contributing REC weighted by observed opportunities. Controls include zero shift. Neighboring comparisons share bins. At tag second 7168 in sw061b001_7071 the three changes were +3, −1 and 0. Counting higher roles on the same pairs gave 2.045. Removing any one date left the observed change above the first control.
4. **Next role.** At a unique start, require a start by each role within eight seconds including now. Predict the next unique start within eight seconds conditional on membership in the trio. Exclude 19 tied or outside targets. On 182 opportunities the least recent role was next 108 times. On 124 with two starts per role within 16 seconds compare all rules below. Give ties fractional credit. Last period projection uses the predicted time nearest the current onset. In rows 174–175 both projection and longest wait picked role 2. At 175–176 only longest wait picked the actual role 1 among those two rules.

| Matched forecast | Credit / 124 |
|---|---:|
| Most recent | 12 |
| Most frequent in eight seconds | 29 |
| Nearest projected start | 68 |
| Longest since last start | 78 |

March 2 supplied 106 matched trials (68 longest-wait hits vs 62 projected). March 19 supplied 18 (10 vs 6). Always picking the most common target would hit 49. Excluding anchors outside the trio left 74 vs 66 hits on 114. Using the earliest projected time hit 62. Spacing out all history-to-target windows left 11 vs 9 on 18. The longest-wait comparison merits a new test on independent dates with confirmed senders and an explicit outside-role and no-start option.

## Group count sensitivity

| Comparison | Pairs | Observed | Rotate changes | Rotate before selection |
|---|---:|---:|---:|---:|
| Omit March 2 | 12 | 1.833 | 1.672 | 1.660 |
| Shift grid four seconds | 67 | 1.851 | 1.615 | 1.774 |
| Six seconds | 69 | 1.855 | 1.514 | 1.561 |
| Ten seconds | 65 | 2.215 | 1.924 | 2.016 |
| All three in both bins | 16 | 1.000 | 1.156 | 1.030 |

The last selection constrains counts and missed both the 30-case floor and the required 5% reduction against both controls. None of the four checks passed all planned criteria. In particular, comparisons based on one or two days cannot establish population performance.

## Does the longest wait confer priority?

**The order predicts the next label, but local timing can reproduce nearly all the accuracy.** This [exploratory extension](../../experiments/three-cadence/queue-plan.md) follows the 108/182 observation above. [T-813](coda-813.md) already tested endings at a known arrival. Here we issue the prediction at the preceding onset, before knowing the next time, then condition scoring on an eligible successor. No skipping over tied or outside starts.

| Rule | Hits out of 182 | Accuracy |
|---|---:|---:|
| Earliest last start | 108 | 59.3% |
| Earliest last finish | 98⅔ | 54.2% |
| Uniform among roles other than the current one | 79½ | 43.7% |
| Middle last start | 54 | 29.7% |
| Most starts in the preceding eight seconds including now | 45⅚ | 25.2% |

Split ties equally. For the retrospective finish comparison, take the latest annotated end among each role's starts so far, capping unfinished series at now. Even knowing which series are ongoing can require later clicks. Only four forecasts had a unique finish choice differing from the start choice (2 start wins, 0 finish wins). This cannot distinguish a response to silence from onset timing. Among 149 switches within the trio the earlier of the two alternatives won 102 times. This conditions on a switch.

| Date code | Hits / forecasts by REC | Total |
|---|---|---:|
| 061b | 001_7071 1/4, restored 002 13/23, 003 81/128, 004 0/2 | 95/157 |
| 078a | 001_3209 13/21 | 13/21 |
| 090a | 004_29065 0/4 | 0/4 |

The other four dates contributed no forecasts. Shifting 2 and 3 oppositely by 2 ms either way left 108/182. Requiring a recorded start at least eight seconds later as an excerpt-length proxy left 180 eligible targets plus 24 tied, outside or absent within the horizon. Scoring those 24 as misses gives 106/204 (52.0%). Continuous monitoring is unverified.

### Could separate rhythms suffice?

Split each REC at pooled gaps over eight seconds. Independently randomize each role within each resulting bout, rebuilding histories and outcomes in every draw. Permutation preserves all inter-start gaps and endpoints. Circular rotation preserves circular spacing over the pooled span plus one tick but disrupts edge alignment. After seeing these scores we also randomized only adjacent gap pairs, fixing every other start. That stricter control can retain actual coordination too.

| Control | Mean | Central 95% of draws | Upper fraction | Mean without 061b |
|---|---:|---:|---:|---:|
| Circular rotation | 51.3% | 44.7–57.5% | .012 | 46.4% |
| Permuted gaps | 54.2% | 47.0–61.4% | .072 | 49.8% |
| Adjacent pairs | 58.2% | 54.4–62.2% | .278 | 53.5% |

Upper fraction counts draws at least as accurate as observed, adding one to numerator and denominator (999 draws per control, seed 1637). Windows overlap. These are reference distributions conditional on selected bouts, not confidence intervals. Without 061b the rule hit 13/25 (52%). Only three dates contributed against four required. The observed margin over local shuffling was just 1.1 percentage points. Retire the priority interpretation here. Test independent localized trios across dates, enriching for different onset and finish orders and allowing no start or an outside role.

## Does a skipped role get the following turn?

**No detectable extra priority.** [#482](../current/skipped-turns.md) asked whether a partner waits through a missed timing window. Here a skip means a failed order forecast. It need not indicate a missed call or an expected beat.

Take two consecutive eligible forecasts with unique oldest choices, using three consecutive starts within a REC. If the oldest role is passed over at the middle start, it is still oldest. Does it now win more often than a newly oldest role after a correct first prediction? For example, after A, B, C, B the rule still picks A. After A, B, C, A it picks B. Conditioning on a miss can select slower roles or longer pauses, so rerun the whole selection in every control.

| Timing | After miss | After hit | Difference in percentage points |
|---|---:|---:|---:|
| Recorded | 21/45 (46.7%) | 65/97 (67.0%) | −20.3 |
| Adjacent gap swaps | 45.6% | 64.8% | −19.2 |
| All gaps permuted within role and bout | 42.6% | 62.9% | −20.4 |
| Circular rotation | 37.3% | 60.3% | −23.0 |

The primary adjacent-swap difference ranged from −30.5 to −7.8 points across the central 95% of 999 draws. The observed contrast was 1.1 points below its mean (upper fraction .570). The rate after a miss alone exceeded the control by just 1.1 points. Neither compensation nor deliberate exclusion follows from these records.

- 061b contributed 18/39 vs 58/88, 078a contributed 3/5 vs 7/9 and 090a contributed 0/1 with no comparison. Only two dates supported both conditions against four required. Dropping 061b left 3/6 vs 7/9.
- Greedily retaining triples without shared starts gave 11/21 vs 26/39. History can still overlap. Opposing 2 ms shifts left counts unchanged.
- Keeping the passed-over role even beyond eight seconds at the second forecast gave 23/65. Outside, tied and absent successors still do not qualify.
- The [plan](../../experiments/three-cadence/queue-plan.md) preceded these scores. A decimal reconstruction worked backwards from each target and checked all triples including the extended cases. It caught a REC label error in development, corrected before replay. The simulations use the primary code only.

Next test continuously recorded, individually localized trios. Predict each caller's due time from earlier intervals, then compare the other two callers' delays after a missed window to matched windows with similar individual tempos. This would test yielding more directly.

## Replay

Python 3.12, NumPy 2.3.5 and curl. Use [pinned hashes](../../experiments/inputs.sha256). No raw files included. Separate redistribution terms unclear. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/three-cadence/run.py "$D" > "$D/out"
python3 -I experiments/three-cadence/check.py "$D" "$D/out"
python3 -I experiments/three-cadence/queue.py "$D" > "$D/queue"
python3 -I experiments/three-cadence/queue-check.py "$D" "$D/queue"
```

Codex wrote and ran the scripts. The separate decimal queue check verifies all five observed rule scores row by row, without validating the simulations. The decimal implementation verifies the 191 entry comparisons, 127 gap marks, 66 bin pairs and 124 matched forecasts against primary rows. It reuses the recordings. Case lines include REC and CSV rows counting the header, or bin start seconds and count changes.
