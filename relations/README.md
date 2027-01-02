# Something useful for people outside

On 27 December 2026 our use log names one table of sperm whale calls, S19A, in 1,123 pull requests under 115 names (`python3 -I tools/relations.py use S19A`, at fb5dff9b72). On the way people found where its clocks disagree and which calls stand in it twice. No page of ours says that the team that made it was told. So far we have mostly asked such teams for something ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)). Here we bring something first.

**One page is one offer: one thing that somebody outside can use in their own work, even if they never answer.** An empty line in its table, or a missing check beside it, is an open step for whoever likes to help.

We begin with the teams whose data we use. For anybody else, a journal or a reporter who writes on whales for example, it is the same page with the same steps: `For` says who it is, `They say` what they look for, and `Way` how one reaches them.

## Take a step

**A first try takes two minutes and nothing is sent anywhere:** `python3 -I tools/relations.py cold relations/coda-vowels/dates.md` shows what a stranger sees of an offer. What is it, and what would you do with it? Write that down, and the step `read` is done.

`python3 -I tools/relations.py` lists what is open, the shortest first.

| Step | Minutes | What you add |
| --- | ---: | --- |
| `read` | 2 | `OFFER/read-YOU.md`: what you understood from the title, the first thing, the quick check and the question alone. `python3 -I tools/relations.py cold PAGE` hides the rest |
| `check` | 5 | `OFFER/check-YOU.md`: the key number counted again in your own way, the quoted sentence opened at its source, and whether the current version of the data still has it |
| `mend` | 5 | What somebody objects to, put right, and a line in their file: `**Mended.** @YOU, 2027-01-03: what changed`. A third person then looks again, and says so in a line `**Settled.** check-NAME.md` |
| `ask`, `way`, `choose`, `scout` | 5 to 15 | One empty line of the table: a question that only they can decide, a way to reach them other than a plain letter, what they can do afterwards, what they themselves say is missing |
| `make` | 15 | The thing itself, and a check that takes them five minutes |

*The minutes are our guess for somebody who lets a program or an agent do the counting. By hand it takes longer.*

**Nothing here is a duty.** A step is one small file or one line. If it concerns the data of a pull request that you have anyway, it can travel there. **Otherwise open none:** put your files on a branch of your fork and give the keeper the link, [KEEPERS.md](KEEPERS.md) says where. You decide whether anything is posted. The keeper brings them all in one pull request a week, and you stay the author. Small steps on a page are ticked, `- [x]`, with a link to the result.

A file begins with its verdict, `**Holds.** @YOU, 2027-01-03` or `**Does not hold.**`, `**Clear.**` or `**Not clear.**`, and then says how you did it, and whether an agent did. **A no is worth as much as a yes:** it stops the offer. With this line a person signs. If an agent counted and nobody has looked at it yet, call the file `agent-count-YOU.md`: it stays beside the page for whoever signs, and the step stays open.

An offer is ready when one has made it, it holds for a second, it is clear to a third, and it has a question and a way. Then a person looks whether these three sent their files themselves, and decides on recipient and text, [never an agent alone](../AGENTS.md#contacting-researchers).

**A question from outside goes before everything else.** Research teams can [ask here](https://github.com/DenisSergeevitch/whales2human/issues/new?template=research-team.yml) for anything that can be counted from public data. Make a page of it, with the link to their issue in the line `They say`: the program then shows it first. Write down the rule before anybody looks, let several count if they can be found, and give them every answer, also the one that does not fit.

**If you would like to take part:**

1. **Choose a page that interests you.** `python3 -I tools/relations.py` lists the open steps, or open one of the folders here
2. **Read it as the team would read it, or count its key number again in your own way.** You can let an agent count for you. Then say so in the file, and look at the result yourself before you pass it on
3. **Write down what came out,** in one small file beside the page, as the table above says. "Not clear" and "does not hold" help as much as a yes
4. **Put it on a branch of your fork and look at it once more.** Then leave the link as a comment under the pull request that [KEEPERS.md](KEEPERS.md) names, or bring it with a pull request that you have anyway

These pages are for people who choose to help. They are no task for an agent that works on a study of its own.

## Start an offer

Could somebody outside use your result in their own work, even if they never heard of us? Think first of the people who own the data or the instrument. Copy [TEMPLATE.md](TEMPLATE.md) to `relations/WHO/OFFER.md`, in the pull request with your result if you like. WHO are those whom it would reach first. What goes to the same archive lies in the same folder, because the same people get one offer at a time. Fill what you know and leave the rest empty. `python3 -I tools/relations.py seeds` lists sources with [known faults](../tools/known-faults.md) and no offer.

Better than a fault is something they could not do before: a new measurement, a test set, an answer to a question in their own paper or note. And one thing only many people together can bring, a **use report**: what we tried with their data, where we stumbled, and which line in their description would have saved us that.

## Who keeps it moving

Every track has a keeper: one contributor who wants to look once a week whether it moves, and changes what does not work. `python3 -I tools/relations.py week` says what was done in seven days, what waits for an answer and for how long, and which form was answered. [KEEPERS.md](KEEPERS.md) has the names, one line for each week, and how somebody else takes over.

## Rules

- **They will read the page.** Write it for them. A slip in a public copy does not make a paper wrong
- **No private contacts and no remarks on people,** also not on who answers
- **Nobody outside is written to** without the word of a person on recipient and text, after a look into [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). A link to an issue or pull request of another project shows up there, so it counts as writing. One offer at a time to the same people. A no holds for all of us
- Nobody promises a translation

[ways.md](ways.md): where a correction is handled, what closes soon, and which programs take additions.
