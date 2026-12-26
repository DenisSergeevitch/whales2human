# T-2946 · Tag rotation picks the annotated wearer in 43 of 50 pairs, level alone in 49

**In one recording of ATWOOD the orientation model trails the simple rule of picking the louder series.**

## Hide a recording block

A slipping tag can change the left–right delay even when the caller is its wearer. Does fitting the relationship between orientation and delay on other recording blocks recover which nearby coda belongs to the wearer? The comparison combines [T-914](../../experiments/stereo-caller-label-plan.md) and [the orientation check](https://github.com/DenisSergeevitch/whales2human/pull/1474) in a label assignment task.

The original Dominica observations all come from sw061b on March 2, 2015. The deployment metadata name ATWOOD (ID 5586). For each of ten REC blocks we predict the wearer delay from the other blocks with at least five measured focal rows. This can use later observations. Pair construction assumes **one focal and one nonfocal** series and uses existing mark times. It does not solve detection, identify the other whale or select among arbitrary numbers of callers.

Of 218 linked stereo clips, 214 have at least three usable clicks. Of 1,310 marks we use 1,272, dropping 16 close to competing marks, 13 for clipping, eight on correlation and one on level. There are 59 starts paired within a second, 50 after requiring distinct stereo lags. No coda is reused among the 50. The same recording and annotation process are shared.

## The strongest alternative wins

Correct credits for rotation, a fixed lag and the louder coda are 43, 34.5 and 49 respectively. Weighting seven scored blocks equally changes the comparison to **79.38%, 77.56% and 92.86%**. Rotation misses both the 80% requirement and the planned advantages. Removing block 124 even reverses its advantage over fixed delay. Removing the separation screen gives 76.14%, 72.48% and 90.48% over 59 pairs with equal block weights.

The level error is the pair on physical S19A lines **184 and 183**. Both delay methods get this one right. Rotation instead misses lines 9/10 and six other pairs which level gets right. The output includes all pairs with any miss or tie. A rule combining the methods after inspecting this exception would require a new test.

The level result measures agreement with an annotation that may itself depend on loudness. A nearby or favourably oriented animal can be louder. Motion-based attachment estimates and the order-based clip join cannot supply independent source labels. The recording cannot establish a general 98% caller classifier.

## Checks and limits

The predicted span of each matched clip passed the length check. A separate fit to the extracted per-coda measurements, using integer lag ticks and a different regression implementation, reproduced the three scores and the lone level error.

Repeat across new tag wearers using independent emission labels and a matched-level challenge.

[S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture), [S07](../../SOURCES.md#s07-wham-clips) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2946](https://github.com/DenisSergeevitch/whales2human/pull/2946). [Plan](../../experiments/wearer-rotation-match/plan.md) · [Replay and credits](../../experiments/wearer-rotation-match/README.md) · [Results](../../experiments/wearer-rotation-match/result.txt).
