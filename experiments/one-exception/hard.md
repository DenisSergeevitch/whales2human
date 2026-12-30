# What if one of the packets is harder to check?

T-4911 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**When the difficult packet is fixed before shuffling**, one completely
undetectable defect costs four extra reviews at the first opportunity
to certify on the full roster. **When the first defective packet in
the shuffle is always missed**, even those four extra reviews leave
a 13.16% chance of a false certificate. This distinction matters when
choosing how to handle an initial unfamiliar example.

[@eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/4911#issuecomment-8184160263)
proposed the first calculation and the change to 152 for N = 2,829.
We knew those results before repeating them. The comparison after
shuffling and the other three rosters are additional checks. There
are no new acoustic measurements or estimates of review accuracy.
The [original comparison](README.md) keeps its own assumptions.

## One fixed hard packet

Use one [revised schedule](risk.txt) at a time. The completion and its
defective packets are fixed. The review order is a uniform permutation.
Of K defective packets, one has conditional sensitivity at least p and
the other K−1 have at least 0.8 at every review history, given the
current packet. As in the [coupling](proof.md), a least favorable
process uses these exact probabilities independently and no false
positives. Extra flags can only prevent certification. Each minimum
K is attained by an explicit completion in the original experiment.

Let R(k) be the risk with k ordinary defects on this very schedule.
For p from 0 to 0.8 the worst risk equals

    (1 − p/0.8) R(K−1) + (p/0.8) R(K).

The exceptional flag is an ordinary detection retained with
probability p/0.8. If disabled, its place is indistinguishable from
a good packet and the other K−1 positions are uniform. Setting
p=0 gives the fixed blind case. This assumption allows all 77
otherwise possible defects to remain in the completion.

| N | K | First | Minimum p, rounded up | Blind, same rule | Move first to | Risk one earlier | Risk there |
|---:|---:|---:|---:|---:|---:|---:|---:|
|2829|77|148|0.695120|5.26566%|152|5.03924%|4.96730%|
|2863|77|150|0.671348|5.25659%|154|5.03395%|4.96318%|
|1563|45|138|0.691503|5.45738%|144|5.05229%|4.97735%|
|1597|45|141|0.697689|5.46152%|147|5.06429%|4.99068%|

Only the zero-flag look moves. All later looks retain their original
times. This moves a single boundary, with no claim of optimizing
expected effort. Certification at any permitted look counts once.

## What changes if the hard packet depends on the order?

Suppose the position can be chosen after seeing the order but
**before** the detection draws. The hardest choice is the first
defective packet. For a later choice, exchange which of those two
defects is always missed and reuse the same Bernoulli draw at the
other. Moving the missed position earlier cannot increase the
number of flags seen at any time. Thus the first choice realizes
the upper risk, even if the selector knows all positions.

| N | Moved first look alone | All looks with that move | Original times with one added flag |
|---:|---:|---:|---:|
|2829|10.99103%|13.15589%|1.43358%|
|2863|10.95693%|13.13412%|1.44039%|
|1563|10.48290%|12.78796%|1.38592%|
|1597|10.51911%|12.82270%|1.38719%|

The last column counts one **additional** flag at every comparison.
Use the original times for design K after the second-omission repair.
For instance at N=2,829 the first available clean stop becomes 295,
and a one-flag stop requires 374 reviews. Adding one to the actual
cumulative count always covers a missing flag from an otherwise valid
reference process. This conservative guarantee even tolerates
suppressing one previously observed flag. The last column gives
exact risks for a missed first defect. For suppression selected
after seeing the flags, use the ordinary K-defect risk as an upper
bound instead. The earlier 152 result requires a fixed packet.

## Exact replay

From this directory run `python -IB hard.py` and `python -IB first.py`.
Compare [hard.txt](hard.txt). Standard library only. The counts use
integers and fractions until display. [hard.py](hard.py) subtracts
earlier first passages before mixing over flag positions for the
fixed case. For the later selection, count surviving prefixes at
each step by number of defects and flags, weighting the first
defect by one and each subsequent missed or caught defect by one
or four. [first.py](first.py) independently starts at each look
with all prefixes by defect count, subtracts all earlier first
passages and sums over possible suffixes. Both give identical
fractions. Exhaustive small shuffles also check the exchange and
fixed-packet calculations. The four rosters overlap.
