# Plan: can the heart of a humpback calf be read from the movement of a tag on its back?

26 December 2026, 00:40 Moscow time, @boris-timofeenko. Written before the beat of any calf but one was looked at.

**The question.** Nobody has published the heart rate of a baby whale in the sea, as far as we could find. The nearest is a gray whale calf in a tank, 15 to 25 beats a minute between breaths and 34 to 40 while breathing ([Ponganis and Kooyman 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00885.x)). Each beat throws blood along the body and the body answers with a small jolt. A tag on suction cups records movement 200 to 625 times a second. When a calf hangs still under water, the jolt may be the largest thing left.

**Recordings.** Raw DTAG-3 files of humpback mothers and calves in Exmouth Gulf, Australia, August and September 2014, by Simone Videsen, Lars Bejder, Mark Johnson and Peter Madsen ([data](https://doi.org/10.5061/dryad.m8j17), CC0; [paper](https://doi.org/10.1111/1365-2435.12871)). We read the sensor frames only, with our own reader.

**What we have seen.**

- Calf mn238a, all of it. The band, the length of a window and every threshold below were chosen on it.
- Mother mn238b, all of it. No beat. The rhythms we took for one at first were ripples at the surface with a period of 1.1 s.
- Of mn239a, mn239b and mn241a only the number of frames, the clock and the sampling rate. The others are still being downloaded.

**On the tuning calf.** The still stretches under water make 48 windows of 30 s. In 31 of them the movement beats, 24.4 times a minute, and the middle half of the periods lies within 7%. With the pieces of each window dealt anew the mean is 1.3 windows and the most in 999 deals is 6. A tag that had come off and floated gives 0 of 99 windows, the mother 1 of 44.

**Calves kept closed:** mn239a, mn241a, mn242a, mn243a, mn246b, mn247a, mn247b. A calf whose files cannot be read whole is named and left out. The other mother, mn239b, is closed too.

**The rule** ([heart.py](heart.py), frozen with this plan).

- Under water: pressure 12 counts above the running level of the surface, about a metre.
- Still: movement from 3 to 12 Hz, averaged over 5 s, within 1.2 log units of the quietest 2% of the calf's time under water.
- Windows of 30 s that are under water and still from end to end, without overlap.
- A window beats if the first tall peak of the self-likeness of its envelope is at least .30 high and lies between 1.3 and 4.0 s, 15 to 46 a minute. The search starts at 0.8 s, so ripples of 1.1 s count against a heart.

**Vote.** A calf can vote if it has at least 10 windows. It shows a heart if all three are true: at least 25% of its windows beat; no more than 1% of 999 deals have as many; the middle half of its periods spans no more than 25% of the median.

- **Held** if at least three closed calves can vote and at least two thirds of those show a heart.
- **Failed** if at least three can vote and fewer show it.
- **Undecided** if fewer than three can vote.

**Forecasts that do not vote.** The calves that show a heart beat 20 to 35 times a minute. The mother, if she can be read, beats more slowly than the median calf.

**The strongest rivals.** (1) Sucking: a calf under its mother may hang still and suck in a rhythm. A heart must beat in every still stretch, long or short. Sucking should come in bouts and leave other still stretches silent. (2) The mother's heart, felt through her body. Hers should be slower. (3) Water: ripples keep a period of about a second at any stillness. (4) The tag: its own clock would give the same period in every calf to a fraction of a percent.

**What a pass would not show.** There is no electrocardiogram. A steady beat at the forecast rate would be a likely heart and not a proven one. The rate under water at rest says nothing about the rate at the surface or in motion.

Before publication a second program that shares no code with the first will repeat the count.

---

**Note, 26 December 2026, 00:48 Moscow time, after two calves and the second mother, before the other five calves.** The rule and the vote are unchanged.

- mn239a passes: 4 of 11 windows beat, 20.6 a minute, p .001. mn241a passes: 6 of 19, 24.4 a minute, p .001. The mother mn239b has 0 of 21.
- A second program ([recount.py](recount.py)) finds 3 of 11 in mn239a and only 2 of 19 in mn241a. By its count mn241a would not pass. Its result will stand beside the vote for every calf.
- We added a reading without a threshold ([pooled.py](pooled.py)): the self-likeness averaged over all still windows of a calf. It peaks at 2.45, 2.65 and 2.55 s in the three calves, above all 200 deals, and has no such peak in either mother. It was thought of after these five tags were seen, so for them it proves nothing new. For the five closed calves we forecast a peak between 1.7 and 3.0 s above all 200 deals. It does not vote.
- Archives over 4 GB carry wrong addresses for their files. [rz.py](rz.py) now finds each file by its own header.
