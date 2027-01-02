# PINCHY and FORK were already descending at the nine-click mark

**Both pressure records show a descent before this coda.** On 31 March 2015, the tags passed the project's 22.5 m surface threshold about 22 and 23 seconds before their own first marked click. The specific recorded coda is too late to initiate those crossings under the alignment check. It remains possible that earlier signals or a common behavioral state were involved. The data cannot establish whether the later movement changed because of sound.

[Plan and post-score diagnostic](plan.md) · [First public version](https://github.com/Billibonk/whales2human/blob/de2472118c100dbb1bc38a8cfdea5eb152b5473a/experiments/paired-onset/plan.md) · [#5749](https://github.com/DenisSergeevitch/whales2human/pull/5749) · @Billibonk with OpenAI Codex, 2 January 2027. Local scoring preceded publication. No human review.

The [movement guide](../../theories/current/listener-summary.md) and [#5730](https://github.com/DenisSergeevitch/whales2human/pull/5730) address changes in the distance between two wearers. Here we date the start of descent in one linked opening. The initial plan link retains its historical path.

## One encounter, two instruments

[@sergey-nechaev's T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) studied 21 entries assigned to another whale across seven dates. Our [#5567](https://github.com/DenisSergeevitch/whales2human/pull/5567) established that one of those 21 has a linked coda credited to a second wearer. That case was already below the surface band. We ask how the observed movement unfolded in relation to that mark.

PINCHY (sw090a, S19A line 2150) carries a nonfocal mark, FORK (sw090b, line 2438) a focal mark. Each list has a gap of about 6,670 s preceding this mark. There are nine corresponding click times. After allowing a single time shift the spread of their differences is 0.181 ms, inside the 5 ms pairing check. The views fit one coda. Missing annotations cannot establish that these were the first actual sounds. Neither a calibrated propagation delay nor individual caller identity follows from a relative time shift. [T-297](https://github.com/DenisSergeevitch/whales2human/pull/297), [T-747](https://github.com/DenisSergeevitch/whales2human/pull/747) and [T-1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) document this problem on these dates. The result about the two physical histories is invariant to swapping the proposed roles or admitting a third caller.

We use only local pressure time and mark offsets. The one-hour calendar error on 090b is irrelevant. We excluded the first three seconds, ignored posture and used the shorter published wear interval. Neither selected line occurs on the repeated-click or joined-coda repair list. Pressure coverage does not certify continuous sound annotation or the time of first audible arrival at the animal.

## What moved and when?

Changes in metres, positive downward. Use full minutes before and after the coda, with the marked second excluded. The depth at the last full second before the mark is a local reading, not an estimate of tag separation.

| Quantity | PINCHY | FORK |
|---|---:|---:|
| Depth just before the mark | 48.07 m | 47.90 m |
| Second-to-last minute before | −0.11 m | −0.06 m |
| Last minute before | +48.44 m | +47.91 m |
| First minute after | +67.82 m | +73.74 m |
| Second minute after | +81.14 m | +81.72 m |
| Two-minute post mean minus previous minute | +26.04 m/min | +29.82 m/min |
| 6–18 min, down / up / level minutes | 7 / 2 / 3 | 9 / 3 / 0 |
| 6–18 min net direction | +0.417 | +0.500 |

Neither tag meets the planned new-sustained rule. Each has one level minute followed by a down minute before the coda and two down minutes after it. The negative-time check also shows no newly sustained two-minute direction. The later direction averages alone give no onset information. The persistence errors are 26.04 and 29.82 m/min. The putative recipient's change minus the proposed caller's is −3.79 m/min. It ranges from −7.07 to −0.56 under all 1,681 relative offset combinations. This is a deterministic stress range, not a confidence interval. There is only one reused date.

Among 19,049 earlier candidate seconds on the same pair, 16,674 pass the list screen. Matching PINCHY alone leaves 70 seconds representing at most two nonoverlapping control windows. Matching both wearers leaves **zero**. No matched effect or rank is estimable. The list gate uses later information, so this is a retrospective support audit.

## Why the apparent acceleration is misleading

**This diagnostic was added after the minute displacements and 10 s increments had been seen.** A minute that includes surface time is an uneven baseline for a whale already moving down. Compare adjacent 30 s intervals immediately before and after the marked second instead. The average downward speeds on both tags are slightly lower afterward.

| Tag | Before | After | Change under offsets of ±2 s | First whole-second sample beyond 22.5 m relative to mark |
|---|---:|---:|---:|---:|
| PINCHY | 1.171 m/s | 1.043 m/s | −0.153 to −0.099 m/s | −22.1 s, stress −24.1 to −20.1 |
| FORK | 1.125 m/s | 1.069 m/s | −0.087 to −0.014 m/s | −23.4 s, stress −25.4 to −21.4 |

One cannot infer a brief response from these signs. **Five more coda starts** are marked on each list in 30 s and 12 on each in 120 s. These counts describe the two views and cannot be summed as independent events. Normal dive progression, a common cause, multiple signals and errors in credit or onset remain viable. The offset stress uses every tenth of a second between −2 and +2. It is an assumption, not a calibrated error limit.

## Replay

The [input manifest](inputs.sha256) and [plan](plan.md) give exact versions, authors, uses and terms. Credit Ellen Jacobs and colleagues for [S06 pressure, Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2) under CC BY 4.0, Maor Assayag and colleagues and the Dominica Sperm Whale Project for [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), @lemonleks for [linkage](https://github.com/DenisSergeevitch/whales2human/pull/3074), @yesetsissenov for wear intervals and [the repair team](https://github.com/DenisSergeevitch/whales2human/pull/4592). No external data are republished.

Supply the retagged file as S19A.csv and the two original MAT files under their release names. The replay can read the remaining inputs from the project checkout. The repair list is experiments/s19a-rows/rows.csv. The version used was 61a95563893282cb18e1f43d872d6a154de16358. Input checks fail on different bytes. Python 3.12.11, NumPy 1.26.4 and SciPy 1.16.0 were used.

Also stage [known-faults.csv at the original revision](https://github.com/DenisSergeevitch/whales2human/blob/61a95563893282cb18e1f43d872d6a154de16358/tools/known-faults.csv) in the same directory. The current ledger includes a later Norway entry. A staged copy of any input takes precedence. All original SHA-256 checks still apply. In a clone containing the historical commit, set EXTERNAL to the directory with the source files and run

```sh
git show 61a95563893282cb18e1f43d872d6a154de16358:tools/known-faults.csv > "$EXTERNAL/known-faults.csv"
python3.12 -IB experiments/pinchy-fork-opening/replay.py "$EXTERNAL"
```

The program stages the named files in a temporary directory, prints results and verifies both output digests. No network. [case.py](case.py) reads the pressure with SciPy. [local.py](local.py) calculates the half-minute diagnostic after the main test. [check.py](check.py) reads raw MATLAB v5 bytes separately, recomputes the click and pressure checks, and packs disjoint control windows in the opposite order. We corrected the verifier's initial column index for the name field against the CSV header. The score and case selection were unchanged. Both implementations were written by Codex. The verifier is specific to this case, including the result that the planned support floor was missed.

## What this changes

The listener hypothesis needs evidence of a change that remains surprising once **both** animals' previous movement is known. A stronger case would start with an independently attributed transmission and reliable arrival, then compare the recipient with earlier matched paired descents of the same phase under verified recording conditions. This observation is a counterexample to reading a later positive direction score as a newly initiated dive. It cannot settle the population association in the Gulf or supply a translation.
