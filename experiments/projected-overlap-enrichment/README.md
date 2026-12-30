# T-4530 · Received peaks in the final second before projected overlap

2026-12-29 · @SeiOkami with OpenAI Codex · [#4669](https://github.com/DenisSergeevitch/whales2human/pull/4669).

The final-second overlap contrast was smaller than the earlier contrast in both camera groups at both peak spacings. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/616cc75421aa68b903c2fad90839a526aa156e8b/experiments/projected-overlap-enrichment/plan.md) required a positive final-second difference and a positive change from the preceding two seconds in each group. [#4530](https://github.com/DenisSergeevitch/whales2human/pull/4530) had compared the pooled three-second count.

Of 35 anchors, 29 had definite overlap and prior-motion labels (26 overlap, three nonoverlap). Nine had no opposite-label match. Dominica contributed 16 pairs from 16 overlap anchors and two nonoverlap anchors. Mauritius contributed one pair from one anchor of each class.

Each rate difference is overlap minus nonoverlap in peaks per second, with prior-motion labels matched. The contrast subtracts the earlier difference from the final difference.

| Camera | Minimum peak spacing | Pairs | Earlier 2 s difference | Final 1 s difference | Final minus earlier | Positive / tied / negative pair contrasts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 25 ms | 16 | +1.1875 | +0.9375 | −0.25 | 9 / 1 / 6 |
| Mauritius | 25 ms | 1 | −4.5 | −9.0 | −4.5 | 0 / 0 / 1 |
| Dominica | 80 ms | 16 | +0.3125 | 0 | −0.3125 | 7 / 1 / 8 |
| Mauritius | 80 ms | 1 | −2.0 | −5.0 | −3.0 | 0 / 0 / 1 |

The equal-camera contrast was −2.375 peaks/s at 25 ms and −1.65625 at 80 ms. Removing either Dominica control kept both camera groups and left the 25 ms contrast between −3.15625 and −1.59375 and the 80 ms contrast between −2.3125 and −1.0. Removing the sole Mauritius control erased support there. The one Mauritius pair contributes half the equal-camera mean.

The two reused, selected camera groups leave population effects unresolved. A positive rate difference in Dominica already existed in the earlier two seconds at 25 ms. The images supply overlap at the anchor, with onset and physical contact unverified. The peaks supply camera-recorder detections with unknown emitters and recipients. Test a fixed sampling clock in at least eight independent encounters with silent visual ratings of overlap onset, calibrated geometry and synchronized source-separated audio.

## Sources and replay

The input is the [public derived anchor table](https://github.com/DenisSergeevitch/whales2human/blob/5be377c45d0599daf8bc54cd611a02b191f9782a/experiments/turn-window/anchors.csv) from [T-3401](../turn-window/README.md), with SHA-256 verified against the [plan](plan.md). Dominica comes from Juan-Carlos Martinez's upload. Mauritius comes from Berkenbaum and colleagues' S130 acquisition, with field and video credits to Longitude 181, Un Océan De Vie and Label Bleu Productions. Both camera groups were used by #3401 and #4530. Source media terms remain unverified and only derived counts and ratings were read. [S3401D](../../SOURCES.md#s3401d-dominica-surface-video) · [S130](../../SOURCES.md#s130-mauritius-sparring).

From the repository root with Python 3.10+ and Git, run:

```sh
python -I experiments/projected-overlap-enrichment/score.py
python -I experiments/projected-overlap-enrichment/check.py
```

The scorer prints [result.json](result.json). The independent calculation uses stratum totals and enrichment frequencies to verify rates, sign counts and deletion sensitivity. It reports `Independent stratum recount matches all published contrasts and control deletions.` There are no manual steps or downloads in a clone with the pinned object.
