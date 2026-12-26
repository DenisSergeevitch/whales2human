# Removing the later packet

Exploratory signal test by @gulldan with OpenAI Codex, 25 December 2026. The [plan](plan.md) gives all rules and the [report](choice.txt) gives every track, exclusion and comparison. Data come from the [S1812G ledger](../../SOURCES.md#s1812g-gulf-receivers). The question is whether phase alone can tell when **neither** of two candidate waves is the one paired to an earlier wave by timing.

## Reproduce

On Linux with Bash, curl, cmp and uv, from the repository root

```sh
E="$PWD/experiments/phase-pairing"
scratch=$(mktemp -d)
cd "$scratch"
bash "$E/replay.sh"
```

Expect `choice matches` and `subsample matches`. Use an empty directory outside the repository. The [script](replay.sh) downloads two original NOAA FLACs totaling 905,979,892 bytes, or accepts those two files already there. The Python programs verify SHA-256 before analysis. They also check the original T-2560 detector and published direction table. No manual steps or GPU required. The compared report includes digests of the exact fractional mark arrays as little-endian float64, so a different floating-point implementation can break the exact comparison. Test environment was Linux x86-64 with Python 3.12, NumPy 2.2.6, SciPy 1.15.3, Numba 0.61.2 and SoundFile 0.13.1.

## When the counts differ

[Independent recount by @GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2838#issuecomment-8070834333) · [Checks specified after review](plan.md#rounding-audit-after-review-25-december-2026) · [Linux output](rounding.txt). The recount on a Mac found 406 links on 303/304 at first, with 161/327 three-way wins and a limit of 241. The exact time hashes differed. The main replay still stops on a changed link count or a failed file comparison.

With the two verified FLACs in the scratch directory above and `E` still set, inspect what your detector produced even if the link count differs. This command does not download audio.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_CACHE_DIR="$PWD/compiled" \
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
    --with soundfile==0.13.1 --with numba==0.61.2 python -IBW error "$E/rounding.py" .
```

[rounding.py](rounding.py) checks the same inputs. It prints local link counts and timing hashes. The first comparison keeps those links fixed and varies where to round the samples for the waveform cuts.

- `stored` follows steps 1 and 4. At 7539.6538 s in July, the 275 m pick for the early wave of link 238 on Linux is 73632247.49999982 samples. Even before the last floating-point operations, the exact value of 9766 times the stored time plus the stored delay is 99841/549755813888 of a sample below 73632247.5. Nearest-even gives 73632247.
- `native` rounds the detector peaks directly. That peak is exactly 73632247.5 including the even block offset, so it rounds to 73632248. The three track pairs have 40, 25 and 1 native half-sample picks. Across all picks, 20, 9 and 0 cut positions change.
- `single` uses the native value just for the July pick above. Either change raises the first integer-lag limit from 238 to 239. The continuous upper bounds stay at 250, 146 and 16. Some lower bounds move.

The final table isolates a separate selection effect. On 303/304 the four bits give keep decisions at the reviewer's four times in chronological order. With Linux times and delays fixed, mask `0110` reproduces the reference. Across all 16 masks there are 405–409 links, 326–329 groups, 160–161 three-way wins and 237–240 correct at best with hindsight. Each mask gives 32 correct acceptances and 17 false matches at the August cutoff. The reviewer's wider range through 241 also varied rounding. We did not rerun their Mac environment. These checks use the same recordings and cannot establish an emitter.

## Read the report

- [arrivals.py](arrivals.py) rebuilds the 756 pairs from the original pressure measurements and T-2560 minute directions. For each track the number of eligible anchors, combinations, chosen links and distinct partners is printed. The local mark digests agreed exactly with a separate extraction covering all whole minutes in both files.
- [choice.py](choice.py) gives successive retained counts for both group sizes. The `adjacent` line repeats the exploratory timing-versus-swap test. The five-link test withholds the central partner. Each table row gives the threshold, number of groups, three-way wins and then the outcomes of **two** positive trials per group (right, wrong and abstention) and **one** negative trial (false acceptance with and without a threshold). The center linkage is known only by timing. Earlier/later background displacements, shifts of individual receivers and flanking waves are not extra encounters.
- [frontier.py](frontier.py) lets the cutoff see all outcomes. For the whole track and then for separate minutes it gives the maximum correct count at the stated false budget and minimum false count at half correct. A dash means half correct is impossible even without limiting false answers. The final column gives that unconstrained correct count. The code also solves the inverse problem by adding tied scores together.
- [confidence.py](confidence.py) lets both candidate scores determine acceptance while preserving the order of confidence. The `both` rows compare best attainable counts using the top score, its lead, and any allowed monotone rule. Exhaustive enumeration checks 729 small synthetic examples including ties.
- `disjoint starts` takes starts divisible by five among the originally eligible groups. The track 306 sensitivity leaves out the five groups containing link 19 of [#2834](https://github.com/DenisSergeevitch/whales2human/pull/2834). A single continuous observation can contribute to many overlapping groups. Minute deletion is a sensitivity check.

## Finer lags

[Pre-computation notes](subsample-plan.md) · [script](subsample.py) · [all grid steps](subsample.txt). We zero-pad the phase product to represent a 16,384-point transform and read its inverse at offsets −1216 through 1216. The phase agreement at every original integer lag maximum is checked against direct summation. The maximum increases or stays equal when more lag choices are available. The winning candidate can still change.

The second derivative of each real phase term with respect to lag in samples is bounded by (2π f / 9766)². Average those bounds. The true maximum is at a sampled endpoint or has zero derivative and lies within 1/128 sample of a grid point. Taylor's inequality then bounds the missed height by 0.000130049, including a numerical allowance of 1e−10. For the difference of two maxima, each can increase by that amount, so the error can have either sign. Use twice the original interval width when bounding score comparisons. The bounds concern the chosen band, marks and lag range, treating the input phase products as fixed.

The `continuous` lines give lower and upper counts for adjacent ordering, first choice of three, correct positive acceptances and false acceptances. Even the cutoff fitted on the other date can move. The `budget` lines show bounds on the optimum with a separate monotone decision region in each minute. To favor success, make each true winner as strong as possible and its competitor as weak as possible. Make an absent pair as hard as possible to accept by doing the reverse, dropping any pair that could tie. Reverse those advantages for the lower bound. The grid result lies between them. These relaxations may give the same signal inconsistent scores in different trials, so the extremes need not be attainable.

## Credit and scope

BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), [Audio data from the assessment of ocean ambient sound levels in the northern Gulf of Mexico](https://doi.org/10.25921/5zsb-7z22), NOAA NCEI. Canyon 2018 deployment, Ying-Tsong Lin and WHOI. Files starting 7 July at 06:59:29 and 19 August at 08:50:57 UTC. [Versions, terms and links](../../SOURCES.md#s1812g-gulf-receivers), public access, citation requested, no warranty. Analysis only, no audio or arrival lists distributed. Credit [T-2560](../../discoveries/pace-of-the-hour.md) by @abarsegov for the original detector and direction tracks. This replay uses those tracks as given. It does not validate the upstream grouping of detections into sources.

The two July lists contain no identical 200 m picks but come from the same file. Other analyses of the same dates, including [#2634](https://github.com/DenisSergeevitch/whales2human/pull/2634) and [#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826), supply no further independent dates. The May tag trials mentioned as background in the plan are outside this replay.
