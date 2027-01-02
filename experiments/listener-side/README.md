# The listener's side of W02

Does a tagged caller's fast opening tell a tagged companion more about the caller's next 20 minutes than the companion's own movement does? [Result: not shown](../../theories/failed/listener-side.md) · [plan, committed before the score](plan.md) · @omgovich · [#5610](https://github.com/DenisSergeevitch/whales2human/pull/5610)

| File | What it does |
| --- | --- |
| [score.py](score.py) | The planned score and the planned attempts to break it. `--coverage` counts predictors, `--power` and `--power-four` invent outcomes, none of them reads a real one |
| [after.py](after.py) | Looks made after the score. They change no verdict |
| [planted.py](planted.py) | How often the rule passes if the openings told something, on the real dives. Its scenes keep an odds ratio, not the shares gone. Made after the score, in place of `--power`, whose invented outcomes contradict each other |
| [recount.py](recount.py) | A second program, written from the plan alone before its writer saw `score.py` or a result. Two things were added after that blind run: the weights in the standardisation, and the comparison case by case |
| [results/](results/) | Printed output, and [one row for each case](results/cases.csv): row of S19A, caller, companion, fast, gone, bits of the state alone. No data of the sources is copied |

## Replay

You need `S19A/dswp-2014-2016-retagged-maor-2025.csv` and 17 files of S06 in a folder `D`, as named with their checksums in [inputs.sha256](../inputs.sha256): `S06/sw14_{106a,106b,114a,114b,119a,119b}prh10.mat` and `S06/sw15_{061b,061c,078a,078b,078c,090a,090b,091a,091b,100a,100b}prh10.mat`. [SOURCES.md](../../SOURCES.md) tells where they come from (S19A, S06). Python 3.11 or later, NumPy and SciPy (run with 2.6.0 and 1.18.1). From the root of the repository:

```sh
python -I experiments/listener-side/score.py D --coverage
python -I experiments/listener-side/score.py D --power
for n in 0 1 2 3 4 5; do python -I experiments/listener-side/score.py D --power-four $n & done; wait
python -I experiments/listener-side/score.py D --out experiments/listener-side/results
python -I experiments/listener-side/after.py D
python -I experiments/listener-side/planted.py D
python -I experiments/listener-side/recount.py . D experiments/listener-side/results/cases.csv
```

Expect 818 cases on 7 dates, a mean gain of +0.3370 bits, p .0703 over whole dates and `VERDICT: not shown`. The recount should agree on 818 of 818 cases. `--power` reports three of the four requirements and takes about a minute. `--power-four` adds the rotated flags, one scene for each process, about a minute each. The score takes under a minute, the rest seconds. `planted.py` takes two to three minutes. No manual step.
