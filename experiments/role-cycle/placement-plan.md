# Which endpoint should get the two extra checks?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Analytic correction to [plan.md](plan.md), before numerical evaluation.
Keep the original tests. The proposed augmentation for binary answers
at opposite endpoints cannot increase the column span of [G,Gᵀ].
Indeed V and Uᵀ have columns in those spans already. This invalidates
the proposed rank repair for the singular example. It does not by
itself establish any failure of the cycle comparison.

## Try to hide a different cycle ratio

Take the rank-two example from the original plan with left and right
null vector n = (1,1,−1)ᵀ. With D = diag(r), perturb D to
D + t e₁ nᵀ, acting identically to D on the columns of H and Hᵀ.
For t = ±1/100 try r' = (r₁+t,r₂,r₃) and the transformation

    S = [ 1    0    0  ]
        [ a   1−a   0  ]
        [ b    0   1−b ]
    a = t/(r₁+t−r₂),       b = −t/(r₁+t−r₃),
    H' = Sᵀ H S,            C' = S⁻¹ C.

Check positivity, row sums, majority labels and distinct bit rates.
Compare the entire observed label and answer distribution and cycle
ratios. If separate answers at opposite endpoints give identical
tables but different R, show how a visibility bound **between** the
ratios, or their reciprocals for reverse orientation, changes the
decision. Distinguish an ambiguity of effect strength from a reversal
of sign. If no difference report it.

## Move the same number of answers to one endpoint

Keep both usual endpoint labels. Ask two binary questions solely at
the **first** endpoint. Assume independent draws conditional on the
endpoint roles and selection, with unknown role-specific rates r and s
each having three distinct entries. With E = diag(s), test whether

    G = Cᵀ H C,                Y = Cᵀ E H C,
    X = Cᵀ D H C,              Z = Cᵀ D E H C

give [G,Y] of rank three for any H of rank two or more, and whether
mapping [G,Y] to [X,Z] recovers C and the pair law. Check the original
two examples with s = (2/3,1/4,1/2), also s = r with **independent**
replicate answers. For a rank-one check use the uniform pair table.
Test all joint cells via direct hidden-role sums. Address what
happens to finite information when the three rates approach equality.
No change to the original finite test, which requires independent
certification of the total number of wrong pairs.
