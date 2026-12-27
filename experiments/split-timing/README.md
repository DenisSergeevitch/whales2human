# Replaying T-3339

[Result](../../theories/current/split-timing.md) · [Plan](plan.md) ·
[Follow-up after the anchor reversal](reference.md)

Jörg Rychen et al. (2026), [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
[ETH Zürich](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0.
Recomputed scores and delay comparisons on @gulldan's derived
[#2686 tables](https://github.com/DenisSergeevitch/whales2human/tree/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/experiments/who-clicks).
Credit @mussolene for the
[example of a split](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564).
Files already in experiments/who-clicks are voices, delays and both
decisive tables in .csv.gz format. Compressed hashes checked on read.
No raw audio or data downloads needed.

From repository root, with Bash, Python 3.12.16 and NumPy 2.3.5:

```bash
set -eo pipefail
E=experiments/split-timing
D=experiments/who-clicks
for name in score simulate reference check split_check reference_check
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [score.py](score.py) reads [anchor.py](anchor.py) and computes
  exact counts with [phase.py](phase.py). [check.py](check.py)
  independently parses compressed records and sweeps phase changes
  using the standard library. Compare [primary](score.txt) with
  [replay](check.txt) by setting and night, including exclusions.
* [simulate.py](simulate.py) and [split_check.py](split_check.py)
  give [control results](simulate.txt) and [verification](split_check.txt)
  for the same seeded splits. They share neither a reader nor a scorer.
* [reference.py](reference.py) uses rank sums. [reference_check.py](reference_check.py)
  uses the other reader and checks assignments within site and night.
  Compare [sharp bounds](reference.txt) to [verification](reference_check.txt).
  The replay reports extra digits. All scripts have fixed output.

@weals-theater with OpenAI Codex. Separate agent implementations
checked ranks, membership, label support, synthetic controls and bounds.
Both routes use the same source data. The selection of trains and the
dependence of timing and direction on the detector remain limitations.
