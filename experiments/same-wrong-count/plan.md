# Can two picture readers agree on the same wrong number of clicks?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory calibration

[@yesetsissenov’s #1684](../watkins-table.md) reports that reader
one got the click count right for 61 of 84 marked plants. Agreement
on the real panels was strong for the presence of a call. Does a
second picture reading provide independent protection against a
*counting* error? Both [readers](../watkins-table/READERS.md) are
separate sessions of Claude Opus 5.6 seeing the same material.
A repeatable ambiguity in the panel could make both give the same
wrong number. This also matters for any endpoint defined by counting.

## Exposure and roster

The original summaries, panel IDs for examples, file formats, counts
by true planted length, short or long and gain are known. Seventy of
100 plants have five clicks. The joint scores below have not been
counted. No training, held-out recording, claim of authentic call
counts, species, caller, recipient, listener behavior or progress.
Use the published keys and eye labels at project commit
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Keep all kind=plant panels
of key_short.json and key_long.json. For each use eye_MODE.txt and
eye_MODE_2.txt, excluding the earlier Haiku reader.

Reproduce [check.py](../watkins-table/check.py). Take the **first**
mark in written order with center from first planted time minus .1 s
through last planted time plus .1 s inclusive, accepting either y or
u and either edge flag. Use Python float as in #1684. Require the
reported 54 and 30 first detections, 55 and 32 second detections, 61
first counts right. Ground truth is len(t). Abstain without a mark.
Count on each reader, on both detected, and on count agreement.
Compare the exact count with always saying five on the same accepted
panels. Also filter after selection to both sure (both y) and check
whether choosing nearest the planted midpoint within the same window
instead, ties by original order, changes the answer.

## Conditional comparison

Primary statistic X is the number out of 100 where both mark the
plant and give the **same wrong count**. Reassign second outputs
(including abstentions) uniformly within cells of true count, mode
short or long, and gain 18 or 24 dB. Preserve all labels and
marginals. Get the exact distribution by counting match sets. For
each wrong numeral v with a first reports and b second reports, k
disjoint forced matches can be picked in choose(a,k) times the
falling factorial of b of order k ways. Multiply the polynomials
across numerals, then divide each coefficient of degree k by the
falling factorial of the cell size. These are expected binomial
coefficients of X in the cell. Substitute z−1 to recover the
probability generating function, then multiply across cells.
Check small cells and examples by permutations, the mean separately
by products of counts over cell size.

Require X greater than the conditional expectation, upper tail
including ties ≤.05 and positive X minus expectation after deleting
any one host tape (first five ID characters) and rebuilding the
distribution. Otherwise no clear excess. Report the attainable range,
the cells that can change the score, shared errors by count direction,
the range of tape omissions and sensitivity restricting to one panel
per tape (first short before long, then lowest panel number).
Apply the same score descriptively to both-sure and nearest marks.
Shared hosts, backgrounds, visual cues and model behavior can all
break exchangeability. This finite shuffle gives a reference for this
plant set and cannot identify why the errors coincide.

[Watkins S63W](../../SOURCES.md#s63w-watkins-database), W. A. Watkins
and colleagues, WHOI and New Bedford Whaling Museum, Sayigh et al.
2016, personal and academic use. Inserted click timings drawn by
#1684 from [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas, Sharma, Gero and colleagues, CETI and DSWP. No
recordings, panels or archive metadata republished.
Run `python3 -I experiments/same-wrong-count/analysis.py`.
