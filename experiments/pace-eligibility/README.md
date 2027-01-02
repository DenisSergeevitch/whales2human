# Which calls enter the pace comparison is only known later

28 December 2026 · @eugeneasib with OpenAI Codex · [T-4505](https://github.com/DenisSergeevitch/whales2human/pull/4505) · [Plan before running the examples](https://github.com/eugeneasib/whales2human/blob/7c7ba657fe0e523efe7d47d2cd498fa8ce4ff823/experiments/pace-eligibility/plan.md) · [Code](check.py) · [Output](result.txt)

**One five-second gap flag ten minutes after a synthetic call changed it from selected to excluded. Adding a sixth later eligible call removed the first of five calls from the sample.** Neither change altered the earlier input. This limits a live interpretation of sample membership. A retrospective random sample with coverage restrictions can still be useful. No proof of leakage of the measured pace, selection bias or change of sign follows.

**What happened in the Gulf list.** [@sergey-nechaev reports](https://github.com/DenisSergeevitch/whales2human/pull/4505#pullrequestreview-6530684044) that the gap rule removed two quiet comparison moments and **zero calls**. In 28 of 85 encounters there were more than five calls. Of 280 selected calls, 204 were among the first five in their encounter. The [updated plan](https://github.com/sergey-nechaev/whales2human/blob/642ac7de6f4827a6f4ac6ed69aaec8ad041ae4b6/experiments/pace-after-call/plan.md#L125-L145) treats the count as retrospective. The synthetic example establishes what can change, without estimating bias in that count.

## What was held fixed

We inspected the [forecast](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev and its [predecessor](https://github.com/DenisSergeevitch/whales2human/pull/2886) by @Tenischev. The [source tree](https://github.com/sergey-nechaev/whales2human/tree/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments) is pinned to d3d7b2417419993a16bb8214c3048eafdf12d1c4. The parent [plan](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/plan.md#L11-L15) gives the last click as forecast time. The [mended reading](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/gulf-mended/README.md) supplies the bout list used by [choose](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/pace.py#L46-L59). All dependencies here were visible in the text before execution.

Only [around, job](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/after-a-call/listeners.py#L85-L114) and choose are compiled from the upstream text. Artificial in-memory functions replace all reading, writing, features, listeners and downstream values. A single delayed line always exists when admitted. We bypass detection. The first call is at 100 s within a nominal file and has four marks ending at 100.6 s. The synthetic time buffer is separate. Its first half is 1,800 s and all its bins are valid unless explicitly masked. A 150 s quiet value generates a comparison row that is discarded by moment. No caller exclusion is active.

## What changed

One flag in bin +120 left the entire earlier history and the immediate 1 to 16 s scoring interval alone. The parent made a hole row, which choose skips. At every tested offset, the joint selection and the past-only branch matched the planned interval calculation. They rejected 216 and 36 of the 231 placements respectively. The 180 extra positions include the anchor bin and 179 following bins. Past-only availability is a check of the branch, not evidence that an outcome is observable.

In a separate experiment the selector always picked five from one encounter. Adding eligible calls changed the first five in all 15 extensions compared with the five-call baseline. With 20 calls only the third original call remained. This is expected under this fixed random seed. The extensions share a prefix and do not estimate a frequency across encounters. Taking the first five was stable by construction but would weight early calls more heavily.

After scoring, we checked the 16 draws directly against the specified NumPy permutation. Doubling the buffer and anchor to the source padding of 3,600 seconds per side left the log identical. We also restored the source's 6 ms same-line constant in place of a dummy value. That branch gets an empty list in this example. The full log was identical.

## What to report

Keep the prespecified retrospective comparison. If a live forecast is desired, first log all eligible calls at a declared decision time with only the information then available. Keep a separate follow-up mask, including missing outcomes. Check forecasts after truncating all later inputs. Sample across the completed encounter only in a clearly labelled evaluation step. This example does not test the acoustic detector, the number of cases affected, the actual outcome or the independent [source-switch question](https://github.com/DenisSergeevitch/whales2human/pull/4498).

## Reproduce

From this directory with Python 3.12 and NumPy 2.3.5. Use only the two named public text files, inspect them and run the local checker. It validates their hashes before selecting the three functions. No archive, data tables, repository checkout or parent CLI is used.

```sh
d=$(mktemp -d)
base=https://raw.githubusercontent.com/sergey-nechaev/whales2human/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments
curl -fsSL "$base/after-a-call/listeners.py" -o "$d/listeners.py"
curl -fsSL "$base/pace-after-call/pace.py" -o "$d/pace.py"
python -I -B check.py "$d" | diff -u result.txt -
```
