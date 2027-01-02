# Did it matter which gap came first?

2 January 2027 · @musashimiyomoto with OpenAI Codex · [listener guide](../../theories/current/listener-summary.md) · [four-click result](../../theories/failed/fast-four.md) · [plan](order-plan.md) `fb5c3eb940` · [full output](order.txt) `cf36e2a004` · [direction-blind check](blind.txt) specified afterwards at `a72f530b9f`.

**The forecast lost. The direct comparison is missing.** All three next starts after a long first gap came on 1 April 2015. All three openings with the long gap last were on 2 March 2015. Not one recording group had both orders and a hit. It would be a mistake to compare those dates as if the same two whales had heard both rhythms.

## What the apparent pattern was

Among the 13 motivating changes into `10i`, four had another listed start in the second after click four. Only **two** have a long first gap: 52 and 129, both [incomplete](../../theories/current/ending-sound.md). In 2298 the long gap is in the **middle**, in 3906 there isn't one. We removed all 13 as targets before comparing orders. Nothing here tests the meaning of `10i`.

We asked about *every* comparable four-click opening by a nonwearer, not only long trains and not only calls with a known return. Count a new wearer mark within one second after click four. Short means below 100 ms; the longer interval is at least 100 ms. Keep the same elapsed time and the same three interval lengths in the baseline, but hide which outer gap was longer. The baseline also knows the wearer's recent starts and clicks, surrounding activity and time in the piece. Train on other recording groups only. For long-first, multiply baseline odds by √1.5; for long-last, divide by the same factor. Other patterns train the baseline but get no directional forecast. No later click from that series enters the decision.

| First three gaps | 2014–16 starts / openings | May 2018 starts / openings |
|---|---:|---:|
| Long, short, short | 3/44 | 0/3 |
| Short, short, long | 0/3 | no examples |
| Short, long, short (no vote) | 0/14 | 4/8 |
| All other shapes (no vote) | 85/1,435 | 19/103 |

