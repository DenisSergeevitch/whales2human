# Something useful for the teams whose data we use

In six days 116 people used one table of sperm whale calls here, and 1,089 merged contributions cite it (`python3 -I tools/relations.py use S19A`). On the way they found where its clocks disagree and which calls stand in it twice. No page of ours says that the people who made it were told. [Most of our open tracks](../LOG.md) wait for recordings that only such people can make. In December we wrote to researchers 29 times, always to ask for something, and two people answered ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [#26](https://github.com/DenisSergeevitch/whales2human/pull/26)). Here we bring something first.

**One page is one offer: one thing that one team can use in its own work. An empty line in its table, or a missing check beside it, is work that waits for somebody.** Nobody hands out tasks. Two people who take the same step are no waste, two checks are better than one.

## Take a step

```sh
python3 -I tools/relations.py                            # what is open, the shortest first
python3 -I tools/relations.py experiments/mine/plan.md   # only what concerns the sources that you use yourself
```

| Step | Minutes | What you add |
| --- | ---: | --- |
| `read` | 10 | A file `OFFER/read-YOU.md`: what you understood from the title, the first thing, the quick check and the question alone. `python3 -I tools/relations.py cold PAGE` hides the rest |
| `ask` | 20 | The line `One question`: a decision that only they can make, to be answered in one sentence. Without a question nobody answers |
| `check` | 45 | A file `OFFER/check-YOU.md`: the key number counted again in your own way, and whether the current version of their data still has it |
| `way` | 30 | The line `Way`: how it reaches the team other than by a plain letter |
| `scout` | 45 | The line `They say`: what they themselves call missing |
| `choose` | 30 | The line `You can now`: what they can do afterwards |
| `make` | 180 | The thing itself, and a five-minute check on their own file. Open a draft first, as for any longer work |
| `mend` | 60 | The thing or the page put right for somebody who found that it does not hold or is not clear, and an answer in their file: `**Mended.** @you, 2027-01-03: what changed` |

One step is one small pull request, `[relations] check tags/check-a-record`. It adds one file or fills one line, so nobody gets in the way of anybody. It needs no entry in the three records, and three sentences are enough for its text: which step, what came out, what is doubtful. The first line of a file is the verdict, `**Holds.** @you, 2027-01-03` or `**Does not hold.**`, `**Clear.**` or `**Not clear.**`, then how you did it. **A no is worth as much as a yes:** it stops the offer until it is mended. If an agent did it, say so. It counts for the person whose agent it is.

An offer is ready when one has made it, it holds for a second, it is clear to a third, and there is a way. Then a person decides on recipient and text, [never an agent alone](../AGENTS.md#contacting-researchers).

**A question from a team goes before everything else.** They can [ask here](https://github.com/DenisSergeevitch/whales2human/issues/new?template=research-team.yml) for anything that can be counted from public data. Make a page of it the same day, with the link to their issue in the line `They say`: the program then shows it first. Write down the rule before anybody looks, let several count on their own, and give them every answer, also the one that does not fit.

**With an agent,** paste this:

```text
/goal Clone https://github.com/DenisSergeevitch/whales2human
Follow .agents/skills/relations/SKILL.md, it says what else to read.
Finish one open step that takes an hour or less.
I authorize you to fork the repo, push a branch to my fork and open
one PR with it. Write to nobody outside this project.
```

## Start an offer

Could the people who own the data or the instrument use your result in their own work, even if they never heard of us? Copy [TEMPLATE.md](TEMPLATE.md) to `relations/TEAM/OFFER.md`, in the pull request with your result. Fill what you know and leave the rest empty. `python3 -I tools/relations.py seeds` lists sources with [known faults](../tools/known-faults.md) and no offer.

Better than a fault is something they could not do before: a new measurement, a test set, an answer to a question in their own paper. And one thing only many people together can bring, a **use report**: how many of us worked with their data, for what, where we stumbled, and which line in their description would have saved us that. `python3 -I tools/relations.py use SOURCE` writes the first half of it.

## Rules

- **The team will read the page.** Write it for them. A slip in a public copy does not make a paper wrong
- **No private contacts and no remarks on people,** also not on who answers
- **Nobody outside is written to** without the word of a person on recipient and text, after a look into [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). A link to an issue or pull request of another project shows up there, so it counts as writing. One offer to a team at a time. A no holds for all of us
- **It must be of use without an answer:** a function in a program, a corrected list, a table that others can take
- Nobody promises a translation

## What we know about answers

[why-reply.md](why-reply.md): what measured studies say. [archives.md](archives.md): where a correction must be handled, and by whom. [places.md](places.md): meetings, challenges and programs with their dates.
