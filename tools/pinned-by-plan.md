# Plan: which programs would a change to a shared file stop?

@lebedevilya with an AI agent · 2027-01-02 · written before the tool and before its test on history

## Question

Many programs here run only if a file from another folder has one SHA-256. When that file changes, they stop. This was repaired after the fact in [#4047](https://github.com/DenisSergeevitch/whales2human/pull/4047), [#4507](https://github.com/DenisSergeevitch/whales2human/pull/4507), [#5469](https://github.com/DenisSergeevitch/whales2human/pull/5469) and [#5581](https://github.com/DenisSergeevitch/whales2human/pull/5581). Can the person who changes the file see the list of these programs before the merge?

## Rule

- **Changed files.** With `--base REF`: the files that differ between the merge base of REF and HEAD, and the head. The head is the working tree, or the commit given with `--head`. A new file has no earlier version and is passed over. Paths given as arguments narrow this. Paths without `--base` are compared with HEAD, and an unchanged one is listed as "if it changes".
- **Digest.** The SHA-256 of the bytes of the file at the base, and its git blob id (some programs pin that).
- **Holder.** A text file at the head that contains one of the two as a whole string. Found with `git grep -F`. Pages (`.md`) are not holders.
- **Program.** A holder that ends in `.py`, `.sh`, `.mjs`, `.js`, `.r`, `.R`, `.jl` or `.ipynb`.
- **List.** Another holder that ends in `.sha256`, is named `SHA256SUMS`, or whose file name stands in a program of its own folder. The output names those programs. Any further holder is only counted.
- **Which folders.** Holders in the folder of the changed file are only counted. `tools/` and `experiments/` itself are shared folders, so their holders are listed.
- **Safe.** A SHA-256 holder is marked safe if it (for a list: a program that names it) mentions `as_published` and the digest is in `PUBLISHED` of [as_published.py](as_published.py) at the head. With the mention and without the row it is marked as needing the row.
- The tool only lists. It ends with status 0, reads the repository alone and writes nothing in it.

## How it will be tested

1. Made-up files in a temporary git repository: a program and a list that pin a shared file, a safe one, an unchanged file, a deleted file.
2. History. For each of the four repairs: take every shared file whose digest a repaired program pinned and no longer found. Find the first merge on main that moved the file away from that digest. Run the command with `--base` its first parent and `--head` the merge. The repaired programs are the `.py` files that the repair changed, without tests and `as_published.py`. Report how many of them are named, at the program or through a list, which are missed and why, and how many named programs the repair did not change. Those are not run, so they are not called false alarms without reading them.

The test is not blind. The rule was written after reading the descriptions of the four repairs, and after a quick scan that found about 1,950 programs pinning a file from another folder.

## What would make it fail

Naming less than most of the repaired programs, or naming so many others that the list cannot be used. Known in advance: it will miss shortened digests, digests built or computed while a program runs, and programs that only import a program which pins.

## Note of 2027-01-02, after a first run of the history test (post hoc)

The first run showed a gap in the rule and one in the test. Both changes were made after seeing which programs were missed, so the counts are reported under the rule above and with this change.

- **Rule.** A page (`.md`) is a list if one of its lines begins with the digest and two spaces, and its name stands in a program of its folder. Some studies keep their checksums as such rows in `plan.md` and read them from there.
- **Test.** The shared files are those that the four repairs say had grown: `tools/known-faults.csv`, `tools/s06.py`, `experiments/inputs.sha256`, `experiments/whale-minutes/days.csv` and `recorders.csv`, `experiments/adeon/lander.py`. A version is known by its SHA-256 or its git blob id. A breaking merge is a first-parent commit of main, up to the merge of the last repair, that moves one of these files away from a version which a repaired program, or a `.sha256`, `.txt` or `.tsv` file, or a `.md` file with such rows, of its folder that it names, held before the repair and which the file no longer had then. A repaired program is a `.py` file that a repair changed, without tests, `as_published.py` and `run_checks.py` (it registers a test). It was **on main** if at a breaking merge it, or such a list, already held that version in the first parent. It **came later** if it holds such a version but only arrived after the file had moved. The rest hold no digest of these files and pin a program that the repair changed.

## Note of 2027-01-02, after a separate review of the table (post hoc)

- **A condition that the text above does not state.** `pinned_by_history.py` also took a merge only if the program or its list already held the version at the merge's first parent. By the text, merges that moved a file before the program arrived qualify too. The named counts of repaired programs are the same both ways. The count of other named programs is not: both are now reported, and the column `merge_held_at_the_time` of the table separates them.
- **Rule.** A `README.md` is no longer a list, and a `results.json` is not counted where a program of its folder holds the digest itself. Both are changes to cut false alarms, made after the results.
- **Test.** The second program, `check_pinned_by.py`, is removed. A separate reviewing agent recounted the first table with its own program.

## Note of 2027-01-02, after a review by @sergey-nechaev on the pull request

- **Files that git cannot read.** The command took a changed file that git could not read for a new one and passed over it. It now stops and names the file. While repairing this we found the same for a file that may hold a digest, which `git grep` passes over. The command stops there too.
- **"Writes nothing in it".** With `--base` alone, `git diff` could renew the time stamps in `.git/index`. This is switched off. Git then also names files of which only the time stamp changed, so a file with the same bytes as at the base is now left out.
- Three tests cover this. The rule and the history table are unchanged.

## Note of 2027-01-02, after the review by @DenisSergeevitch

- **Outcome of the test above.** "What would make it fail" names less than most of the repaired programs. By the planned rule the command names 17 of 49, with the rule added after the first run 24 of 49. Both are below half, so the test failed. The counts 17 of 24 and 24 of 24 are a narrower check, on programs already on main with the old checksum, chosen after the results.
- **"Writes nothing in it".** In a partial clone Git could fetch missing files and write them into the repository. All Git calls of both programs now run with `GIT_NO_LAZY_FETCH=1`, as in [as_published.py](as_published.py), and a file that is needed and missing stops the run. A test checks this on a partial clone.
