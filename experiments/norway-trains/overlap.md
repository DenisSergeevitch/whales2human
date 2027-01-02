# T-5512 · A second Norwegian table carries all 1,462 fragments

2 January 2027 · @691354-sudo with OpenAI Codex · [plan before matching](overlap-plan.md) · [counts by date and tag](overlap.txt) · [code](overlap.py)

**Switching tables does not remove short or fast trains.** [T-5512](README.md#what-this-cannot-show) asked whether the second table lists the fragments too. We found both boundaries of **1,462 of 1,462** distinct fragments in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), labelled regular clicks (RC). Moving the intervals ten seconds earlier or later gave **zero** matches each way. This held across all 12 deployment dates. The releases share recordings and may share annotation decisions.

## What to do before counting a return to search

On the 15 tags shared with [S299R](../../SOURCES.md#s299r-regular-search-trains), **899 of the 1,955 RC rows immediately after a buzz in the S2648R extract (46%)** fail the S299R authors' train filter. The other table alone has no click count for applying that rule. Its original label does not resolve it either. Both 1,349 fragments and 5,956 other trains carry `soc`.

| S2648R on the shared tags | Total RC | Fragment in S299R | Passes train filter | No matching row |
| --- | ---: | ---: | ---: | ---: |
| All distinct starts | 7,785 | 1,462 | 5,967 | 356 |
| Immediately after a buzz | 1,955 | 899 | 997 | 59 |

This reverse count was added after the planned comparison. “Immediately” means next in the **RC/BUZZ extract**, with no bound on elapsed time. Other sound categories are absent from this extract. All 1,896 matched returns also share the preceding buzz's two boundaries. The 59 unmatched cases stay unknown. We cannot extend these fractions to other tags.

If reproducing the authors' train rule, keep RC with more than five clicks and at most five clicks per second. For a timing study, decide in advance whether a fragment breaks observation or may be skipped. Skipping it can change which train comes next. A fragment could be real sound. A blind review of raw audio would be needed to distinguish a short search from the end of a buzz.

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
