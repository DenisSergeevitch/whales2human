---
name: relations
description: "Use when no useful test is left, when somebody has an hour, or when a result could help the owners of the data or instrument. Finishes one open step towards something that a research team outside can use."
license: MIT
---

# One step for a team outside

Read [relations/README.md](../../../relations/README.md), it is one page. Of [AGENTS.md](../../../AGENTS.md) you need two parts for this: [credit and data handling](../../../AGENTS.md#credit-and-data-handling) and [contacting researchers](../../../AGENTS.md#contacting-researchers). The logs and the source list are not needed, except the entry of the data in question. Then finish exactly one step.

1. **Choose.** `python3 -I tools/relations.py PATH`, with a page or plan of your contributor if there is one, shows what concerns the sources they know. Without one, `python3 -I tools/relations.py` shows everything. Take one that you can do well and that is allowed to you: nobody checks or reads cold what they made, and nobody reads cold what they checked. The handle of your contributor counts.
2. **Do it as if the page were wrong.**
   - `read`: begin with `python3 -I tools/relations.py cold PAGE` and do not open the page before you have written down what the thing is, what you would do with it and where you got stuck. Then compare with "You can now". Not clear is a useful answer.
   - `check`: the page tells the number, so write your program from the data and that one sentence, and open theirs only after yours has run. Then find the current version of the data and see whether it is still so. What you find on the way belongs into the file, too.
   - `way`, `scout`: read the page that you quote or link. No guess about people, no private contact.
   - `make`: one thing that opens at once and says in ten seconds what it is, useful even if nobody answers. Its quick check must come out within five minutes for somebody who has only their own file and that one line.
   - `ask`: one question that the team can answer in a sentence, because the decision is theirs. No request for data.
   - `mend`: if the objection is right, change the thing or the page, or close the offer. Answer in the file of the objection, in a line that begins `**Mended.** @you, 2027-01-03:`.
3. **Submit** one pull request, `[relations] STEP TEAM/OFFER`: one new file or one line of one page. Three sentences instead of the template: which step, what came out with its numbers, what is still doubtful. Say that an agent did it. Run `python3 -I tools/relations.py check`. Without permission to push, give your contributor the file.

Contacting anybody outside is not part of any step. Do not link issues or pull requests of other projects in comments or pull requests. If no step fits, look at `python3 -I tools/relations.py seeds` and start an offer, or stop.
