# Independent exact check for T-4281

28 December 2026 · OpenAI Codex, second implementation, synthetic data only.

I read the local proof and the linked open-box argument for T-4245.
I did not see or run the author's verification program. Run
`python -I votes_audit.py` from its own directory. All equality tests
use rational arithmetic. The printed decimals are for convenience.

**The distinction needed in the proof.** Interpolation works for
arbitrarily dependent rates when answers are conditionally independent
given the complete rate vector and the rest of the context. The fact
that a gap with fewer than K−1 answers can be erased is a property of
the specially chosen adverse channel. An admissible channel can make
the first vote's probability on a nonadjacent first gap change from
1/20 to 1/4 depending on the flag on the third gap. Thus a universal
compression statement would be too strong. A minimax lower bound
needs one allowed channel. Conditional on the regime, all retained
states and word, the geometric runs have independent bridge laws.
Using those in the adverse channel gives the signed reduction,
including for nonindependent flags. Conditioning on an external
policy seed and a consistent transcript fixes the ordered review
subsequence on each gap. This does not require the policy's next
choice to be independent of answers already obtained.

### Four marks and three gaps, K=3 and r=2

Take the equal mixture of the following two regimes, each with
Q having every entry 1/2, M₀ = Q − M₁ and Dₓ = (I−F) Mₓ.
Every displayed matrix is in hundredths.

| Regime | F by rows | M₁ by rows | λ | h |
| --- | --- | --- | ---: | ---: |
| 1 | (13,11) (12,14) | (26,25) (24,24) | 1/50 | 3/40,000 |
| 2 | (12,14) (14,12) | (24,25) (24,26) | −1/50 | 3/40,000 |

Use e=3/10, rates x = (1/20, 1/4, 3/4). At every retained transition
and mark let p=Dₓ(i,j)/Mₓ(i,j). Keep the mean at 3/5 by assigning
high mass p, middle mass (3/5 − x₁ − p(x₃−x₁))/(x₂−x₁) and low mass
the remainder. All are positive. Given the four marks 0000, covariance
of the first two flags is 645127366481/26483298621610000. It is
nonzero for all 16 observed words.

For every word and transcript respecting B=6 and L=5, compute
the elementary probability by forward multiplication on the state
space. Separately, enumerate every retained hidden path and true
flag vector. Sum the exact probabilities with coefficients obtained
by evaluating the affine word probabilities at 0 and 1. These agree
for 14,448 count patterns or 41,968 ordered local answer words across
the 16 marked words. The four-mark instance checks the transfer
identity only. It is no construction of the length-13 witness.

Now force every nonadjacent gap to use the same low rate determined
by parity of the total of all four marks and all three true flags.
The support polynomial from five Bernoulli moments is
x³−(21/20)x²+(19/80)x−3/320. The signed score for each gap is
1/28−(6/7)Y₁+(20/7)Y₁Y₂. Enumerating all six votes gives exactly
zero error for all 128 joint marked-word and flag atoms. With one
shared uniform draw per repeat across gaps, the single-gap laws
stay fixed but the signed reconstruction of (0000,111) errs by
444562355703983/4287500000000000. This latter case violates
conditional answer independence.

### The two review obstructions

For the total use x=(1/10,1/4,4/5), q=−1/2, λ=(2i−1)/200 for
i=0,1,2,3. Split by parity with the third-order binomial weights,
holding the mean fixed at the weights 1/6,1/6,2/3. All 682 nonempty
ordered local transcripts of length at most five over all positive
compositions of their lengths agree. Six yes answers in three pairs
differ by 456533/18000000000000.

For the single-gap cap use nodes 1/50, 1/10, 1/5, 3/10, 4/5, 8001/10000,
allowing e=1/3. Solve the five moment equations with signed last
weight one, then normalize positive and negative parts separately.
The high masses are .96842140 and .96903914. The first four moments
agree. The fifth differs by −327696607/20645087500000. With the two
retained chain choices in the proof, true λ values are approximately
(.00031884, .01635129) and (−.00031884, .01572384).

I found no contradiction to the stated conditional result. Empirical
recovery and robust identification from finite noisy moments remain
separate problems.
