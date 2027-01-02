# Plan: does the *no* of T-2637 hold where the table is known to list the other whales?

Owner @spacecatburrito. Written 1 January 2027 by Claude Code (Claude Fable 5.2), before any depth file was opened and before any repeat was counted by depth. **Exploratory:** every date here was used before, and we have read the results of T-2637.

A *coda* is a short pattern of clicks. The *wearer* is the whale that carries the tag. We call her *she* for short, as T-2637 does.

## Question

[T-2637](../../theories/failed/same-call-again.md) asked: after a coda that nobody answered, does the wearer give the same type again more often, or less often, than after an answered one? It found +0.9 points (−6.6 to +8.4) on 1,183 pairs and said *no* for a difference of 10 points. Its first limit: *unanswered* only means that the table lists no other coda, and "we did not split our pairs by depth".

[T-1653](../listing-share/README.md) measured what a tag's table lists of the calls that a second tag lists: 23 of 263 (9%) while the wearer is above 2 m, 777 of 840 (93%) at 2 to 200 m, 38 of 63 at 200 to 400 m, 0 of 199 below 400 m. So at the surface and in deep water *unanswered* says little, and at 2 to 200 m it says much.

**We ask T-2637's question again only on the pairs that she gave while at 2 to 200 m.** Nothing else changes.

## The two explanations

| Explanation | What it expects in the listed band |
| --- | --- |
| **Missed answers.** A real difference was diluted, because many pairs called unanswered had answers that the table does not list | An effect further from 0 than over all pairs, and no *no* |
| **No difference of this size.** The *no* was not made by missing rows | An effect near 0 and again *no* |

The observation that separates them is the effect inside the band.

**Closest study.** T-2637 itself, on the same 14 dates and the same 1,183 pairs, all shared with us. What differs is the sample, by a rule on coverage taken from T-1653. A *no* in the listed band would remove the condition "only if the table lists most calls of the others" from T-2637's *no*. An effect there would reopen it. [T-1317](../../theories/failed/unanswered.md), [T-1055](../../theories/failed/reply-shortening.md), [T-1074](../../theories/current/silent-repeat.md) and [T-3411](../../theories/current/repeat-contrast.md) asked about other outcomes, none by depth.

**What check this could pass.** None of the progress bar: the dates are spent and the stage is the caller. It can settle one stated uncertainty of a retired prediction.

## What we have seen already

- All results on the page of T-2637: the effect over all pairs, by date, without overlap, for first codas that are not `1+1+3`, May 2018, runs of unanswered calls.
- Of the data: the number of rows by `Tag` and by `Focal` in S19A, and row counts of the S01 dialogue table. No depth file was opened. The 22 depth files were being downloaded while this plan was written.
- Not seen: any count of pairs or of repeats by depth, by dive phase or by time on the tag.

## Data

| Source | File | SHA-256 |
| --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant | `dswp-2014-2016-retagged-maor-2025.csv`, 3,933 rows | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, Mendeley Data version 2, CC BY 4.0 | 22 files `sw1?_???[abc]prh1?.mat`, one for each tag of S19A but 133b | as in the [catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2), written to `inputs.sha256` before the score |

From this repository, unchanged, at commit `bddf31bc`:

- `experiments/same-call-again/score.py` of T-2637 (blob `268dda2d`): the pairs, what counts as answered, the model, the moves in time and the rule.
- `tools/s06.py` (blob `0a6fc0e2`) with its default repairs. Of these `faults` (false depths bridged) and `end` (the record ends where the tag came off) touch depth.
- `experiments/behaviour-labels/deployments.csv` of T-1632 (blob `ae798904`): `on_whale_s`, the second from which the tag was on its whale.

**Known faults that touch our fields** ([list](../../tools/known-faults.md)) and what we do:

| Fault | What we do |
| --- | --- |
| `coda-surface-gap` | It is the reason for this study |
| `s06-false-depth`, `s06-tag-off`, `coda-after-tag-off` | Read depth through `tools/s06.py`. A pair that reaches past the end of the repaired record is not in a band |
| Seven recorders ran before they were on a whale | A pair that begins before `on_whale_s` is not in a band |
| `s06-two-rates` | Read `fs` from each file |
| `s06-skipped-seconds` | On 091a the coda times of S19A skip with the depth record, so nothing to do. On 078c we do not know, so a pair on 078c after 16,346 s is not in a band |
| `coda-two-wearers`, `coda-second-tag` | As T-2637: pairs with a coda credited to two wearers are left out by its 2 ms rule. We do not change it, so that the pairs stay the same 1,183 |
| `s19a-joined-codas`, `s19a-click-twice`, `coda-shared-click` | As T-2637, rows as they are. The type of a joined row is that of the whole row |
| `s19a-133b-focal` | 133b has no wearer rows and gives no pair |
| `coda-two-dates` | T-2637's program turns the dates into one form |
| `s19a-hour-early` | No time of day and no second tag is used |
| `coda-loudness-label` | Not repaired. The wearer is the `Focal` flag, which behaves like a label of loudness. See the limits |

