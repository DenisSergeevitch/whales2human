# Plan: does the tape number name the species?

The part of our plan of 28 December 2026 that concerns this count, copied unchanged. The whole plan held three more questions about our own networks. It was locked by checksum on our own computer before the count (SHA-256 of the whole file: b140473fb6f7cbafe3c6e298f426a040b5b72060c24f38cad32683922b559ed8). `tape.py` was written later, in review.

## 12. Names (`names.py`, `watkins_tape/tape.py`). A count, not a test
- Lookup: share of yes by collection, place, recording or day, learned on the training part, each level pulled to the one above by 2 made-up clips. Scored on the same test clips and in the same measure as our model.
- Reading: name share of skill = (name - chance) / (model - chance). From .5 up the name could explain half of the score or more: "weak test". Under .2: "clean". No claim that the model uses the name.
- "Dealt by chance" shows what the name would give if clips of one recording fell on both sides.
- Watkins: official parts from the benchmark's own checksum list; 200 other seeds with scikit-learn's `train_test_split`; then whole tapes apart, and how many species can still be tested. Fair to test: 3 tapes or more and 10 clips outside the largest tape.
- Reading of the file name: 92% of 13,731 cuts in the archive's catalogue have the year of the recording in the first two signs. The archive's report (WHOI-92-31) could not be opened; "first five signs = year and tape" comes from another project that cites its page 30.
- Seen before: 97% and 93% on random splits (note `beans.md`).
- Five questions: names that hold the answer must give 1, names without it .5 (printed by the program). 3 does not apply, a count. 4: chance is .5 (AUC) or the share of yes (AP). 5: groups are places and collections, each weighs the same.

