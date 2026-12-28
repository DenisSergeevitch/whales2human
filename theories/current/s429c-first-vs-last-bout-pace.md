# T-4090 · Last vs. first click-bout pace ln(ICI_last / ICI_first) in S429C (Exploratory; `95` tags)

- **Status:** **Exploratory descriptive pattern on reused `S429C` data** (Stage 3; individual foraging click-segment dynamics; zero listener, recipient, or next-move forecast claim; **mostly dive phase and depth** — vanishes in depth-matched segments)
- **PR:** [#4090](https://github.com/DenisSergeevitch/whales2human/pull/4090)
- **Frozen plan:** [`experiments/s429c-first-vs-last-bout-pace/plan.md`](../../experiments/s429c-first-vs-last-bout-pace/plan.md) (committed in `551fc5dff` before scoring; see **Plan-vs-code discrepancies** below)
- **Scorer, arithmetic check & post-hoc diagnostics:** [`score.py`](../../experiments/s429c-first-vs-last-bout-pace/score.py) · [`check.py`](../../experiments/s429c-first-vs-last-bout-pace/check.py) (pure Python stdlib arithmetic check sharing `score.py`'s loader/filters, max diff `5.551e-17`) · [`posthoc_depth_match.py`](../../experiments/s429c-first-vs-last-bout-pace/posthoc_depth_match.py)
- **Dataset & earlier looks:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; no separate license identified; local analysis only; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Earlier looks on `S429C` click timing and depth include `T-2463`, `T-2465`, `T-2630`, `T-3524`, `T-3619`–`T-3630`, and sibling same-day runs `#4086`–`#4089`. The plan was committed 21 s before scoring with no held-out split and no multiple-testing correction across the batch, so this is an exploratory reproduction on already-examined data rather than a confirmation.

## Plain-language summary

Within deep `> 120 s`-delimited click segments (`max_seg_z >= 200 m`) containing `>= 3` qualifying listed-click bouts (`>= 5` clicks and `>= 4` intervals in `(0.20, 2.50] s` per bout) in `S429C`, the last qualifying bout has a shorter median click interval than the first qualifying bout (`P1 = -0.4145` across `95` tags / `862` segments, `4/95` positive tags, `p = 0.0001`, 95% CI `[-0.4658, -0.3658]`, meeting the pre-set `p < 0.01` gate across `P1` and `G1`–`G4`).

However, following independent recount and diagnostics by `@siriusfreak` (reproduced in `posthoc_depth_match.py`), **this contrast is mostly dive phase and depth rather than a depth-independent bout-order effect**: first bouts open the descent (median `217.2 m`) while last bouts occur much deeper (median `553.4 m`, median `dz = +278.6 m`), most of the drop occurs in the very first step (`ln(b2/b1) = -0.2137` vs. `ln(b_last/b_last-1) = -0.0238`), and **depth-matched segments show no significant effect** (`|dz| < 25 m`: `+0.0010`, `17` tags, `p = 0.9902`; `|dz| < 50 m`: `-0.0269`, `27` tags, `p = 0.6537`; `|dz| < 100 m`: `-0.0794`, `53` tags, `p = 0.1450`).

## Observed results vs. coded guards

| Spec | Units | Observations | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All listed clicks (`max_seg_z >= 200 m`), by tag) | 95 | 862 | `-0.4145` | `0.0001` | `4/95` | `[-0.4658, -0.3658]` |
| **`G1`** (Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting; minimal effect because bouts already exclude ICIs `<= 0.20 s`)) | 95 | 863 | `-0.4146` | `0.0001` | `4/95` | `[-0.4645, -0.3648]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`)) | 70 | 862 | `-0.4100` | `0.0001` | `4/70` | `[-0.4666, -0.3534]` |
| **`G3`** (Deeper segments (`max_seg_z >= 400 m`)) | 93 | 822 | `-0.4302` | `0.0001` | `2/93` | `[-0.4797, -0.3831]` |
| **`G4`** (Coded: drop bouts with mean depth `< 200 m` before taking first/last; see literal `G4` below) | 94 | 839 | `-0.3437` | `0.0001` | `5/94` | `[-0.3869, -0.3023]` |

## Dive-phase & depth confound (post-hoc diagnostics, credited to `@siriusfreak`)

Reproduced in [`posthoc_depth_match.py`](../../experiments/s429c-first-vs-last-bout-pace/posthoc_depth_match.py) on the same `862` scored segments (`95` tags):

