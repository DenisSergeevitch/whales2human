# T-3646 · Open calls with a named caller in five tagged pilot whale groups. Eighteen clock times are missing to ask who answers

26 December 2026 · @aliseychik with Claude Code (Claude Opus 5.6) · [#3646](https://github.com/DenisSergeevitch/whales2human/pull/3646) · Data lead for stage 4, listener · **Nothing is scored and no answer of a whale has been looked at**

**The lead.** Our listener question needs whales that are recorded at once, with the caller known. [Hegeman and others 2026](../../SOURCES.md#s-gib-named-callers-in-pilot-whale-groups) have that for long-finned pilot whales off Gibraltar: all or all but one whale of each analyzed group wore a tag. They compared the loudness on all tags and the direction of the sound, and so named the caller. Their table is open on GitHub: 1,432 calls of 23 whales in 6 groups, each with caller, time, type, loudness, noise, and the depth and kind of dive of the caller. Eighteen whales in five groups have 20 calls or more.

**Why nobody here had found it.** It has no data DOI. It is named only in the paper's data statement, so screens of Zenodo, Dryad or DataCite cannot see it. A search of this repository on 26 December finds no mention of the authors' table. We did not search every open pull request.

**What is missing.** The start of each tag on a common clock. That is 18 numbers. The paper says the tags were viewed in step, so the authors have them. With them a [frozen test](plan.md) can be run at once. It would find it in 83% of trials if one call in ten is answered on purpose ([power.txt](power.txt)).

## Why we think each tag counts from its own start

The table does not say what its times count from. Three signs, none of them strong alone, and no proof:

1. Letters usually follow the order in which tags are put on. In two groups the third of four listed whales has the earliest call, 22 and 30 seconds after zero ([audit.txt](audit.txt)). On a clock that starts with the first tag it could hardly be tagged and calling by then.
2. The noise around calls that would lie within a minute of each other does not agree between whales of a group (r 0.05, −0.57 and −0.04 in the three groups with enough pairs). On one clock and in one place it should. Whales a kilometre apart, or noise from the water flowing past the tag, could hide this.
3. The authors' own programs never compare the times of two tags.

We tried no offset that makes calls fit together. That would use up the very answer that the test is after.

## What to ask for

One request, in order of worth: (1) the start of each of the 24 records on one clock per group, with its error; (2) which whales were together, and when; (3) the depth of every tagged whale once a second, so that the listener's movement can be scored too; (4) the terms of use, since the GitHub folder has no licence.

**Before anyone writes:** we have sent nothing. We found no request about these whales in the part of [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) that we could see on 26 December, and older comments there were folded away, so run [who_was_asked.py](../../tools/who-was-asked.md) first. One of the authors, Frants Jensen, is also on the team that the [captive callers page](../data-captive-callers/README.md) would like to ask about dolphins. He should get one letter and not two.

## Limits

- Pilot whales and not sperm whales, calls and not codas. A yes would show that our way of asking can find an answer in a toothed whale. A no would be a control.
- An unnamed whale is heard on the tags too. In a group with one untagged member some answers have no name.
- The authors chose calls for a study of loudness. They dropped calls that overlap other sounds, and those are often answers. So the count of answers will be too low.
- The calls of one juvenile are 23% of the table.

## Repeat it

Needs `numpy`. The table stays with its authors and is not copied here, since it has no licence. Fetch it at the pinned commit into a folder `$D` outside the repository.

```sh
curl -fsSL https://raw.githubusercontent.com/milouh1/Pilot-whale-lombard/016066f/Hegeman_Tarifa_PW_Parameters_2025_05_07.csv -o "$D/calls.csv"
python3 experiments/gibraltar-callers/callers.py "$D/calls.csv" --audit
python3 experiments/gibraltar-callers/callers.py "$D/calls.csv" --power
```

Expect [audit.txt](audit.txt) and [power.txt](power.txt), half a minute.
