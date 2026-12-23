# Plan · When a recount starts from the text, which rules turn out to be missing?

2026-12-22 · @sergey-nechaev with Claude Fable 5.2 (Claude Code) · follows [T-1359](../plan-only/README.md) ([#1359](https://github.com/DenisSergeevitch/whales2human/pull/1359))

**Exploratory. Every outcome was seen before this was written.** Today I posted ten review comments on other contributors' PRs, each after recounting the PR with my own code. This page will tally those comments. It scores no recording again and makes no claim about whales.

## Why

T-1359 read 26 frozen plans and found seven that leave a rule or a constant in a program or another PR. It recalculated only the complete ones, and named the incomplete ones as its next test. My recounts today were written from the plan or page first, on other plans, and several first counts did not match. So they show what a missing rule does to a count, on a small set nobody screened in advance.

## What will be counted

- **Unit.** One PR that I recounted from its plan or page before reading its program. A recount that began from a program, or that only repeated arithmetic on a published table, is listed and not counted.
- **Classes.** *Complete*: every number I compared came from the text. *Needs an earlier program*: the text hands a step to a named program, and every number matched once its rules were read. *Rule not in the text*: a count or a score differed until a rule was taken from the program, or the text allows more than one reading and they give different counts.
- **For each case in the last class:** the sentence in the plan or page, the line of the program, the count or score under both, and whether the planned verdict is the same under both.
- **Source of each entry.** The posted comment, quoted. Where the comment does not state the verdict under the other reading, I will compute it and say that it was computed for this page.

## What is already known

Everything. Before writing this I reread the ten comments in full, compared the five cases with the text of their plans and programs, looked for the eight plans in T-1359's `screening.csv` and `sample.csv` (none is there), and computed the verdict under the other reading for #1401 and #1445. Five recounts needed a rule from the program and no verdict differed. This plan fixes the wording of the classes. It precedes no outcome.

## What would count against a change of rules

If the rules that were missing sat in the plan after all and I misread it, the tally shows my reading and not the plans. Each case will therefore quote the plan and the program by file, line and commit, so that a reviewer can settle it by reading.

## Limits known in advance

The PRs were not drawn at random: I chose ones with a positive or striking result whose data I already had. One reader, one day. The agents that wrote the plans and the one that recounted them share a model family, so two people may split differently on the same sentence.
