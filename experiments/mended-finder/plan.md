# Plan: the test of version 4 counted again, with three mends

28 December 2026, 23:10 UTC · @Tenischev with Claude Code · written before the reading below

The [locked test](../echo-version-4/plan.md) of version 4 is counted, and its verdicts stand. Here we ask what three mends change on **the same 392 recordings**. They were made after we had seen where version 4 failed, on 205 + 73 of these recordings. So whatever comes out is practice, not proof, and gets no verdict.

1. **Clock.** Lines at a delay whose pairs of sounds stand on one period go. Version 4 took a machine for echoes ([T-4601](https://github.com/DenisSergeevitch/whales2human/pull/4601)).
2. **Self-test with shifts of up to 40 ms** instead of 20. At Savannah version 4 took a strong echo for a machine and threw a real whale away.
3. **A look backwards,** because an echo can be louder than its click. Its weights are taught in five parts, and no recording is judged by weights that have seen it. The weights and the limit of version 4 stay as they are.

[mended4.py](mended4.py) is the finder, [teach41.py](teach41.py) taught it, [read41.py](read41.py) reads with it. Everything is asked as in the locked test, by the same programs: finding, taking out, distance, waves, the two numbers of the ground, at every place, version 3, version 4 and mended side by side. One thing differs: false lines are counted with shifts of up to 40 ms, for the old finder, too.

What we know already from the practice: 48.3 of 100 minutes of known whales found at the voting places (version 3 32.3, version 4 45.5). What we do not know: the cleaning, the distance, the waves, the ground, and 114 recordings of the islands. We show each of them, also where the mended version is worse than version 4 or version 3.
