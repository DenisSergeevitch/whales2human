# What you see and what we ask

Each picture shows 20 seconds of sound from one hydrophone on the sea floor, 581 m deep. You are not told when it was recorded, why it was chosen, or what a program said. Do not try to find out, do not open any other file, and do not look for this project. Judge each picture by itself.

- **Above:** time in seconds against frequency, 0 to 32,000 Hz. Bright is loud
- **Below left:** some sounds of these 20 seconds one under the other, each from 4 ms before to 22 ms after its loudest moment. Bright is loud, in the band of 2 to 15 kHz. These are the sounds of one train that a program had picked, or simply the loudest ones. That they were picked says nothing
- **Below right:** their mean

**Clicks of sperm whales:** short sounds from about 2 to 15 kHz, sometimes higher, strongest at 3 to 10 kHz. One whale clicks every 0.4 to 2 seconds, quite evenly, with an interval that changes slowly, and with a similar loudness from one click to the next. Several whales give several such rows at once. A click often has further pulses 2 to 10 ms after the first, at the same distance in every click of a whale. Then the picture below left shows two or more upright lines.

**What else is there:** The station itself sends a ping at a strict period of 1.4 to 2.2 seconds: a thin upright line up to 30 kHz, often with a second, broader smudge between two lines. Level lines across the whole picture are electrical. Ships, rain and waves give broad noise without rows of clicks. Dolphins click much faster, mostly above 15 kHz, and whistle. Knocks of the station's own frame are dull, uneven and close together.

**Answer for every picture** one of three, exactly in these words: `sperm whale` (there is at least one row of clicks that you take for a sperm whale's), `not`, `cannot tell`.

Write the file that you are told, as CSV with the head `number,answer` and one line for each picture, the number without leading zeros. Nothing else goes into it.
