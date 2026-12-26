# T-3338 · Replay the slow-click reply audit

[Result](../../theories/current/slow-reply-copies.md) · [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) · [First plan 96837d71](https://github.com/Waland2/whales2human/blob/96837d71468220b776bfeb0d4378e4bb88456fdd/experiments/slow-reply-copies/plan.md) · [Omission plan 3a00ba4c](https://github.com/Waland2/whales2human/blob/3a00ba4ce8ac6f8f6695e69015f7e56464154f57/experiments/slow-reply-copies/omission-plan.md)

## Inputs and replay

From the repository root, put D outside the checkout. Use a new output path for the locator CSV. Tested with Python 3.12.16. The two programs verify SHA-256 before reading. Neither executes R code. No manual event picks.

```sh
D="$(mktemp -d)"
curl -fLsS --retry 3 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/experiment_clean.RData"
curl -fLsS --retry 3 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/Supplementary_data.Rdata"
python3.12 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 rdata==1.1.0
E=experiments/slow-reply-copies
"$P" -IB "$E/score.py" "$D" --details "$D/locators.csv" > "$D/score.txt"
"$P" -IB "$E/check.py" "$D" "$D/locators.csv" > "$D/check.txt"
diff -u "$E/score.txt" "$D/score.txt"
diff -u "$E/check.txt" "$D/check.txt"
```

| View | Archive, version and terms | Scope and split |
| --- | --- | --- |
| sw19_241a, b acoustic audit | [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem, Patrick Miller and Saana Isojunno (2025), [OSF g698z](https://doi.org/10.17605/osf.io/g698z) v1, CC BY 4.0, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9` | Both sw19_241 tag lists on 29–30 August 2019. All 225 and 140 SC starts and the RC, BUZZ, SON starts, no interval ends. Same deployment as [T-2648](../click-imprint/intervals.md). |
| sw19_241a, b depth | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) · Paul J. Wensveen and colleagues (2025), [study](https://doi.org/10.1016/j.marpolbul.2025.117742), data at 0a36e4c7, no separate repository license identified, link only, SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8` | Same paired deployment. Prior depth samples from 1,406 and 1,254 minute grids. As in [T-505](../../theories/current/pressure-time.md), nominal b origin is a plus 4,230 seconds. |

Credit the 3S-2019-OPS field, acoustic audit and pressure teams. All views and alternate [clock readings](../click-imprint/pings.md) belong to one exploratory group. No reserved recording. We used [@gulldan's reader](../click-imprint/intervals.py) and checked the rounded clock anchors against the [ship extract](../click-imprint/review.md). No raw media or R objects included.

| View on 29–30 August 2019 | Nominal span in seconds from a's origin | Records used |
| --- | --- | --- |
| S2648R v1 sw19_241a | Query histories from 4,346 through the last target screen before 79,299.5 | 225 SC, 1,522 RC, 448 BUZZ, 297 SON starts on the full list |
| S2648R v1 sw19_241b | Same after adding 4,230 s | 140 SC, 1,200 RC, 388 BUZZ, 295 SON starts on the full list |
| S160W sw19_241a | Pressure grid 65.16 to 84,365.16 | Latest two depths before each minute, 1,406 rows available |
| S160W sw19_241b | Pressure grid 4,230.16 to 79,410.16 | Same rule, 1,254 rows available |

The lag check looks another 30 seconds on either side of potential copies. The shifted controls also move the sender's SC marks by a minute. All use the full lists. Grid coverage says nothing about continuous audio. Earlier uses include [T-505](../../theories/current/pressure-time.md), [T-2648](../click-imprint/intervals.md) and the [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054).

## What counted

[score.py](score.py) issues 37,440 ticks in each direction over 1,248 minutes, seconds 4,410 through 79,288 on the nominal a clock. All minutes pass the pressure check. No nonfinite selected start or missing depth. Each eligible tick passes a truncation test and insertion of a target at the decision time. The pressure samples are identical within a minute by design. A completed minute does not capture finer movement.

| Sender | Recent target excluded | Recent sender then excluded | Cue ticks | Control ticks | Unmatched cues | Matched cues | Distinct controls / uses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a | 447 | 167 | 94 | 36,732 | 46 | 48 | 312 / 452 |
| b | 570 | 91 | 71 | 36,708 | 33 | 38 | 178 / 323 |

Across 41 matched minutes, 78 cue windows and 765 control uses missed. Two more hits were among 79 unmatched cues. The 10 positive control uses represent five ticks. The comparison takes a mean within each matched set, so 10/775 does not give the baseline. Every cue and all corresponding control uses, including misses, can be traced in the generated CSV. Times are in seconds on a's scale. Target ranks are one-based in the receiving tag's sorted SC list, zero for a miss. The two words near and repeat both flag a potential copy. A possible copy changes only the outcome credit.

[Full counts](score.txt) give the following pooled differences in percentage points. Bounds allow either credit for each ambiguous target, consistent across all windows. Lost and gained counts compare matched cue ticks against nominal at fixed sender and decision time. Under the four clock changes, no raw cue hit flipped on shared ticks. Two screen decisions flipped at +1 second and one under all ship arrivals.

| Clock or control | Cues | Lost / gained | Raw | Screened | Bounds |
| --- | ---: | ---: | ---: | ---: | --- |
| Nominal | 86 | 0 / 0 | +5.89 | +2.98 | +2.98 to +5.89 |
| b −1 s | 93 | 18 / 25 | +4.68 | +1.45 | +1.45 to +4.68 |
| b +1 s | 92 | 26 / 32 | +4.73 | −0.71 | −1.80 to +5.81 |
| Early tenth of ship arrivals | 88 | 8 / 10 | +4.62 | +1.78 | +1.78 to +4.62 |
| All ship arrivals | 89 | 24 / 27 | +2.64 | +1.51 | +0.39 to +3.76 |
| Sender SC −60 s | 114 | 83 / 111 | −1.05 | −2.28 | −2.80 to −0.52 |
| Sender SC +60 s | 115 | 82 / 111 | +4.73 | +0.71 | −1.03 to +6.47 |
| Earlier controls only | 40 | 46 / 0 | +12.50 | +5.00 | +5.00 to +12.50 |

## Independent check

[check.py](check.py) reads primitive XDR vectors directly with the published T-2648 offsets, checks the pressure grid and starts from each SC's possible cue tick. Direct window membership tests replace binary searches. The [recount](check.txt) matches all 861 nominal matched rows including first ranks and ambiguity flags. It also reruns both directions for each of the [planned single omissions](omission-plan.md). The first distinct-time assertion stopped before deletions because a155 and a156 coincide. The [clarification](https://github.com/Waland2/whales2human/commit/8785c16858e6e43979e722bb560c33ea2db3b831) keeps both rows, removing only one per trial.

In 365 supported trials the weakest screened difference was +0.66 points after removing b27 or b28, the strongest +5.25 after removing a23. The two programs agreed on the matches and hit classes after every deletion in a local comparison. A separate Codex calculation from the same sources reproduced the pooled scores and deletion extremes using a vectorized reconstruction. These checks test the calculations only.
