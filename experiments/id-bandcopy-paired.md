# The same earlier pair still accepts about half of outside bearings

On the 34 [frozen galleries](id-bandcopy-next.md) containing both query types, acceptance averaged **91.52% for present and 53.52% for outside bearings**. The difference was 38.00 percentage points. Correct recovery was 88.74%. The [plan](id-bandcopy-paired-plan.md) weights queries equally within type and gallery, then galleries equally within evening and finally the four evenings equally. The spacing radius stays at 0.100 ms.

| Evening | Galleries | Present accepted | Present correct | Outside accepted |
|---|---:|---:|---:|---:|
| 25 Nov | 9 | 100% | 88.89% | 44.44% |
| 6 Dec | 16 | 87.50% | 87.50% | 29.17% |
| 8 Dec | 7 | 78.57% | 78.57% | 40.48% |
| 15 Dec | 2 | 100% | 100% | 100% |

The 34 site-minute lists cover 33 two-minute blocks in 28 ten-minute file intervals. By raw queries the rule accepted 34/38 present, including 33 correct, and 20/45 outside. Omitting an evening left a 31.22–50.66 point acceptance gap and 38.03–61.64% outside acceptance. The two galleries on December 15 have the same total evening weight as the sixteen on December 6.

## Which cuts could share samples?

The [S09 exports](who-clicks/README.md) from Rychen et al., WhaleSonic v1.0, processed for #2686, list matched click centres by channel for selected trains. They do not identify which strong clicks supplied the pulse estimate. We used every listed click as a possible [16 ms cut](who-clicks/clicks.py) beginning 2 ms before its centre. Relative times use the same [clock correction](who-clicks/voices.py) within each channel and file. Requiring separation greater than 16.1 ms allows for rounding to 0.1 ms at both ends.

Five galleries lack complete query evidence. In the 29 complete galleries, the smallest reference-to-query separation on the same channel was 146.3 ms. Seven had possible same-minute overlaps (three reference pairs and six query pairs). No further conflicts across retained galleries were found. A direct enumeration verified the within-gallery overlap test and the delay table confirmed channel membership.

The 22 remaining galleries span 22 blocks in 20 file intervals. Present acceptance and correct recovery both averaged **91.48%** (22/24 raw). Outside acceptance averaged **49.49%** (12/29 raw). Omitting an evening gave a 35.28–55.98 point gap and 32.65–56.39% outside acceptance. The evidence screen can be selective because the parent exported only trains used in earlier comparisons. Disjoint channels or samples can record the same physical event. These checks do not establish independent callers, source entry or distinct animals. A bearing can move.

[Gallery screening](id-bandcopy-paired-galleries.csv) · [Evening results and omissions](id-bandcopy-paired-results.csv) · [Code](id_bandcopy_paired.py). Run `python3 -IB experiments/id_bandcopy_paired.py` from the repository root. No network or audio required.
