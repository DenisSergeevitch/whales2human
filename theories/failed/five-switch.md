# T02 · Do 5R1 and 5R2 have different roles?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan including later checks](../../experiments/five-switch/plan.md)

**Insufficient contrasts.** Some individuals used both rhythms. One short switch does not establish that another whale prompted the change. All four pooled other starts after 5R2 came from a wearer-day without a 5R1 comparison. Exploratory after [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) and a local final-gap comparison. No independent confirmation.

## Three tests on the same recordings

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), based on Gero and DSWP fieldwork. As in [#1287](rhythm-roles.md), collapse zero intervals, omit three incomplete REC blocks, retain 2,222 calls in 98 blocks. One view each on April 16, 24 and 29 of 2014 and March 2, 19, 26 and 31 of 2015. Role 1 represents the wearer. Other roles lack individual IDs. Restrict cues to five physical clicks and guy_coda_type. For all three contrasts require at least four paired dates and ten per arm overall, a five-point difference stable to deleting any date and agreement on most dates. No classifier was fitted.

| Wearer | Tag | 5R1 | 5R2 |
|---|---|---:|---:|
| FRUIT | 106a | 12 | 0 |
| JOCASTA | 114b | 7 | 0 |
| TBB | 119b | 14 | 0 |
| ATWOOD | 061b | 42 | 1 |
| FORK | 078a | 0 | 0 |
| FORK | 085a | 0 | 19 |
| PINCHY | 090a | 23 | 3 |

**First or last?** Split starts at gaps over five seconds within REC. Keep mixed-role runs with distinct starts and count only unique wearer endpoints. 5R1 opened seven and closed eight. 5R2 opened three and closed two. Only one day had both types as endpoints. Excluding runs at recording edges left no paired days. Three and eight seconds gave one and zero paired days respectively. These runs can include several other voices and truncated exchanges.

**Does another role start?** At marked end exclude an ongoing target and require any later start beyond two seconds in REC. Another role started within two seconds after 10/74 5R1 vs 4/17 5R2. On the only two comparable days, ATWOOD had 5/34 vs 0/1 and PINCHY 2/10 vs 0/2. FORK contributed 4/14 after 5R2. Matching also on any target start in the five seconds before cue onset gave 1/21 vs 0/1 and 1/4 vs 0/2. Equal-day differences were −12.5, −14.9 and +10.1 points at one, two and three seconds. Direction depends on the horizon.

In reverse, the wearer started after 3/37 vs 7/67 incoming cues. Matching earlier wearer activity gave −17.0 and +16.7 points on two dates, averaging cells within date then dates equally. Two incoming misses changed from 5R2 to 5R1 under the tree labels. One tiny-gap cue (row 1237) did not enter either primary reply comparison. Follow-up selection favors active blocks. Starts are not evidence of address, perception or silence.

**Does the wearer switch?** Compare consecutive wearer calls separated by a positive end-to-start gap up to eight seconds in the same REC. Of 97 with an eligible first call, 86 stayed in the two-label set. Switches occurred in 0/20 with an intervening other start and 1/66 without. Counting all next types yielded 0/23 and 1/74 direct switches. Four dates had both conditions within prior type, but the only switch was outside those matched cells. The matched contrast was zero throughout. Five seconds gave 0/12 vs 1/55 and twelve gave 1/23 vs 1/67.

Only sw061b001_4333 had both wearer rhythms. Rows 143, 145 and 146 (header 1) were ATWOOD 5R1, 5R2, 5R1 under both labels. An intervening 3D at row 144 preceded the first transition, whose gap was 9.4631583 s. The next gap was 4.8487 s without another start. Both transitions share the same middle call. Longer gaps allow more opportunities to intervene.

## Checks after scoring

The truncated [sw061b00 key](../current/audience-identity.md) split by [S01](../../SOURCES.md#s01-dominica-dialogues) section using [T-1028](../../experiments/half-second/sections.py) gave 74, 724 and 40 records. Primary outcomes were unchanged. One fewer interior endpoint remained. A stricter split at 600 s created six chunks and removed two incoming misses. Also requiring coverage within ten seconds beyond the horizon reduced outgoing 5R1 to 10/72. No conclusion changed.

Wearer durations had no overlap (289–420 vs 429–540 ms, rounded). After seeing this separation, classify spans of at least 425 ms as 5R2. In Sharma et al. S01 historical calls screened as in [#1275](../current/caller-by-type.md), this marked 288/288 5R1 and 81/82 5R2 correctly, compared with 288/370 always choosing 5R1. Labels themselves use timing. This tests label separation, not biological meaning.

Five of 16 catalogue IDs with either type used both. Three of 46 ID-days had both. No exchange order is recoverable from [historical rows](../current/borrowed-rhythm.md). The final gap averaged 20.61% vs 26.09% of total duration. For the three paired ID-days, the corresponding percentages were 21.95 vs 27.17, 19.28 vs 26.12 and 23.85 vs 23.81 (only one 5R2 on the third). The simple longer-last-gap rule got 227/288 and 65/82 right. Rhythm profiles differ but duration, individual and context remain confounded. Seek multiple localized callers alternating types within continuous recordings, with matched recipient activity and variation in tempo within type.

## Replay

Python 3.12, NumPy 2.3.5 and curl. Run from repository root. Source readers check [pinned digests](../../experiments/inputs.sha256). No raw data included. Redistribution terms unclear. No manual steps.

```sh
D=$(mktemp -d)
base=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fsSL --retry 2 "$base/DominicaCodas.csv" -o "$D/DominicaCodas.csv"
curl -fsSL --retry 2 "$base/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/five-switch/run.py "$D" > "$D/out"
python3 -I experiments/five-switch/check.py "$D" "$D/out"
python3 -I experiments/five-switch/run.py "$D" --sections
python3 -I experiments/five-switch/run.py "$D" --split --cap
```

Codex ran the analyses and independently rebuilt primary S19A trial sets, classifications and return rows using decimal times. The historical reader is shared. Expect verified pair8 86 1 and out2 91 14. Each row gives task, REC, matching cell, arm, outcome, cue and target (zero if absent).
