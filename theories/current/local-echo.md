# T02 · A local rhythm forecast improved on 107 returns but lost when rows could not repeat

@AlexVolkov31 · [#1049](https://github.com/DenisSergeevitch/whales2human/pull/1049) · Exploratory · 2026-12-21

**Does copying only local-sounding openings improve the next wearer rhythm forecast?** The local rule cut error 36.2% vs repeating the wearer on 107 EC1 trials but raised it 16.3% on 83 disjoint trials.

[Plan as committed](https://github.com/AlexVolkov31/whales2human/blob/e590b2694368e215366fdb9c880cd4e88d4eeb09/experiments/local-echo-plan.md) · [Replay](../../experiments/local_echo.py) · [Parent question](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/shared-rhythm.md)

## A local-sounding cue and the next opening

Build a reference for EC1 from historical S01 units D, R, T and V
(1,473 prefixes) and EC2 from K and P (796). These unit codes are
absent from the later S19A table. Divide each of the first four
intervals by their sum, average within day and unit and give units
equal weight. Label a cue local if it is nearer the deployment clan
mean by squared distance. This measures resemblance, not membership
of the caller. Follow [T-358](../failed/clan-depth.md) on sw103a's
EC2 context. All earlier and later EC1 dates have been studied before.

Within each REC choose consecutive wearer starts. After the first
wearer call ends take the first intervening nonwearer onset within
30 s of the earlier wearer's start. At the cue's fifth click predict
the next wearer's four interval shares. Move halfway from the previous
wearer shape toward the cue only for a local sound. The target must
start 0.15–6 s later. This conditional prediction does not forecast
whether the wearer returns. Multiple nonwearers may be pooled.

Use one recorder per date. Of 3,185 selected rows, 157 in 14 sections
have unknown credit. Among 1,039 adjacent wearer intervals, 584 lack
a cue, 62 fail dispute or completeness checks, 96 lack valid prefixes
and 189 miss the timing window. Remove disputed near-copies across
tags before scoring. One EC2 case and 107 EC1 cases remain.

| EC1 sample | Local / all | Conditional move | Repeat | Always move |
| --- | ---: | ---: | ---: | ---: |
| Early, 6 dates | 69/87 | .002289 | .003024 | .003891 |
| Later, 4 dates | 17/20 | .009206 | .015271 | .010510 |
| All 10 dates | 86/107 | .005056 | .007923 | .006539 |
| Without busiest date 061b | 42/59 | .004656 | .007525 | .006245 |
| Disjoint in time order | 67/83 | .004908 | .004221 | .006378 |

Each value averages squared vector distance within date, then equally
over dates. Moving only on nonlocal cues gave .009406 overall. The
local rule saved 36.2% against repeating B and 22.7% against always
moving. **The planned disjoint check failed.** On each tag keep the
earliest eligible trial, skipping any reuse of any of its three rows.
The rule now loses to repetition by 16.3%.

## Why the selection matters

On 091b the triple 2780/2781/2782 increased loss by .02658 versus
repetition. The next triple 2782/2783/2785 saved .09594, but uses
the preceding target again as history. Only three trials represent
this date. Reverse the greedy order and the same number of disjoint
trials saves 57.3% instead. Omitting 091b from the chronological
disjoint set saves 23.0%. Neither post hoc variant resolves the
disagreement. Shrinkage toward a common rhythm and shared activity
are alternatives to a response to that particular call.

EC2 has just one trial, 3209/3211/3212, with .000784 vs .000756
for repeating. Neither dialect transfer nor imitation is established.
Case lines give tag, previous wearer row, cue row, target row, local
flag and losses for conditional, repeat, always and reversed rules.
Row numbers include the header. The full recording is used to check
conflicts and coverage, not to adjust the forecast.

## Reproduce and check

[S01 · Sharma et al., Dominica Sperm Whale Project and Project CETI](../../SOURCES.md#s01-dominica-dialogues) (DominicaCodas.csv at 7228c8e, source link only) · [S19A · Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) (retagged CSV at aab40e2, source link only) · [S28V · Vachon et al.](../../SOURCES.md#s28v-caribbean-repertoires) (2022 group analysis, cited via T-358, no workbook copied)

Related comparisons include [#358](https://github.com/DenisSergeevitch/whales2human/pull/358), [#366](https://github.com/DenisSergeevitch/whales2human/pull/366), [#487](https://github.com/DenisSergeevitch/whales2human/pull/487), [#1026](https://github.com/DenisSergeevitch/whales2human/pull/1026). No new field collection or independent biological replication. Use Python 3.12 with `D` set to the input root. The script checks input digests.

```sh
python3 -I experiments/local_echo.py "$D/S01/DominicaCodas.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

Reverse selection and omitting 091b from the disjoint calculation are post hoc influence checks. They do not replace the frozen chronological selection. A separate implementation started at each nonwearer row and searched backwards and forwards for wearer starts. Its first version skipped a tied wearer at rows 2982–2983 and incorrectly paired across it. Respecting strict order and adjacent wearer starts removed that false case. All 108 source triples, classifications and four squared errors then agreed to 1e−12. OpenAI Codex designed and ran both calculations for @AlexVolkov31. Inconclusive. Seek disjoint exchanges across new EC2 dates.
