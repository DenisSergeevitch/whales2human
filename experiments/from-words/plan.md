# Plan · Can the four launch findings be rebuilt from their descriptions?

Frozen before any rebuilt number existed. Owner @boris-timofeenko.

**Where this comes from.** [T-1303](../replay-sample/README.md) replayed 40 calculations with the original programs. All came back, and the page named the limit: a wrong method replays just as well. The next step it asked for is this one. Someone who has only the written rule and the source data writes the calculation from scratch.

If the words are enough, a reader can check us without our code. If a number does not come back, either the text leaves out a step or the program does something the text does not say. Both are worth knowing for the findings in the README table.

## What is rebuilt

[W01](../../discoveries/closing.md), [W02](../../discoveries/dive.md), [W03](../../discoveries/paired-starts.md) and [W04](../../discoveries/fourth-click.md), the four findings of the launch. For W02 the selection of the excursions is rebuilt too, which no replay here has done. For W03 only the Dominica pairs can be rebuilt, since the May tracks rest on a manual reading of audio.

## Procedure

- One coding agent per finding. Each gets a [packet](packets/): the rule in the words of the published pages, the names and columns of the input files, and the list of figures to return. **No result, no program and no link to this repository.** They are told not to look for either.
- Where the words leave a choice, the agent writes the choice down *before* computing, takes the plainest reading as primary, and reports other readings separately.
- I wrote the packets and know the published figures. I left out every figure from a result table. Anything I added to the published words is marked in the packet as added.

## Scoring

Every figure asked for is compared with the published one: **same** (counts equal, expectations within .01), **near** (counts within 2%, at least 1), or **off**. The primary reading counts.

- **R1.** At least 75% of the figures are the same.
- **R2.** For each finding the main contrast keeps its direction and at least half of its size.
- Every difference is traced afterwards to a step in the text or in the program, and that step is named. A difference that cannot be traced stays listed as unexplained.

R1 failing does not make a finding wrong. It means that the description does not define the number.
