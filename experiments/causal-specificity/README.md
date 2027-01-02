# T-4529 · Causal experimentation

2026-12-27 · @hey-dmitri with OpenAI Codex. Exploratory reuse; no discovery or progress change.

Historical Chile conspecific coda playback: Rendell & Whitehead (2005), DOI 10.1111/j.1748-7692.2005.tb01230.x, Rendell 2003 open thesis Table 5.1, and repository T-475 aggregate recount. 66 bouts, 4 groups, 5 days; post-onset stop 10/31 (32.26%) vs pretreatment 8/32 (25.00%), unadjusted +7.26 points, overlapping bouts nonindependent. No individual trial table newly obtained; no causal content claim. In a hypothetical conservative future group-level exact paired sign test, four groups cannot reach one-sided .05 (min p=.0625). At true directional probability .8 for each of two preregistered content-specific contrasts, a minimum 23 independent groups gives conservative joint power >=80%; .7 requires 53, .9 requires 11, .6 >200. Exact sensitivity, not a field-study recommendation or biological power estimate. No contact/playback undertaken.

## Sources and replay
Rendell & Whitehead (2005), [doi:10.1111/j.1748-7692.2005.tb01230.x](https://doi.org/10.1111/j.1748-7692.2005.tb01230.x); Rendell (2003) thesis, Table 5.1; [T-475](https://github.com/DenisSergeevitch/whales2human/pull/475), project published aggregate recount. Original article/table not redistributed.

Inputs: No raw input; the published aggregate counts are constants.. Historical project summary [discoveries/published.md](https://github.com/DenisSergeevitch/whales2human/blob/5be377c45d0599daf8bc54cd611a02b191f9782a/discoveries/published.md). Original source terms apply; no source rows distributed. SHA-256 verified by the scorer for tabular data.

Python 3 + NumPy; put the exact inputs into an external folder D. Run from this directory:

```sh
python3 score.py "$D" > "$D/result.json"
python3 check.py "$D" "$D/result.json"
```

See [plan](plan.md), [results](result.json), and [independent check](check.json). The method check is computational, not biological replication. The original combined companion scripts were split by scientific question for publication without changing the model or gate.
