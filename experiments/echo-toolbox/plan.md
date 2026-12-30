# Plan · The echo program does its own checks

@crimeacs with Claude Code, 27 December 2026. Written on our computer before either new command was run on any call. When this file was committed, the comparison for `check` had been read (it is in the result), and the one for `mark` had not.

## What is new

The how-to of [T-3791](../echo-forensics/how-to.md) asks a user to remember eight checks by hand. Two new commands do them. No rule is new and no threshold is changed.

- **`check`** takes the calls of one collection. For each call: the search of T-3791 (40 to 1,500 ms, 700 ms in recordings under 20 s, 2,000 draws) and two controls with all clicks moved by -4 and +4 s (300 draws). For the collection: 50 controls or more, at most 2% of them under p < .01, or no verdict. Then 5% false discovery. A hit at 45 ms or less is the tail of the click. A hit within 15 ms of a gap of the call is its own next click, if after the clicks with no own click there the level stays under 6 dB.
- **`mark`** is the rule of [T-4250](https://github.com/DenisSergeevitch/whales2human/pull/4250): is a click of a group only the echo of an earlier one? With its four moved distances as chance.

## What is asked, against the Python that was scored

| Command | Calls | Asked |
| --- | --- | --- |
| `check` | the two collections that hold all 19 calls of T-3791 | at least 17 of the 19 found, at most 2 new ones, both controls passed |
| `check` | tags of 2018 | the control fails, as before |
| `mark` | all 11,792 open calls of T-4250 | same answer in 98%; at least 90% of the Python's marked calls marked, and at least 90% of ours marked by the Python; number marked and chance within 5% |

Equality to the last call is not asked: the draws are random, the filters are not the same to the last digit, and the old `check` ran on pieces cut out and laid end to end.

## Five questions

1. **Could a perfect answer pass?** Yes, a perfect port passes all of them.
2. **Would it fail if nothing were there?** A program that always says "no" agrees with `mark` in 96% of the calls. So agreement alone is empty, and the shares of marked calls are asked too. For `check` it finds 0 of 19.
3. **Would a real effect usually pass?** Does not apply: two programs on the same sound, not an effect in nature.
4. **Does the baseline beat a constant?** The constant "no" is in 2.
5. **Groups?** Collections. Each with 50 or more calls is shown by itself.

**What it cannot show:** that the rules are right. That rests on T-3791 and T-4250.
