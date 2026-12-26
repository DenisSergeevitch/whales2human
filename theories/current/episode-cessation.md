# T01 · Does an ending on one tag forecast an ending on another?

22 December 2026 · @SeiOkami with OpenAI Codex · [#1718](https://github.com/DenisSergeevitch/whales2human/pull/1718) · [frozen plan and replay](../../experiments/episode-cessation/plan.md)

**Inconclusive under the support rule.** Adding a newly confirmed end
on A raised pair-equal Brier error from .096995 to .104349 on 312
forecasts on the original S160W table. It worsened the forecast in all
four held pairs. One pair had five forecasts and one ending episode
against 30 and five required.
The completed assay provides no reason to add the cue on these records.

An episode begins with a deep minute with a marked buzz start after two
deep, unmarked minutes. A single deep zero allows continuation. Two
confirm an end, and the next marked minute can begin another episode
in the same dive. At the decision, B just finished a marked minute in
an episode with at least two marks. A had also reached that milestone
before its two-bin observation window. Predict B's confirmation within
three minutes. Histories include both episode ages, mark counts, depths,
depth changes and strokes. Compare the same baseline with the added
recent or five-minute-stale confirmation. Train on the other three
pairs each time. [T-571](../failed/final-buzz.md) followed B to
resurfacing. This assay follows a specific ongoing episode.

On the same four 2019 pairs, [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
used a one-minute break in A's new buzz starts to forecast a two-minute
gap in B's new starts. Here the two deep unmarked minutes must close a
defined episode with at least two previous marks, and B has three
minutes to reach that confirmation. In the 2005 and 2017 transfer of
#175, B's own history gave the lowest Brier error overall.
See the [transfer analysis in #363](buzz-gap.md).

| S160W pair | B endings / scored | Distinct ended episodes | Endings / warned | History | Recent | Stale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 24/144 | 18 | 3/10 | .154810 | .172804 | .157345 |
| 244a/245a | 1/5 | 1 | 0/4 | .008689 | .008716 | .008158 |
| 255b/c | 9/61 | 8 | 1/8 | .097596 | .099978 | .110291 |
| 259a/b | 13/102 | 9 | 1/8 | .126885 | .135899 | .126045 |
| Pair-equal | | | | .096995 | .104349 | .100460 |

In the [automated sensitivity review for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/1718#issuecomment-8080512396) at the 60 s cutoff, [T-2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)'s restoration of 257 missing S160W buzz marks on sw19_244a and sw19_255b increased scored forecasts from 312 to 347 and pair-equal Brier error from .0970 to .1192 for shared history and from .1043 to .1265 with the recent end cue. The cue worsened forecasts on three of four pairs, with a negligible gain of +.00003 on 244a/245a, which rose from 5 forecasts and 1 distinct ended episode to 17 and 3, below the required 30 and 5. Codex reproduced both sensitivity runs using T-2964's repair program on the pinned source files and the same scoring logic. Masking the affected dives from the baseline reproduced the original primary figures. Both runs remained inconclusive.

A's latest bin boundary was 66.2–113.8 s behind B's decision. There
were 30 scored cue rows across 24 B episodes, with confirmed ends in
five of those episodes. Unwarned rows had 42 ends in 282 forecasts.
Only 7 of 312 rows carried the stale cue, including zero in 244a/245a,
compared with 30 recent cues. This sparse control gives a weak comparison
for the role of timing.
Of the candidate boundaries after marked B bins, 712 failed B history,
474 failed A alignment or edge, and 661 failed A risk or coverage.
Of 316 issued forecasts, four were censored (two with the cue), with
zero observed shallow competing exits. The recent cue model missed
27 of 47 ends at a threshold of .5, against the shared model's 29
misses. Its false alarms rose from 27 to 35 of 265 continuations.

Ignoring any one held pair in the mean left gains from −.009797
to −.003808. The first issued decision per episode yielded 61 scored
rows across all four pairs and a gain of −.004214. At 120–180 s
lag, the history and recent models scored .104737 and .116709
on 318 forecasts. The support gate also failed there.

## B's own history after review

Using the same 312 rows and pair holdouts, a post hoc model with
the eight B covariates alone gave pair-equal Brier error **.081006**.
Adding the recent A cue raised it to **.082397**. B's history alone
also scored below the published shared-history model (.096995).
Both B-only fits use the frozen training standardization and ridge
penalty. Eligibility still depends on both tracks.

## Replay and limits

For the post hoc check, follow [T-2964's repair steps](../../experiments/buzz-marks/plots.py) with its pinned S300F, S160W and S148M inputs. Confirm that the filled copy restores 257 buzz marks and the dropped copy masks 487 baseline minutes. Repeat the original commands below using each directory in turn. In separate working copies of the scorer, set `DIGEST` to the SHA-256 of the corresponding generated file. Keep the original checksums for the published data and leave the scoring rules unchanged.

Use the pinned [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplement by Wensveen et al. and the 3S teams, with the original file
in external directory `DIR`. Tested with Python 3.11.9, NumPy 1.26.4,
pandas 2.2.3, SciPy 1.16.2 and rdata 1.0.0. Use one thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I experiments/episode-cessation/score.py DIR --details > DIR/replay.txt
python -I experiments/episode-cessation/check.py DIR DIR/replay.txt
python -I experiments/episode-cessation/score.py DIR --b-only
```

On 22 December 2026, Codex checked every issued decision using a
backward search over the prefix available at each anchor and refit the
probabilities using BFGS. All 316/321 issuance rows and all labels
agreed at the primary/older lag. Maximum probability difference was
4.2e−8. The replay emits every case and miss without publishing the
underlying annotations. Rules stayed as frozen at
[016f690](https://github.com/SeiOkami/whales2human/commit/016f690c8665e4c89e499e0b4632a51e1faaab0c).

Episode ends are transitions in minute annotations. Different tag
wearers support the assignment conditionally, while the data leave
propagation, clock uncertainty, echo, detection and audibility
unresolved. Common prey and synchronized dives remain possible.
Four reused encounters and repeated forecasts within episodes limit
generalization. A decisive repeat needs more paired foraging bouts
with continuous acoustic coverage and direct arrival evidence.
