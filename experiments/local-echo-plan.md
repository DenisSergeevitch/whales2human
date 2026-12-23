# Does a local-sounding opening predict the next wearer's rhythm?

@AlexVolkov31 with OpenAI Codex. Exploratory. Earlier work including
#358, #366, #487, #1026 and the archives were already seen. I inspected
schema, group sizes and feasibility before this plan. No scores from
this test yet. Freeze the rules below and recount independently.

At the fifth click of a nonwearer call A, forecast the first four gap
shares of the next marked wearer series B, conditional on an eligible
return. Hypothesis: B moves halfway from its previous pattern toward
A only if A sounds more like the local clan. Compare to always moving
halfway and always repeating B. Recent B rhythm or generic convergence
could account for apparent copying.

- Build two fixed reference vectors from S01 DominicaCodas (2005–12):
  use EC1 D, R, T, V and EC2 K, P. Their unit codes are absent from the
  later S19A recordings. Use all positive four-gap prefixes, divide by
  span, average by day within unit, equally across days and then units.
  Call A local if closer in squared distance to the deployment's clan
  than the other. EC1 on the seven development and six spent later dates,
  EC2 separately on sw103a per #358 and S28V. This is a context label.
- S19A one tag per date: 106a 114b 119a 061b 078a 085a 090a, then
  091b 097a 100b 115b 133b 134a, plus 103a. Stay within REC. Drop
  sections with unknown Focal flags. For every consecutive pair of
  wearer starts, select the first nonwearer onset after the preceding
  wearer call ends, within 30 s of its start and before the next B.
  No substitution if short. B must not already have started at click
  five. Require B to start 0.15–6 s later and all three positive
  four-gap prefixes. Reject disputed rows on any tag that day (same
  count, all gaps within 2 ms). Challenge by removing shared rows
  greedily in time order. Earlier B can predict multiple features but
  each target counts once. Report abstentions and row keys.
- Primary mean squared vector distance on EC1, equal date weights.
  Report development, later and EC2 separately, drop the largest date,
  and compare to moving halfway on *nonlocal* calls only. Support
  requires ≥30 EC1 trials, ≥4 dates and ≥5 calls per arm. A nonpositive
  gain against either main rival fails with support. A candidate needs
  ≥5% savings over both, positive gains on later EC1 dates and with
  disjoint rows and after largest-date deletion. Otherwise inconclusive.
  No hearing, physical identity, directed imitation or meaning inferred.

Run from the repository root with Python 3.12.

```sh
python3 -I experiments/local_echo.py "$D/S01/DominicaCodas.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
