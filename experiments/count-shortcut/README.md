# T-2920 · Can the number of peaks alone beat counting the fitted voices?

[Result](../../theories/failed/count-shortcut.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. Download the [fixed predictions](https://github.com/eugeneasib/whales2human/blob/868a8824eb4ba0f5959a0738be966b65819bce5b/experiments/blind-replica-test/predictions.json) as INPUT/predictions.json.
[design.csv](design.csv) lists only the simulated panel and component IDs.
To regenerate it, follow the [T-2912 replay](https://github.com/eugeneasib/whales2human/blob/dbe46dd2b4b5ddbab386335a1138408e6e5be996/experiments/blind-replica-test/README.md) through make.py, then use the optional final command. Both JSON inputs are digest checked when used.

```sh
D=experiments/count-shortcut
python3 -I "$D/check.py" INPUT/predictions.json
python3 -I "$D/check.py" design OUT/key.json | cmp - "$D/design.csv"
```

Expect 144 versus 149 and 174 rank points on 243 comparisons. No new mixing, identification or manual labelling is needed for the first command.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · Dominica Sperm Whale Project audio, Paradise et al. (2025) WhAM, CC BY 4.0. Teagan Smith (2026) supplied the automatic marks at eea375246e03cf7600a56a844d79ef5371f15281. The repository licence covers code. No separate rights to redistribute the marks assumed. No raw input redistributed.