- **Different dive phases and depths:** First bouts have median depth `217.2 m` (opening descent; `@siriusfreak` notes 99% descending), whereas last bouts have median depth `553.4 m` (median `dz = +278.6 m`; `@siriusfreak` notes 98% follow the deepest point).
- **Front-loaded in the first step:** `ln(b2 / b1) = -0.2137` (`9/95` pos, `p = 0.0001`), whereas `ln(b_last / b_last-1) = -0.0238` (`29/95` pos, `p = 0.0143`).
- **Depth-matched segments erase the effect:**
  - `|dz| < 25 m`: **`+0.0010`** (`17` tags / `31` segments, `4/17` pos, `p = 0.9902`)
  - `|dz| < 50 m`: **`-0.0269`** (`27` tags / `49` segments, `9/27` pos, `p = 0.6537`)
  - `|dz| < 100 m`: **`-0.0794`** (`53` tags / `121` segments, `11/53` pos, `p = 0.1450`)
- **Short / buzz-approach intervals (`<= 0.5 s`):** `67.7%` of pooled kept intervals in last bouts are `<= 0.5 s` vs. `26.2%` in first bouts (`@siriusfreak` notes `61%` vs. `14%` across bouts and `-0.259` after dropping buzz bouts and `<= 0.5 s` intervals; restricting kept intervals to `> 0.5 s` in `posthoc_depth_match.py` reduces the mean to `-0.2819` across `94` tags / `700` segments).
- **Regional heterogeneity:** Norway is near zero (`-0.0753`, `2/9` pos, `p = 0.1815`), whereas deeper-foraging regions are strongly negative: Azores (`-0.5464`, `1/25`), Kaikoura (`-0.7703`, `0/4`), Mediterranean (`-0.6443`, `0/7`), Dominica (`-0.3933`, `0/30`), GoM (`-0.2926`, `0/16`), Delaware (`-0.2410`, `1/4`).

## Plan-vs-code discrepancies (frozen `plan.md` left unchanged)

Independent review by `@siriusfreak` identified rules in `score.py` that were not stated in or differed from frozen `plan.md`:

1. **Unstated segment length filter:** `split_segments` requires `>= 30` clicks and `>= 300 s` duration. Plan text alone gives `95` tags / `866` segments and `P1 = -0.4142`.
2. **Bout gap rule:** `plan.md` says bouts are separated by `5–60 s` gaps, whereas `score.py` splits at every gap `> 5 s`; `18.7%` of scored segments contain a gap `> 60 s`. Excluding those segments gives `88` tags / `691` segments, `-0.3919` (`@siriusfreak` also verified literal `5–60 s` gives `-0.389` and splitting at `60 s` gives `-0.353`).
3. **`G4` implementation differs from plan:** `plan.md` says `mean bout depth >= 200 m for both first and last bout`, which gives **`71` tags / `438` segments, `-0.3834`** (`3/71` pos, `p = 0.0001`). `score.py` instead dropped bouts with mean depth `< 200 m` before selecting first and last (`94` tags / `839` segments, `-0.3437`).
4. **Inference details omitted from `plan.md`:** The `10,000`-flip sign-flip permutation (`(1+k)/(N+1)`), `5,000`-draw percentile bootstrap, and seed scheme were coded in `score.py` without being written into `plan.md`.
5. **Scope of `check.py`:** `check.py` is a pure-stdlib translation of `score.py` sharing the same loader and unregistered filters, so its `5.551e-17` agreement verifies arithmetic rather than plan compliance.
6. **Terminology:** Earlier text referred to `"mid-segment"` bouts; both `plan.md` and `score.py` actually compare the very first and very last qualifying bouts of each segment.

## Next decisive test

- Test whether any opening-vs.-closing bout pace shift survives on **new, unexamined** continuous-pressure DTAG deployments strictly within **depth-matched bottom-phase bouts** (`|dz| < 25 m`) after excluding buzz-approach intervals (`<= 0.5 s`).

## Reproduction

```bash
python3 -I experiments/s429c-first-vs-last-bout-pace/score.py --self-test
python3 -I experiments/s429c-first-vs-last-bout-pace/score.py --data-dir "$D" --json-out "$D/t4090.json"
python3 -I experiments/s429c-first-vs-last-bout-pace/check.py --data-dir "$D" --score-json "$D/t4090.json"
python3 -I experiments/s429c-first-vs-last-bout-pace/posthoc_depth_match.py --data-dir "$D"
```