[S19A](../../SOURCES.md#s19a-retagged-deployment) on 14 dates gave 1,967 outside listings. Lost 74 without a qualifying prefix, 34 outside estimated wear, 13 prompts, 237 with a wearer start between the first and fourth clicks inclusive and 113 at excerpt edges. That leaves **1,496**. [S04](../../SOURCES.md#s04-may-recordings) on two dates gave 171 usable outside listings before losing three prefixes, 43 concurrent starts and 11 edges, leaving **114**. Across both, 50 openings got directional forecasts. [Full accounting](order.txt) includes blank and disputed sheets. The first 20 s of history need not be covered, the last listing is only a censoring proxy and an unlisted start is **not** known silence. Role labels are retrospective and can pool callers.

## The closest real comparisons

The three hits on sw091b are 2703→2704, 2741→2742 and 2743→2744, respectively 560, 286 and 378 ms after click four. None has a joined [S07 stereo pair](early.txt). The 9/10 separated pairs from the earlier test therefore cannot establish two directions here. All three opposite openings are on sw061b (645, 1063, 1182). Only 1182 has nonoverlapping long-first alternatives in the same piece and role: four of them. **All four compare two windows with no listed start.** Even before requiring a close duration, no choice among these pairs could show the predicted advantage.

The closest span, 1182 vs 1202, differs by just 4.91 ms, but the largest corresponding gap discrepancy after reversal is 21.32 ms, outside the 10 ms limit. No pair passes both span and reversed gaps. No extra recording view supplies a missing reverse example: of the additional tags and overlapping or disputed May sheets screened separately, only sw090a contributes directional cases (three long-first, none with a listed start). Never add those views to the main counts.

## What the forecast and controls say

* On 47 directional openings in five earlier groups, the unordered baseline expected 2.62 starts after long-first and .11 after long-last. Equal-group Brier error rose from .037903 to .039293 (gain **−.001390**). Only G3 improved. Without G6 the sign just flips (+.000117); without G3 it is −.002508. Whole-group sign flips: 24/32 at least as favorable; local rotations 5,000/5,000 including identity. Just one piece and role could exchange directions, five cases and zero hits. The groups are not 47 independent trials. May lost .007009 on three long-first openings, not a transfer test of both directions.
* Adding prior [S06](../../SOURCES.md#s06-depth-and-posture) depth and speed gave −.001537 for order. Keeping unflagged A gave −.001493; removing flagged windows gave −.002788. Counting edges as listings, allowing concurrent starts and putting back prompts separately all lost. With the prompts back the **pooled** score turned positive while the equal-group score stayed negative. Only 17/47 earlier decisions retained the same side of the 100 ms cut under the ±2 ms per-click stress. None of the three target onsets is near the one-second window's endpoints.
* On earlier windows with history back to one second before onset, the forward gain was −.001430. Giving the future order to the model for the *preceding* second gave +.009923 by equal groups but −.002275 pooled. This is a timing diagnostic, not a backward response. The apparent benefit is not specific to a future start.
* **Without the 100 ms boundary:** require one outer gap to exceed both others by at least 10 ms. The earlier sample now gives 36/748 vs 2/48, gain −.001801 across six groups, negative after every group deletion. Only three of 101 nonoverlapping opposite-order edges have different outcomes. One pair survives near-reversal (sw106a 3236/3240, span difference 2.73 ms, largest gap discrepancy 8.56 ms). Neither window has a listed B; the last-click clocks differ by 8.28 s, not within .5 s. Six first-side hits end at flagged B rows. Of three joined stereo pairs, two pass the direction and first-mark test. None supplies the opposite side.
* **A misleading success.** Both May dates improved under that relative rule, +.004879 on average. But all 54 directional openings were long-first. After seeing this, we gave the *same* upward adjustment to either order. [All 54 probabilities were identical](blind.txt), including the nine hits. The baseline knew that the longest gap was at an end but not which end. Increasing its low probabilities on those cases requires no knowledge of direction. On the earlier primary sample only 3/47 predictions changed between the blind and directional rules, none a hit. The slight saving over the blind increase (+.000085) did not beat the original baseline.

**Decision:** retire this specific adjustment. The recordings do not establish that order matters or that it does not. A useful new collection would need both rhythms in the same localized pair, similar gap sizes, prior movement and calling clocks, enough windows with different outcomes across encounters and independent checks of continuous coverage. Changing the cutoff again on these dates would not supply that evidence.

## Replay

Continue after the [four-click setup](README.md#replay-the-four-click-test) in the same shell. Same Python, libraries and inputs. Also fetch three [overlapping views](../sensor-shape.sha256), only for the separate inventory. [Source credits and terms](README.md#replay-and-credit). Same recordings; no new audio. In particular S07 is a join to the previous [derived direction checks](early.txt), not a new waveform measurement.

```bash
awk '$1 ~ /^S04\/sw140b_Coda_(19|21|26)\.xls$/ {print $1,$2}' experiments/audio-caller-check-files.tsv | tr -d '\r' |
while read -r name id; do
  curl -fLsS "https://drive.usercontent.google.com/download?export=download&id=$id" -o "$d/$name" || exit 1
done
for test in order blind; do
  OPENBLAS_NUM_THREADS=1 "$d/env/bin/python" -IB "$x/$test.py" \
    "$d/S19A.csv" "$d/dialogues.csv" "$d/S06" "$d/S04" > "$d/$test"
  diff -u "$x/$test.txt" "$d/$test"
done
```

Expect empty diffs. [Census and controls](order.py) · [forecasts](order_score.py) · [matching bounds](mirror.py). Separate Codex workers implemented the matching bounds and a [forward scan](check_order.py) using the independent decimal reader. The scan checked all 1,610 keys, order classes and first target lines or misses; wear limits are shared. [A second optimizer and edge enumeration](blind.py) use the same features and trial definitions to check the estimates and pair bottleneck. No manual matching or independent biological replication.