## Cases

The pairs are those of T-2637, built by its program: two wearer codas a and b in a row in one session, 0 to 30 s from the end of a to the start of b, with its exclusions. *Answered* and *repeat* are as there.

**Depth of a pair.** The file of a tag is `sw` + the two digits of the year of its date + `_` + the three digits and the letter of `Tag` + `prh10.mat` or `prh13.mat`. Depth is `p`, in metres, at rate `fs`. A time t in `TsTo` seconds is sample `int(t * fs)`, as in T-1653. We take all samples from `int(a.start * fs)` to `int(b.start * fs)`, both included.

| Band | Rule |
| --- | --- |
| **Listed** | every sample is 2 m or deeper and 200 m or shallower |
| **Surface** | every sample is shallower than 2 m |
| **Other** | anything else: the stretch crosses 2 m or 200 m, lies deeper than 200 m, begins before `on_whale_s`, ends after the repaired record, is on 078c after 16,346 s, or the tag has no depth file |

The limits 2 m and 200 m are those of the published table of T-1653. We print the number of pairs in each band and for each reason of *other*.

## Measure

T-2637's least-squares model with all its terms, fitted on the pairs of one band only. Its program allows that: `weights(X, keep)` fits on the rows in `keep`. A term that is empty inside the band then gets no weight. The terms for single types are the eight of T-2637.

