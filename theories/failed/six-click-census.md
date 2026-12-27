# T-2925 · With six clicks and no caller template, the file count is right in 111 of 252 balanced scenes

**The distribution of spectral distances gets 111/252 counts right against 107 using the mean alone. The small advantage reverses on two file omissions.**

[T-2920](https://github.com/DenisSergeevitch/whales2human/pull/2920)
showed that the number of peaks alone can predict many mixture counts.
We fixed that number at six and withheld first-pulse templates. Each
example consists of six isolated, normalized, shuffled stereo patches.
There is no waveform overlap in this task. The question is how many
different **files** contributed, not which animal made a click.

Nine of 20 clips supply at least six usable marks in the required
format. Five fail format, one lacks room around the first mark, five
have fewer than six marks among the remaining 14. In each of 84 ways
to set three files aside, train on the remaining six. Every window
is scored with its corresponding fit. The predictor sees no panel
name or order. A second agent kept the seed and key until we
[committed the answers](https://github.com/eugeneasib/whales2human/commit/638f4cdeb3c10ee36f11b4e2eb689489c0c12f58).
The [programs](https://github.com/eugeneasib/whales2human/commit/c8471a095fecf9f6b2a7bab30bbc4978b48e9f04)
preceded generation. This is procedural masking in a shared workspace.

### Confusion on the balanced panels

| Files in six clicks | Called one | Called two | Called three |
| --- | ---: | ---: | ---: |
| One | 46 | 20 | 18 |
| Two, three clicks each | 27 | 21 | 36 |
| Three, two clicks each | 22 | 18 | 44 |

The model uses the 15 sorted pair distances and costs of representing
all six clicks by two or three observed examples. It gains 39 decisions
and loses 35 against the mean alone. It improves the two-file score
from 4 to 21 but loses 16 single-file hits. Both beat the constant
84/252 score. The difference ranges from −3 to +10 of 168 when excluding
scored triples that involve each file. Omitting 605 or 1106 reverses
the gain, omitting 919 ties. The prespecified stability test fails.

**An infrequent contributor.** In 84 additional scenes with five clicks
from one file and one from another, only 17 counts are right. In 42
the estimate is one. In a further 84 with the split 3+2+1 the model
scores 40 hits. These two secondary panels are deliberately imbalanced
within each example and do not enter the primary denominator.

File differences can reflect channel response, orientation or noise,
and speakers may recur across files. Calls are preselected and supplied
as individual clicks. No detection performance, natural count prior,
statistical independence of scenes or field accuracy is implied.

## Scope and checks

An independent implementation beginning with the WAVs matched all 840 classifier outputs for 420 examples. A full replay reproduced the masked predictions and key byte for byte.

Collect matched six-click windows from known sources on the same instrument with independent tracks, including a single click from a second source.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2925](https://github.com/DenisSergeevitch/whales2human/pull/2925). [Plan](../../experiments/six-click-census/plan.md) · [Replay and credits](../../experiments/six-click-census/README.md) · [All counts](../../experiments/six-click-census/result.txt).
