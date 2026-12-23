# Rule for the caller-depth test

**Timing, stated plainly.** This rule was written after exploring the training dates and before scoring the later dates. It was fixed in a local file (SHA-256 `26b26c70dbcaaa96b853c542c1de853a1cdeb98ae25d2ca6127c00d2f893bb4f`), not in a public commit, so nobody else can verify the order. It reached this repository together with the result. Read the test as exploratory.

`explore.py` was the working script. [score.py](score.py) is its clean rewrite and returns the same counts. The rotation test there takes every shift instead of 5,000 random ones.

The file, unchanged:

```text
Depth decoder, one-shot. Train: focal calls 2014 to 2015-03 (explore.py filters). Test: focal calls from 2015-04-01 on, 2016 included.
Deep >=40 m, surface <20 m. Model: explore.py ridge logistic, rhythm+vowel, same weights/penalty. Threshold 0.
Primary: balanced accuracy pooled over test calls, and mean within-tag AUC on tags with >=5 of each state. 
Pass: balanced accuracy >=.75 AND every such tag AUC >.5 AND rotation p<.05 (deep/surface labels circularly shifted within tag).
Also report: rhythm only (no vowel needed), vowel only, whales never in training, first call after a state change.
Known beforehand: #345 published the vowel-depth split on these dates, so only the rhythm part is blind.
```

## Change after scoring

Codas are now sorted by tag and time. The first scorer sorted recordings by name, which put some out of order. The maintainer found this in review, after the results were seen. The rule, the model and the primary result are unchanged; see the [correction](../../theories/current/caller-depth.md#correction).
