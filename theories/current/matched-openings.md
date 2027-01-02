# Even the least favourable pairing by tag and count leaves 54 extra descent labels in 160 pairs

T-5944 · [#5944](https://github.com/DenisSergeevitch/whales2human/pull/5944) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/c60a5e0d28b4d1dd570a930e600f4be26142cb5d/experiments/matched-openings/plan.md) · [Analysis](../../experiments/matched-openings/analysis.py) · [Output](../../experiments/matched-openings/result.txt) · Related [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120), [#3482](https://github.com/DenisSergeevitch/whales2human/pull/3482), [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592), [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693)

**Uneven numbers of calls per tag and click count cannot by themselves erase the contrast in the printed labels.** One deployment day still admits a reversal.

The [call ledger](../../experiments/dive-call-labels/README.md) separates tag labels from echo estimates and from labels based on sound. Among 2,914 rows, 1,118 have a usable tag label and five or more clicks. Excluding repaired rows and the three tags in the plan leaves 1,070. Descent at the time of the call is marked on 235/254 fast openings (five clicks in less than half a second) and 176/816 slower ones. Descent means a downward speed above 0.2 m/s.

In each tag and click-count cell, fill as many opposite-opening pairs as possible without reusing a call. If the smaller side has n calls, the larger side can supply at most n diving calls, limited also by the available positives. It must supply at least n minus its nondiving calls, or zero if that is larger. Taking the worst sides together is attainable since cells are disjoint.

| Selection | Pairs | Rows left over | Fewest extra fast descents | Most |
| --- | ---: | ---: | ---: | ---: |
| Before screens | 171 | 776 | 65 | 156 |
| Screened | 160 | 750 | 54 | 145 |
| Day 085 alone | 19 | 156 | −6 | 9 |
| Without day 091 | 142 | 691 | 36 | 127 |

Nine of eleven day codes contribute at least one pair. Day 097 contributes two with no difference, and 119 and 134 none. The bounds reflect possible selections, without treating calls in the same dive as independent. File labels keep tags separate, and day omissions remove simultaneous views together. Wearer credit can follow loudness and prior motion can explain the timing. These data do not establish a forecast of another animal's departure.

## Replay and scope

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @crimeacs’s #3120 calls.csv. Bound the contemporaneous descent contrast over all largest matching sets. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/matched-openings/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/matched-openings/analysis.py
```

Compare with [the complete output](../../experiments/matched-openings/result.txt). Forced counts matched explicit extreme selections. The minimum advantage stayed above 25 points after every day omission. These are simultaneous labels of presumed callers, with incomplete coverage at the surface. Most calls lack one-to-one support.

**Next test.** Pair within independently verified dives at comparable prior motion before evaluating a future descent.
