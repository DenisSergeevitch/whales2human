# Which true favorable answers are actually in the proposed ticket set?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Local challenge to #4036 after observing its optimum 101 on the uncorrected all-favorable mass bound. All examples use the same price r=.47, M=144, free-end misses, roster, ticket interpretation, risk .05 and prior randomization. They change the *upper bound* on supported tickets. No role outcome has been verified.

Write a and b for the proposed and true minority counts in a block, D for the proposed number of changes, t for the pair coefficient and v for a proposed-majority ticket. Set t=0 on the role scheme, v=0 on the pair scheme. Define
```text
L(a,b) = (a−b)(n−a)   if b≤a,  else (b−a)a.
P(a,b,D,t) = (1−2t/n) 1{D=0,b>0} + (2t/n) max(0,L(a,b)−D).
H_block = t C + v n + max_b [J(b)−t h(b)−v b−P(a,b,D,t)].
F_block = D + t(C−h(a)) + v(n−a).
```

If D=0 a true mixed sequence has at least one true change for which no ticket can pass. Its weight is 1−2t/n. Independently of this loss, among *all* pairs, every true equality between opposite proposed bits is absent from the ticket set. There are at least L such pairs. To see it, label the proposed and true minority categories each as one, with x positions in both. Opposite proposals that agree in truth number
```text
x(b−x) + (a−x)(n−a−b+x).
```
This is concave in x between zero and min(a,b). The value at x=0 exceeds or equals the value at the other end since a,b≤n/2. The minimum is L. At most D of those pairs can be adjacent, leaving max(0,L−D) true favorable non-neighbor equalities with zero possible contribution, each of weight 2t/n. The two losses concern disjoint tickets. Subtract them before maximizing over b. Singletons have both losses zero.

Choose a design minimizing H−.97 F by block, using t=0,.1,…,1 in the pair scheme and the usual slopes of the upper hull of (b,J−1{D=0,b>0}) in the role scheme. No optimality claim is needed. The first loss alone permits 92 draws with about 160.11 expected endpoint requests. With both, the actual H/F is 1983.9541026115353 / 2053.240164103459, hence a bound .050465278 at 87 and .048762340 at 88. This example needs 168.10 expected endpoint requests. The proof uses the same classes of tickets as the 101-draw procedure. The original 101 is optimal for its chosen analytic envelope and grid only.

See [the replay](supported.md) for a standalone implementation and the later exact restriction. The comparison above corresponds to the counts option.
