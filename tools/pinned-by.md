# Which programs would my change to a shared file stop?

**`tools/pinned_by.py` lists them before the merge, but it failed the test in its plan, which asked it to name most of the programs that four past repairs changed. The planned rule names 17 of 49, and with one rule added afterwards 24 of 49. Both are less than half.**

The narrower check is on the 24 programs that were on main with the old checksum when the file changed. The planned rule names 17 of these 24, the later one all 24. That 24 is close to certain by construction: "on main" means that the checksum stood there, and that is what the command searches for. The other 25 could not be named, for the two reasons below the table.

@lebedevilya with an AI agent · [#5665](https://github.com/DenisSergeevitch/whales2human/pull/5665) · 2027-01-02 · [Plan](pinned-by-plan.md) · A tool. It says nothing about whales.

Many programs here run only if a file from another folder has one SHA-256. When that file grows they stop, and nothing tells the person who changed it. This was repaired afterwards in [#4047](https://github.com/DenisSergeevitch/whales2human/pull/4047), [#4507](https://github.com/DenisSergeevitch/whales2human/pull/4507), [#5469](https://github.com/DenisSergeevitch/whales2human/pull/5469) and, by @sergey-nechaev, [#5581](https://github.com/DenisSergeevitch/whales2human/pull/5581).

## Use it

```sh
python3 -I tools/pinned_by.py tools/coda-pairs.csv                            # who pins this file, before you change it
python3 -I tools/pinned_by.py --base origin/main                              # all files that your branch changed
python3 -I tools/pinned_by.py --base 7ebde6de1c^1 --head 7ebde6de1c           # a commit, without checking it out
```

The second command is the one to run before you ask for a merge. The third shows what merge [#3331](https://github.com/DenisSergeevitch/whales2human/pull/3331) would have been told. It lists and does not block. One file takes a few seconds; the changes of 300 merges took under half a minute. The output has one line for each study folder.

| Group in the output | What to do |
| --- | --- |
| `pin the old version` (`pin it` for an unchanged file) | Keep the file, or let the program [read the version it pinned](as_published.py), or tell its author |
| `as_published, needs a row in PUBLISHED` | Add the row to [as_published.py](as_published.py) |
| `safe (as_published)` | Nothing |
| `git blob id` | Look: a program that reads that blob from history is safe, one that reads the file is not |

Holders in the changed file's own study folder are only counted. `tools/` and `experiments/` itself are shared, so theirs are listed.

## How it was tested on history

For each repair, the command was run on the merges that had moved a shared file away from a checksum which a repaired program was using. Numbers are program files.

| Repair | Repaired | On main when the file changed | Named, rule as planned | Named, with pages as lists (post hoc) | Came to main after the change | Pin only a borrowed program |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| #4047 | 14 | 6 | 6 of 6 | 6 of 6 | 1 | 7 |
| #4507 | 2 | 1 | 1 of 1 | 1 of 1 | 1 | 0 |
| #5469 | 29 | 16 | 9 of 16 | 16 of 16 | 13 | 0 |
| #5581 | 4 | 1 | 1 of 1 | 1 of 1 | 2 | 1 |
| **All** | **49** | **24** | **17 of 24** | **24 of 24** | **17** | **8** |

- **The misses of the planned rule.** Seven programs keep their checksums as rows in `plan.md`. The rule had left all pages out. It was widened after the run showed this, as noted [below the plan](pinned-by-plan.md).
- **Came later (17).** Their pull requests were made before the file changed and merged after it, so they arrived already stopped. The command cannot warn about them: the branch that changes the file does not contain them, and their own branch does not change the file. Comparing their pins with the current main, or running them on the merged state, would show it. The command does not do either.
- **Borrowed program (8).** They pin a program that the repair then edited. None of the shared files stands in them.
- **Also named, narrow count: 7.** Programs that the repair concerned did not change, at merges where the repaired program or its list already held the old checksum. The plan did not state this condition. Three were repaired by another of these four. Of the other four, [splits.py](wearer-splits/splits.py) and [overlap.py](../experiments/listener-evidence-overlap/overlap.py) read the pinned files from git history and still ran on 2027-01-02, and [pacific.py](../experiments/coda-in-progress/pacific.py) reads a list with an old row that it does not use: three false alarms. The fourth, [may.py](../experiments/pulse-repair/may.py), checks `inputs.sha256` in the folder that it is given and would refuse today's. We read it and did not run it.
- **Also named, by the plan's text: 25.** Without that condition more merges count, mainly one that changed `days.csv` and `recorders.csv` of whale-minutes. Five of the 25 were repaired by another of the four and 20 by none. We did not check whether the 16 beyond the narrow count stop, so "three false alarms" speaks of the narrow count only.

The rows are in [pinned-by-history.csv](pinned-by-history.csv). A separate reviewing agent recounted the first table with its own program and matched it. The column `merge_held_at_the_time` and the two changes in the last note of the plan came after that.

## What this cannot show

- The test is not blind. The tool was written after reading the four repairs.
- In a partial clone the command stops at a file that is not there yet and names it. It does not fetch it, because it writes nothing in the repository (Git versions that do not know `GIT_NO_LAZY_FETCH` still would). Until two reviews on 2027-01-02, by @sergey-nechaev and @DenisSergeevitch, it could pass over such a file and say "No program" wrongly, or fetch it.
- A named program is not proven to stop. It holds the checksum, or reads a list that does. It may never compare it.
- It does not see shortened checksums, checksums that are built or computed while a program runs, files in binary or compressed form, or programs that only import one which pins.
- A list is found by its name in a program of the same folder. `README.md` is not read as a list, and a `results.json` beside a listed program is only counted. A list that is read from another folder is counted, not listed, unless it ends in `.sha256`.
- "Safe" means that the program mentions `as_published` and the helper has the row. It does not check that this pin goes through the helper.
- [affected.py](affected.md) answers another question: which studies an error in a dataset may have touched.

## Check from the repository root

```sh
python3 -I tools/test_pinned_by.py                                   # made-up repository
python3 -I tools/pinned_by_history.py > tools/pinned-by-history.csv  # the table above, some minutes
```

Python 3.11 or later and Git, standard library only. The second needs the full history of main. Their inputs are this repository alone: the repair merges `3044922522`, `1a2886cbdf`, `0f9f768026` and `92032b4bca` and the history before them. No dataset is read.
