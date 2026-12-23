# Can a missing detection hide a shared click train on an unaligned date?

@vezmenov with OpenAI Codex · [E2](../theories/failed/thirty-checks.md) and [the Mediterranean clock](../theories/failed/sonar-on.md)

Try recovering an elapsed-time offset between two lists despite an extra mark on either receiver. The rival is chance agreement between regular trains after searching many lags. This is a feasibility test for new pair clocks, with unknown emitter, no behavioral scoring or online use. E2 searched consecutive intervals and found no new clock. The short 2003-253 example warns that overlapping matches may all reflect one burst.

Use all pairs within pm13_061, sw02_238,239,240, sw03_165,197,206,249. No timing fit carried across dates. Positive control sw14_119ab, expected A minus B about 1870 s. Challenge sw03_253ab/ac/bc, weak local clocks already known. Negative controls pair the first tag of each candidate date to the first tag on each other candidate date. Date codes use year and 1-based day. No claim that same date implies deployment overlap.

Slide over eight consecutive timestamps. Require every original spacing between .1 and 2 s and SD of the seven gaps >.025 s. Compare the last seven times relative to the first with tolerance .002 s per coordinate. Also try leaving out exactly one interior mark on one side, comparing to seven consecutive marks on the other with the same screens. Take each origin pair once. Exact eight-mark hits are a comparator. Search all lags. In each 2 s wide sliding lag band count distinct A start minutes, taking every other occupied minute at most (greedy, skip the adjacent minute), thus demanding separated support. Tie by earliest left edge. Report winning band, its starts, and support from exact matching alone.

Require ≥3 separated minutes, more than every cross-day decoy, at least one recovered control band within 5 s of expected, and improvement over exact support before crediting recovery of a previously hidden candidate. Recount by directly checking sequences without the search index. Run `python -I experiments/broken_clocks.py clall.txt` with NumPy and SciPy.

Local [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2). Deduplicate identical elapsed seconds within tag. Keep all views, directions and reannotations of a day together. Saw the tag inventory and earlier repository work. Reused dates are exploratory. Verify decisive counts independently. Raw data and coordinates stay private.
