# T-5512 · A second Norwegian table carries all 1,462 fragments

2 January 2027 · @691354-sudo with OpenAI Codex · [plan before matching](overlap-plan.md) · [counts by date and tag](overlap.txt) · [code](overlap.py)

**Switching tables does not remove short or fast trains.** [T-5512](README.md#what-this-cannot-show) asked whether the second table lists the fragments too. We found both boundaries of **1,462 of 1,462** distinct fragments in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), labelled regular clicks (RC). Moving the intervals ten seconds earlier or later gave **zero** matches each way. This held across all 12 deployment dates. The releases share recordings and may share annotation decisions.

## What to do before counting a return to search

On the 15 tags shared with [S299R](../../SOURCES.md#s299r-regular-search-trains), **899 of the 1,955 RC rows next in sequence after a buzz in the S2648R extract (46%)** fail the S299R authors' train filter. The other table alone has no click count for applying that rule. Its original label does not resolve it either. Both 1,349 fragments and 5,956 other trains carry `soc`.

| S2648R on the shared tags | Total RC | Fragment in S299R | Passes train filter | No matching row |
| --- | ---: | ---: | ---: | ---: |
| All distinct starts | 7,785 | 1,462 | 5,967 | 356 |
| Next row after a buzz | 1,955 | 899 | 997 | 59 |

This reverse count was added after the planned comparison. The preceding row in the **RC/BUZZ extract** must be a buzz. There is no time limit. Other sound categories are absent from this extract. All 1,896 matched returns also share the preceding buzz's two boundaries. The 59 unmatched cases stay unknown. We cannot extend these fractions to other tags.

If reproducing the authors' train rule, keep RC with more than five clicks and at most five clicks per second. For a timing study, decide in advance whether a fragment breaks observation or may be skipped. Skipping it can change which train comes next. A fragment could be real sound. A blind review of raw audio would be needed to distinguish a short search from the end of a buzz.

### Does skipping those rows matter?

**Exploratory, after seeing the scores.** Of the 899 intervals, **843** start within 5 ms of the buzz end in the extract. The remaining **56** start over a second later, up to 19.5 s. Three intervals have a second row in S299R. We changed all 902 rows, leaving the other 576 fragment rows in place. Marking changes only the label to `weak`. Skipping removes the rows before the scorer decides who is next. Neither rewrites the published `nextLabel` or pause fields.

Two examples selected for sensitivity from @kviz781's studies use the same five-check rule. Each cell gives the primary sample size and the **largest** of five day-level p values. The signs agreed in every run. All five p values must be below .01.

| S299R score | Original | Mark 899 | Skip 899 | Skip all 1,478 rows |
| --- | ---: | ---: | ---: | ---: |
| [T-4069](../../theories/failed/s299r-post-buzz-rc-duration-vs-pre-buzz.md) · train duration after vs before a buzz | 495 / .35742 | 491 / .10156 | **823 / .00391** | **831 / .00391** |
| [T-4062](../../theories/failed/s299r-buzz-fluke-rate-vs-rc-fluke-rate.md) · fluke rate during a buzz vs the preceding train | 917 / .11035 | **916 / .00928** | **916 / .00928** | 912 / .01025 |

- In T-4069, skipping the 899 intervals expands the primary sample from 10 deployment dates and 12 tags to 11 dates and 14 tags. Skipping just the 843 nearest intervals also passes (825 comparisons). Skipping only the 56 later ones fails (493).
  With all 1,478 rows skipped, P1 has 831 comparisons on 12 dates across 15 tags. G1 retains 608 on 10 dates and gives the largest p value (4 of 1,024 sign patterns, .00390625). G2 gives .00146484.
- T-4062 accepts five clicks, whereas the S299R rule requires more than five. Skipping only the 17 five-click rows in the subset reproduces the 916-case result. Skipping the 843 nearest intervals leaves the original score unchanged. The full filter misses the cutoff on G3.

These are checks of selection on reused recordings. Neither result warrants changing the original verdict. [Replay](after_buzz.py) uses the original loaders and scoring functions on temporary copies. Run `python3 -I after_buzz.py "$DATA/Supplement_data.csv"` here with NumPy installed. It also reports the complementary removal of just the other 576 rows. Both examples then fail.

## Which counts agree

The [original audit](README.md) counted 1,478 fragment rows. We kept the first row per tag, elapsed start and label in each table before matching. That removes 37 repeated RC rows from S299R, 16 of them fragments. We required the same tag and label and **both** elapsed boundaries within 5 ms, unique in both directions. All 5,967 other RC and 1,924 definite buzzes also matched. The one uncertain buzz is no definite buzz and interrupts adjacency.

- Every deployment date gave 100% fragment overlap, also after leaving any one date out. Restricting S299R to BP rows before the first recorded sonar type left 824/824, including 499/499 after a buzz. This does not certify absence of sonar.
- With repeats retained in S299R, 1,456/1,478 fragment rows matched uniquely, 16 were ambiguous and six matched only the start. Keeping repeats in both tables gave 1,462/1,478 unique matches. All [six copies](plan.md#copies) retained the same 5,967 matches for other RC. Copies that remove or relabel fragments have no fragments left under RC.

## Can individual click times settle it?

No. Following [T-2648](../click-imprint/intervals.md) on different tags, we checked the same tag's elapsed clock in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Two distinct listed clicks had to fall in order within 0.1 s of the two edges. Nine fragments on sw17_186b lacked room for the shifted windows. We required the full windows inside the first and last listed times.

| After a buzz | Covered | Start hit | Both edges | Both at −10 s | Both at +10 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fragments | 890/899 | 675 | 290 | 494 | 119 |
| Other RC | 997/997 | 892 | 844 | 232 | 145 |

The backward shift is a poor chance comparison. Checking afterwards, we found that moving both ends back ten seconds puts both inside the preceding buzz for 589/899 fragments versus 75/997 other RC, before restricting coverage. A single-click fragment cannot by itself supply two distinct hits. Missing marks do not imply silence. The click list contains sonar-exposed tags outside the cue-rate authors' list. In the BP subset the two-edge counts were 156/499 versus 481/562.

A separate implementation checked the joins and click windows from the inputs. A first binary floating-point pass counted one more backward-shift hit on sw17_182a (495 vs 494). The printed difference exceeds 0.1 s by 0.00000000000036 s. Both calculations agree using decimal input values. This affects no unshifted count.

## Replay

Python 3.11+ standard library, from this directory. The first command needs only the 4 MB supplement outside Git. The optional second input adds the individual-click check. No manual matching.

```sh
python3 -I overlap.py "$DATA/Supplement_data.csv"
python3 -I overlap.py "$DATA/Supplement_data.csv" "$DATA/clall.txt" | diff -u overlap.txt -
python3 -I test_overlap.py
```

Expect `unique fragment 1462/1462 other 5967/5967 BUZZ 1924/1924`, an empty diff and three passing tests. To use the lookup locally, `overlap.classify(path_to_supplement)` yields each shared-tag RC interval from the extract, its class (`fragment`, `other`, `unknown`) and whether both lists also match the preceding buzz.

- Saana Isojunno and colleagues, 3S field and audit teams, [S299R](../../SOURCES.md#s299r-regular-search-trains), [Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv). Rule and copies by @sergey-nechaev, [#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512).
- Alec Burslem, Patrick Miller and Saana Isojunno, 3S teams, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), [OSF g698z](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. Used @rskvazh's [credited RC/BUZZ extract](../dc-blackfish-audit/extract/README.md) from [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107). No raw R workspace required.
- Tiago A. Marques and the cue-rate and tag teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), clall.txt under Related Files in the [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). S299R and S429C have no separate data license identified. Local analysis only. All three SHA-256 pins are checked. Only aggregate counts published.
