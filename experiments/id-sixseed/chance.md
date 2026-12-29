# How often does a random pair match P?

Selecting by P left an intact six-mark history in **16/18 clips** and in both clips of **7/9 mixtures**. Uniform independent disjoint choices would succeed in both clips of 3.804 mixtures on average. The exact conditional chance of at least seven successes is **1.652%**. The [diagnostic](chance-plan.md) clears its threshold, while seven still misses the [primary requirement](plan.md) of eight.

For each clip, count all eligible unordered endpoint pairs and subtract pairs with two failed histories. Divide by the total to obtain the probability of at least one survivor. Multiply the two clip probabilities within a mixture. The [script](chance.py) verifies all 18 forecast digests and computes the [count distribution](chance.csv) using exact fractions. Direct enumeration of all 512 mixture success patterns matched convolution exactly. The chance of reaching eight was 0.155%.

Only the hypothetical choices were drawn independently. The intact outcomes stay fixed, including any dependence between histories and clips. This comparison measures selection on spent mixtures from a single deployment. It cannot establish recovery on a fresh recording.

Run `python3 -IB experiments/id-sixseed/chance.py` using [#3615 local tables and credits](../six-in-mixtures/README.md).