- **E_listed: the effect of *unanswered between a and b* on the repeat rate, in points, on the listed pairs. This is the one planned number.**
- Q_listed: E_listed minus the mean of the two neighbour effects from the same fit, as in T-2637 (the rival of busy phases).
- **Chance:** T-2637's moves. In each session all codas of the others are moved together by a random time, 2,000 draws, seed 20270101. Her codas, her depth and so the bands stay. p is two-sided around the median of the draws, as there.
- **Uncertainty:** one date left out at a time, and the standard error from that. Also one wearer left out at a time, with the tags of one whale together: FORK 078a, 085a, 090b; TBB 091a, 097a, 119b; SOPH 100b, 114a; LAIUS 100a, 134a; JOCASTA 114b, 133a ([SOURCES.md](../../SOURCES.md#which-recordings-overlap)). Every other tag is its own whale for this.

## Rule

T-2637's rule, on the listed pairs:

| Verdict | Condition |
| --- | --- |
| **Same call again** | E_listed and Q_listed above 0, both p ≤ .05, E_listed above 0 without the date that holds most listed pairs |
| **Another form** | the same with both below 0 |
| **Not told from shared phases** | p of E_listed ≤ .05 but the rest not met |
| **No** (a difference of 10 points is unlikely in the listed band) | p of E_listed > .05, and the size of E_listed plus 1.96 standard deviations of chance is below .10 |
| **Undecided** | anything else |

**Support first.** Before the score we count the listed pairs without looking at repeats. We score only if the listed band holds 300 pairs or more, 100 or more unanswered and 100 or more answered, and five dates or more with at least five pairs of each kind. Otherwise the result is *evidence gap*, and no repeat is counted by band.

## What could this study detect?

We mean to read a *no*, so this comes before the score, as a dated note under this plan: T-2637's planting, on the listed pairs only, with the others moved in time so that the real link is not seen. Planted gaps 0, ±5, ±8, ±10 and ±15 points, 400 worlds, 2,000 trials a row, seed 20261224 as there. We print how often each verdict comes out, over all trials. We also print the share of calls that T-1653 expects to be listed for the listed pairs and for the surface pairs (`listing.share` at every sample, mean per pair, then mean of pairs).

The smallest gap that matters is 10 points, as in T-2637: she changes type in about 20% of pairs. If 10 planted points are found in fewer than half of the trials, we still score, and the only verdicts we then read are *same call again*, *another form* and *undecided*. A *no* needs that 10 points planted are found in 80% of trials or more.

The band depends on few tags in T-1653 (eleven tags, five dates). 078b disagrees: it lists 5 of 42 calls at 2 to 200 m. So the claim is about the band as measured there, and one sensitivity leaves 078b out.

## Also printed, without a verdict

Chosen now, and read as descriptions only:

1. **E_surface**, the same fit on the surface pairs, and E_listed minus E_surface with its p from the same draws. At the surface *unanswered* is mostly unknown. A reaction to silence cannot show there, a busy phase can.
2. E over all 1,183 pairs with our seed. It must give T-2637's +0.9 and its counts 459 of 568 and 492 of 615. If it does not, we stop and find out why before anything else.
3. E_listed with the band 5 to 200 m (T-1653 lists 47 of 65 calls at 2 to 5 m, 358 of 389 at 5 to 50 m, 372 of 386 at 50 to 200 m).
4. E_listed with the band taken from the one sample at the start of a.
5. E_listed without tag 078b.
6. E_listed where only codas that start after a has ended count as answers, the second reading of T-2637's correction. For this the column is built again with the end of a in place of its start plus 0.15 s.
7. Raw counts of repeats, unanswered and answered, by band and by date.

## Independent check

A second program, written by a fresh agent from this plan and the source files alone, without our program, counts the pairs in each band and the raw repeats by band. We compare the counts one by one and report every difference.

## What it cannot show

- Inside the band the table still misses calls: about one in fourteen of those a second tag lists, and calls that no tag lists are unknown.
- The band was measured on eleven tags of five dates. We use it on 21 tags of 14 dates.
- A coda of another whale between hers need not be an answer, and nothing shows that she heard it. T-2843 found that the same rule says *no* on marmosets that do answer each other. So a *no* here is about repeats of the type, not about whether whales wait for answers.
- The wearer is the `Focal` flag. The dates are spent and some whales wore several tags. This is a new cut of known recordings and no independent repeat.
- A change that keeps the type, such as a louder, longer or slower coda, would not show.

## Commands

`D` is a folder outside the repository with `S19A/dswp-2014-2016-retagged-maor-2025.csv` and `S06/*.mat`.

```sh
python3 depth_gate.py D --check     # inputs against inputs.sha256, T-2637's counts over all pairs
python3 depth_gate.py D --census    # pairs by band, no repeats by band
python3 depth_gate.py D --power     # others moved in time, planted gaps, listed pairs
python3 depth_gate.py D --score     # the score, once
```

NumPy and SciPy are needed. The program is run without `-I`, because `tools/s06.py` must be found (see [tools/s06.md](../../tools/s06.md)).

## Notes of 1 January 2027, written before the score

The plan above is unchanged from its first commit. These notes were added after the program, the census and the power run, and before any repeat was counted by band. Outputs: [census-output.txt](census-output.txt), [power-output.txt](power-output.txt).

**Check.** Over all pairs our run gives T-2637's numbers: 1,183 pairs, 459 of 568 and 492 of 615, effect +0.0086.

**Census, no repeats.** Of the 1,183 pairs, **987 are listed** (456 unanswered, 531 answered, 21 tags, 14 dates), 59 surface, 81 deeper than 200 m, 21 cross 2 m, 23 lie after the end of the record (all on 106a), 12 are on 078c after its skipped seconds. T-1653 expects .91 of the calls to be listed for the listed pairs and .35 for the surface pairs. The support rule is met: nine dates have five pairs or more of each kind. 2 March 2015 holds 345 of the 987.

**So five pairs in six were in the listed band already.** Missed answers outside the band can then have diluted T-2637's effect only a little, and we expect E_listed close to its +0.9. We write this down before the score.

**Power, listed pairs.** Chance alone moves E_listed by 2.2 points (one standard deviation).

| Planted | Same again | Another form | Not told | No | Undecided | Found |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1.5% | 1.6% | 1.2% | 95.7% | 0.0% | 4.3% |
| +5 points | 31.8% | 0% | 18.4% | 49.7% | 0.2% | 50.1% |
| +8 | 65.7% | 0% | 21.6% | 11.4% | 1.3% | 87.3% |
| **+10** | **83.6%** | 0% | 13.3% | 2.6% | 0.5% | **96.9%** |
| +15 | 99.3% | 0% | 0.7% | 0.1% | 0% | 100% |
| −5 | 0% | 33.0% | 17.5% | 49.1% | 0.4% | 50.5% |
| −8 | 0% | 67.0% | 22.4% | 10.1% | 0.5% | 89.4% |
| −10 | 0% | 84.4% | 12.4% | 2.6% | 0.6% | 96.8% |
| −15 | 0% | 99.4% | 0.6% | 0% | 0% | 100% |

2,000 trials a row over 400 worlds, every trial counted, none failed. *Found* is any of the first three verdicts. Ten planted points are found in 97% of trials, above the 80% that the plan asks for, so **a *no* may be read, for 10 points**. Five points are found in half of the trials and called *no* in the other half, so a *no* says nothing about 5.

**Settled while coding.**

- The program puts the three folders it needs on its own path, so it also runs with `python3 -I`. We ran it so.
- The sensitivity band 5 to 200 m keeps the surface rule at 2 m.
- **The surface fit will not be read.** With 59 pairs the model has nearly as many terms as pairs. We print the fit and the raw counts and draw no conclusion from E_surface or from listed minus surface. The planned contrast with the surface therefore carries no weight.
- One more description is printed: the same fit on every pair that is neither listed nor surface (137 pairs).
- For the reading "answers only after a has ended" chance comes from the first 500 of the 2,000 draws, to save time.
- The band from the one sample at the start of a holds 1,010 pairs, the band 5 to 200 m holds 809, and leaving out 078b removes one pair.
