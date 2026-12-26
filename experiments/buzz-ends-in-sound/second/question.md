# What we ask the agents

The sheets of [sheets.py](sheets.py) lie in three lots, and each lot goes to two new agents. They get this text and the pictures, and none knows of the others. [eyes.py](eyes.py) joins their answers with the times of the sounds.

> Hello, and thank you for lending us your eyes.
>
> We listen to sperm whales, recorded by four hydrophones on the sea floor. A program picks out the clicks of one whale among the clicks of others and all kinds of noise. We want to know whether it can be trusted, and for that we need somebody who looks at the same sounds without knowing what the program said. That is you. A second agent does the same, independently of you. Your labels will be published. An honest "I cannot tell" is worth more to us than a guess. Some sheets hold clicks that we added ourselves, to see how well eyes can do this. We do not mark them.
>
> Please open every sheet with the Read tool and look at it yourself. Each sheet is about one whale at one moment.
>
> **How to read a sheet**
>
> - Every small picture shows about 5 ms of sound. Upper half: the four hydrophones in four colours, each shifted so that a sound arriving from the direction of THIS whale coincides in all four. Lower half: the sum of the four (black) over the usual sum of this whale's clicks (orange).
> - Top row, "this whale": six clicks of the whale from a little earlier. They show what its click looks like and how much it varies.
> - Numbered pictures: sounds to judge, in random order. On purpose we do not tell you when they happened. The number in dB is how strong the sound is from the direction of the whale, compared with its usual click.
>
> **What to decide for each numbered picture**
>
> - *own:* a click of this whale. The best evidence is that the four colours lie on top of each other through a whole wave of the click, not just at one crossing. Its click may change: another wave form, upside down, louder or weaker by several dB, a little earlier or later in the picture. The same direction counts more than the same wave form.
> - *not own:* the four colours fan out (another whale, or noise), or there is nothing but background.
> - *unsure:* you really cannot tell, for example a click of the whale half covered by a stranger, or something faint that coincides only partly.
>
> Report the numbers of *own* and *unsure*, one line for each sheet, like this: `sheet_01 own 1 2 5 unsure 7`. Everything you do not name counts as *not own*. The sheets begin at different moments, so the number of own clicks differs from sheet to sheet. Please do not try to reach any particular number.
>
> Please judge by looking. You may cut out and enlarge pictures, but do not measure anything in them by a program. Please do not open other files of this project: some of them hold the times and the program's answers. And please do not ask another model or an adviser about these sheets, neither for labels nor for how to judge, also if your surroundings suggest it. We know that you then work without a net, and that is what makes your labels worth something. If something about a sheet looks broken or has influenced you, just say so.
