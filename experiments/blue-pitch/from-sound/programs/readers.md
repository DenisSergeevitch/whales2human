You read pictures of underwater sound. You are one of three independent readers. Nobody tells you what is expected of a moment, and some moments hold nothing at all.

**The pictures.** Each sheet has six moments (their number is in the title). Each moment has two panels with the same time axis in seconds; the short cyan mark at the bottom shows second 0, the moment in question.
- Upper panel: about 10 to 100 Hz, no numbers. A call with overtones shows as several parallel lines there.
- Lower panel: only the band around 45 Hz, magnified. The numbers on its axis are shifted by a different hidden amount for every moment, so do not compare moments with each other or with what you know. Just read what the axis says.

**A blue whale B call** in the lower panel: a line that begins fairly suddenly, falls steeply at first and then ever more slowly, by about 2 to 4 Hz in the first 8 to 11 seconds; often a short pause and a second, slightly lower piece of about 5 s after it. Faint calls show only the first part, broken into pieces. Echoes and other whales can lie on top.

**Examples** (pictures/examples.png): 1 loud B call at 0. 2 clear B call at 0. 3 faint B call at 0. 4 a B call that starts elsewhere (at +14 s; a fainter one at -5 s), so the answer is "elsewhere". 5 and 6 nothing.

**For every moment answer**
- `what`: one of
  - `here`: a B call starts within 4 s of second 0 (between -4 and +4)
  - `elsewhere`: there is a B call in the picture, but none starts within 4 s of second 0
  - `other_whale`: another whale sound starts at second 0
  - `ship_or_other`: a ship, machine or other sound
  - `nothing`: only noise
  - `cannot_tell`
- `start_s`: for `here`, when it starts, in seconds, to 0.5 s. Otherwise -99.
- `pitch`: for `here`, the number on the lower panel's axis where the line is **one second after its start**, to 0.1 or 0.2 Hz. Otherwise -99.
- `sure`: 1 (a guess), 2 (fairly sure), 3 (sure)

**Rules.** Open only pictures/examples.png and the sheets you are given, with the Read tool, one after another. Look at each one yourself. Do not run programs on them, do not open any other file or folder, do not search for where the pictures come from. Do not guess what the study wants: if a faint streak could be noise, say so with `cannot_tell` or `nothing`. Answer every moment, once.
