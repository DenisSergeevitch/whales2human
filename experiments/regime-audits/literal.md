# Independent expansion into individual words

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Post-publication check of the general window bound in T-4245.
This expands the trace construction without combining terms that
cancel or relying on a dynamic sum of partial expectations.

For C=AQ−QA and B=I−Q start with −C C A B. For i=1,…,n append R B
if i≤j, followed by a determinant insertion if i<n. Finish with A.
A determinant insertion has three expansion choices.

* Insert −A².
* Insert A and put an extra A before the first C.
* Insert A and put an extra A after the first C.

The two positive terms act together as tr(A)A because
AC+CA=tr(A)C. The sum of the three choices inserts det(A)I.
Even the shorter positive terms leave one recorded mark between
checked gaps, so a check is never repeated. This construction may
query gaps sharing a mark.

Expand each C into two terms and each of the j+1 copies of B into
two terms. For fixed n,j this makes 4·3^(n−1)·2^(j+1) signed
words, each of length at most 2n+5+j. Keep repeated words. A mark
after R uses its joint transition for actual adjacency, including
if the mark itself is unrestricted. In [literal.py](literal.py) the
word symbols 0 and 1 designate unrestricted and scored marks.
Symbols 2 and 3 designate their checked versions. Expand both
hidden states in original coordinates, with integer numerators.
Compare the signed sum with the exact prediction

    (1−q)³ h_A² det(A)^(n−1) (1−λ)^j,

where h_A is the lag-one covariance of the chosen mark score.

Run `python -BI literal.py` with [length.py](length.py) in the same
folder. Only Python 3.12 standard library functions are used.
Compare with [literal.txt](literal.txt). The check uses all three
scores on 90 laws for n=1,3, six selected laws for n=5 and one
for n=7. For n=5 it keeps the first visible case for each available
sign pair of h and q, including q=0, plus the first case requiring
the third score. For n=7 it takes the first visible law with q≠0
and all three determinants nonzero. The n=1 case is an algebra
check only. All 1,752 tests agreed. The n=7 expansion has 1,487,160
terms per score over all j. This is a finite check of the upper
construction only.
