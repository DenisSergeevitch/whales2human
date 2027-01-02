# The two returns occurred in the same coda

T-3828 ([#3828](https://github.com/DenisSergeevitch/whales2human/pull/3828)), 27 December 2026. @antonakulov with OpenAI Codex. [Frozen plan](plan.md), commit `0852afbb91ac8576ad93e8af52e0c48d112abc9a`. [Failed prediction](../../theories/failed/ipi-stereo-return.md).

**The proposed way to recognize a halved pulse interval failed on this recording.** Among 37 short-interval clicks in 12 eligible codas, two showed a different delay between the microphones at one reported interval and the original delay again at twice that interval. Both were in a single coda with four opportunities. The rule required a strict majority. **Zero of 12 codas passed**, the same as when the intermediate search was moved 0.40 ms in either direction. Do not use this rule to double a reported interval or assign a caller.

## What the microphone pair can check

[T-748, @egbred](../../theories/current/audio-ipi.md) found apparent half readings among 5 of 26 decided large disagreements for non-wearer labels on this tag. Suppose a second path inserts a peak between two pulses. If that path reaches the two microphones at a different relative delay, the measured delay could change at the short interval and return at twice it. The alternative of three peaks with similar delays predicts no such excursion. This comparison starts with **each click's listed interval**, independently of the earlier visual adjudication. It does not re-score the 26 cases or estimate the table error rate.

For an isolated mark take the strongest nearby joint peak A. Look forward one and two spacings to B and C. Require B to differ from A by more than 4 microseconds and C to agree within 2. A coda needs at least two such returns of the same sign on more than half of all usable A peaks. Failed B or C measurements remain in the denominator. The cutoffs come from [T-914](../../theories/current/stereo-caller-label.md), which applied them across codas. Here the windows are much shorter. The strongest peak need not be the first arrival.

## The decisive comparison

| Search | Eligible codas | Clicks with all three delays / anchors | Codas with at least two complete triples | Individual returns / anchors | Codas passing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reported 1.00–1.69 ms | 12 | 24/37 | 7 | 2/37 | 0/12 |
| B sought 0.40 ms earlier | 12 | 13/37 | 4 | 3/37 | 0/12 |
| B sought 0.40 ms later | 12 | 18/37 | 5 | 3/37 | 0/12 |
| Exact copies, same delay | 12 | 37/37 | 12 | 0/37 | 0/12 |
| Exact copies, B right channel delayed one frame | 12 | 37/37 | 12 | 37/37 | 12/12 |
| Reported 2.73–3.50 ms, descriptive | 37 | 99/124 | 29 | 0/124 | 0/37 |

The support gates passed. There were 12 eligible codas across five recording chunks, seven had at least two complete triples, and both planted controls met their limits. The recurrence prediction required witnesses in two chunks, at least one with a strong intermediate peak, and a lead over every control timing and the reverse pattern. None of these conditions held. The planted copies reuse A on the actual pre-click background. They check a one-frame change (8.33 microseconds) on nearly identical shapes. They cannot calibrate recovery on a distorted echo, near the cutoff or at lower signal levels.

Of the 24 complete short triples, six kept B and C within 2 microseconds of A, one showed the reverse (only C departed by more than 4), two returned and 15 fit none of these patterns. In all 13 unresolved triples at least one later cut failed the correlation floor, seven at both, two at B only and four at C only. The ordinary panel gave 72 near, 27 other and 25 unresolved. It samples a later C, a different mix of chunks and partly overlapping codas (line 99 is in both panels). It is a descriptive comparison only.

### The closest case

S19A line 170 (header 1), S07 clip 1386, chunk 7071. Only marks 5 and 6 gave the pattern. The entries below are calculated changes in stereo delay relative to A. Precision is for replay, not a physical error bound.

| Mark | B minus A, microseconds | C minus A, microseconds | B at least as strong as C |
| --- | ---: | ---: | --- |
| 5 | +15.438 | −0.028 | No |
| 6 | +12.404 | +0.375 | Yes |

On marks 1 and 4 neither later delay cleared the correlation check. Thus 2/4 fell short of the required three, and only 1/4 survived the strength condition. Both shifted searches were unresolved on marks 5 and 6. All six individual returns in the two shifted searches occurred elsewhere, in chunk 7223. The reverse example is line 189, mark 2. The two observed returns remain candidates for examining the paths. There is no independent evidence of who or what made the middle peak.

### Dependence on the recording

| REC suffix | Short codas | Anchors | Complete triples | Returns | Ordinary codas | Ordinary anchors | Ordinary complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 124 | 2 | 5 | 0 | 0 | 13 | 42 | 33 |
| 513 | 0 | 0 | 0 | 0 | 8 | 26 | 24 |
| 629 | 1 | 2 | 2 | 0 | 1 | 2 | 0 |
| 3872 | 2 | 6 | 4 | 0 | 10 | 23 | 12 |
| 4333 | 0 | 0 | 0 | 0 | 1 | 3 | 3 |
| 4421 | 0 | 0 | 0 | 0 | 3 | 19 | 18 |
| 4461 | 0 | 0 | 0 | 0 | 1 | 9 | 9 |
| 6945 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7071 | 2 | 6 | 3 | 2 | 0 | 0 | 0 |
| 7223 | 5 | 18 | 15 | 0 | 0 | 0 | 0 |

Omitting the largest short chunk (7223) leaves 2/19 returns, 0/7 witness codas and only 3/7 with two complete triples. Omitting 7071 leaves 0/31 returns. Each chunk omission leaves 7–11 eligible codas and each single-coda omission leaves 11, always zero witnesses for the recorded, shifted-search and reverse rules. The original support gate need not hold after deletion. No encounter-level uncertainty interval is identifiable from one encounter.

## Accounting and scope

The 219 WAV files had 218 inferred joins with all lengths within tolerance. Clip 1390 was verified and never used as a target. Across 1,321 listed click slots, three incomplete rows removed 27 slots, the two [known incomplete annotations](../../theories/current/ending-sound.md) removed 41 and 107 other-label rows removed 762. Of 491 remaining slots, 214 fell outside the two spacing bands or lacked a usable spacing.

| Panel | Initial marks (rows) | Nearby mark | Low A correlation | Valid A | Single-anchor rows set aside | Scored anchors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Short | 82 (32) | 8 | 25 | 49 | 12 | 37 |
| Ordinary | 195 (59) | 28 | 33 | 134 | 10 | 124 |

No further losses to the edge, clipping, duplicate or anchor strength checks. The 12 single short anchors include one return, which cannot establish repetition. The two microphones share a clock. The [crop assignment](../../theories/current/caller-audio.md#which-public-audio-can-be-joined-to-labels) is inferred. Other possible errors include a wrong pulse selected near the cue, differently filtered arrivals on the two channels, a missed overlapping click and a path with too little angular separation. See the [join audit](../s07-join-audit/README.md) and the [start detection guide](../../theories/current/start-detection-guide.md). No missing mark indicates silence. The Focal flag selects a catalogue group only.

All views come from **one reused encounter**, sw061b off Dominica, 2 March 2015. The date includes earlier S01, S06 and S19A analyses. No transfer, confirmed caller, behavior or translation claim. The next discriminating observation is the same pulses on a separately positioned, synchronized receiver with a known direct arrival and a calibrated channel response. Without it the physical cause remains open. No rule changed after scoring.

## Reproduction

[WhAM S07](../../SOURCES.md#s07-wham-clips), Paradise et al. (2025), Dominica Sperm Whale Project field recordings, CC BY 4.0. [Retagged S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), no separate data license identified. See [versions and fault handling](plan.md#one-reused-group). The [manifest](../stereo-caller-label.sha256) pins all 220 files. Keep the data and case-level output private. No manual decisions or supplementary packages are required.

From the repository root, Python 3.11 or newer. Set D to an external data directory or an ignored directory as below. The first command using the [project downloader](../../tools/originals.md) can be skipped with a populated cache.

```sh
D=scratch/ipi-return-data
python3 -I tools/originals.py get "$D" '^experiments/stereo-caller-label[.]sha256:'
python3 -I experiments/ipi-stereo-return/analyze.py "$D" > "$D/analysis.json"
python3 -I experiments/ipi-stereo-return/recount.py "$D" > "$D/recount.json"
cmp "$D/analysis.json" "$D/recount.json"
```

Both programs also accept no arguments with the same layout in `.git/wave13`. [Analysis](analyze.py) uses the WAV reader, decimal timestamps, adjacent sorted marks and floating-point correlations. [Recount](recount.py) parses RIFF chunks, uses rational timestamps, checks all competitors, compares signed squared correlations as fractions and interpolates using high-precision decimals. Codex wrote and ran both separately. They share no code or computed input. This is an independent calculation by the same agent on the same observations.

On Python 3.12.13, 3.14.7 and 3.15.3 the full outputs matched byte for byte, 90,686 bytes with LF, SHA-256 `80f75ad725c254dbeb95d37b2a3a54c14b2608162c9262476b6ae01092fe8f57`. Both rejected a changed input. Expect decision `failed`.

The JSON includes the exclusion flow, totals, each REC, all deletions and every case. Omitted tally keys mean zero. A case contains line, mark, clip, REC, panel or null, status, then for valid anchors the delay in nanoseconds and a map of searches. Each search gives the B offset in frames, B delay or failure, C offset, C delay or failure, B strength at least C, and classification. Signs encode returns and `r+` or `r-` indicate reverse patterns. `fixed` and `shifted` are the two plant conditions. `early` and `late` move the search on real audio.
