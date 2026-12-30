# What you see and what we ask

Each picture shows 20 seconds of sound from one hydrophone on the sea floor, 581 m deep. Its number stands at the top left. You are not told when it was recorded, why it was chosen, or what a program said. Do not try to find out, do not open any other file, and do not look for this project. Judge each picture by itself.

- **Above:** time in seconds against frequency, 0 to 32,000 Hz. Bright is loud. **The small triangles at the upper edge mark some of the sounds.** Only these are meant
- **Below left:** the marked sounds one under the other, each from 4 ms before to 22 ms after its loudest moment. Bright is loud, in the band of 2 to 15 kHz
- **Below right:** their mean

**Clicks of a sperm whale:** short sounds from about 2 to 15 kHz, sometimes higher, strongest at 3 to 10 kHz. One whale clicks every 0.4 to 2 seconds, quite evenly, with an interval that changes slowly, and with a similar loudness from one click to the next. A click often has further pulses 2 to 10 ms after the first, at the same distance in every click of a whale. Then the picture below left shows two or more upright lines, and the mean has two or more humps.

**What else is there:** other whales that are not marked. The station itself sends a ping at a strict period of 1.4 to 2.2 seconds: a thin upright line up to 30 kHz, often with a second, broader smudge between two lines. Level lines across the whole picture are electrical. Rain and waves give broad noise. The propeller of a ship can make rows of short broad sounds: if you cannot tell them from a whale's clicks, say `cannot tell`. Dolphins click much faster, mostly above 15 kHz, and whistle. Knocks of the station's own frame are dull, uneven and close together.

**Two answers for every picture:**

1. `answer`, exactly in these words: `sperm whale` if the marked sounds, or nearly all of them, are the clicks of one sperm whale. `not` if they are something else, or clicks of several whales mixed up. `cannot tell`
2. `ms`: how many milliseconds lie between the upright lines below left, or between the humps of the mean? If there are three or more, take the distance that comes again. One number with one decimal, for example 6.5. Read it off this picture, do not guess. Leave it empty if you see no second line

Write the file that you are told, as CSV with the head `number,answer,ms` and one line for each picture, the number without leading zeros. Nothing else goes into it.
