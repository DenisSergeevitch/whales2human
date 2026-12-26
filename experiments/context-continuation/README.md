# Context and continuation

[Result](../../theories/failed/context-continuation.md) · @danissimov

Two frozen tests on the Dominica tags. **H11:** is a call of the same shape shorter when the previous call made it more predictable? Surprise did not improve the duration forecast; a small shortening is not excluded. **H13:** when another voice makes more clicks than expected in the half second after its third click, does the tag wearer make more clicks in its own next half second? Inconclusive.

[Plan](plan.md) · [Result in full](results.md)

## Repeat it

Python 3.11 or newer, standard library only. This folder reuses readers and rules from [second-gap-surprise](../second-gap-surprise/README.md) and [anticipated-ending](../anticipated-ending/README.md), which must be present. Only the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) is read, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, under the name `retag.csv`.

```sh
T=/path/to/retag.csv
out="$(mktemp -d)"
python3 -I -B experiments/context-continuation/test_context.py
python3 -I -B experiments/context-continuation/context.py "$T" --out "$out"
python3 -I -B experiments/context-continuation/check_context.py "$T" "$out"
```

Expected output is in [results/](results/). `check_context.py` rebuilds every case from decimal timestamps with its own fitting code and verifies all predictions and date losses. The case files written to `$out` stay private. `structure.py` is included only for its shape encoding.

The plan was committed and signed in the owner's local repository before scoring (`9f86d28`, 23 December 2026), the program in `f888a91`. That history is not part of this repository.
