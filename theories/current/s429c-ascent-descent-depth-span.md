# T-2978 · Sperm whales stop regular clicking much deeper on ascent than they start on descent across all seven regions (`S429C`)

- **Verdict:** `ONSET_CESSATION_DEPTH_ASYMMETRIC` (Stage 3; zero listener claim)
- **PR:** [#2978](https://github.com/DenisSergeevitch/whales2human/pull/2978)
- **Frozen plan:** [`experiments/s429c-ascent-descent-depth-span/plan.md`](../../experiments/s429c-ascent-descent-depth-span/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-ascent-descent-depth-span/score.py) · [`check.py`](../../experiments/s429c-ascent-descent-depth-span/check.py) (pure Python stdlib, max diff `5.684e-14`)
- **Dataset:** `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `117` qualifying listed tags across 7 regions; SHA-256 verified at runtime; Tiago A. Marques and the original multi-site tag teams, including the Dominica Sperm Whale Project, cited in [`SOURCES.md`](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales))

## Plain-language summary

On a deep foraging dive, a sperm whale begins emitting regular search clicks early during descent and stops clicking during ascent. Across `117` listed tags (`829` deep dives with `max_dive_z >= 200 m`, `dive_dur >= 300 s`, `>= 30` clicks) in `S429C`, whales begin clicking at a tag-average depth of **`185.44 m`** on descent (`z_first`) and stop clicking at **`470.53 m`** on ascent (`z_last`) — a within-dive asymmetry of **`d_tag = +285.09 m`** (`113/117` tags positive, `p_tag = 0.0001`, 95% tag-bootstrap CI `[+259.80, +311.54] m`). The effect holds in **`7/7` global regions** (`d_region = +298.77 m`, exact `2^7` `p_region = 0.0156`), persists on very deep dives (`>= 400 m`, `+287.40 m`), represents **`+36.3%`** of maximum dive depth when normalized (`G2`), and holds across all `149` tags in `clall.txt` (`+243.44 m`, noting that the `32` unlisted tags include sonar-exposed deployments documented in `experiments/unlisted-tags/README.md`).

## Observed results vs. guards

| Spec | Cohort | Tags | Dives | `z_first` (m) | `z_last` (m) | `d_tag` | `d_region` | `p_tag` | `p_region` | Pos tags | Pos regions | 95% tag-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Listed tags, `max_dive_z >= 200 m` | 117 | 829 | `185.44` | `470.53` | `+285.09 m` | `+298.77 m` | `0.0001` | `0.0156` | `113/117` | `7/7` | `[+259.80, +311.54]` |
| **`G1` (deep)** | Listed tags, `max_dive_z >= 400 m` | 116 | 814 | `186.76` | `474.15` | `+287.40 m` | `+300.61 m` | `0.0001` | `0.0156` | `112/116` | `7/7` | `[+261.61, +314.75]` |
| **`G2` (normalized)** | Listed tags, `(z_last - z_first) / max_z` | 117 | 829 | `185.44` | `470.53` | `+0.3634` | `+0.3687` | `0.0001` | `0.0156` | `113/117` | `7/7` | `[+0.3340, +0.3930]` |
| **`G3` (all tags)** | All `clall.txt` tags (incl. 32 unlisted sonar-exposed) | 149 | 1084 | `160.16` | `403.60` | `+243.44 m` | — | `0.0001` | — | `125/149` | — | `[+213.97, +274.60]` |

### Regional breakdown (`P1` primary, metres)

| Region | Tags | Dives | Mean `d_z` (m) | Pos tags |
| :--- | ---: | ---: | ---: | ---: |
| Kaikoura | 6 | 24 | `+474.97` | `6/6` |
| Mediterranean | 8 | 48 | `+383.92` | `8/8` |
| Azores | 29 | 309 | `+339.60` | `28/29` |
| Delaware | 7 | 20 | `+269.29` | `7/7` |
| GoM | 26 | 139 | `+257.51` | `26/26` |
| Dominica | 32 | 223 | `+248.29` | `31/32` |
| Norway | 9 | 66 | `+117.80` | `7/9` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S429C` records only click timestamps and depths (`clall.txt`), not continuous dive-profile pressure or vertical speed, so this test cannot separate physiological/prey-abandonment silent ascent from social/acoustic cues or surface-recovery timing.
- **Next decisive test:** Pair onset/cessation depths with continuous tag pitch, vertical speed, and fluking kinematics (e.g., `S299R` / `S06`) to test whether ascent click cessation aligns with the end of active foraging pitch/buzzes or a fixed oxygen-reserve transit threshold.

## Reproduction

```bash
python experiments/s429c-ascent-descent-depth-span/score.py --self-test
python experiments/s429c-ascent-descent-depth-span/score.py --data-dir /path/to/s429c --json-out t2978.json
python experiments/s429c-ascent-descent-depth-span/check.py --data-dir /path/to/s429c --score-json t2978.json
```
