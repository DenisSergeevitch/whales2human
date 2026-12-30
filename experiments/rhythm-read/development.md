# Prior exploration on #4950 only

Before scoring fresh panels we explored signed pulse correlations on both
known #4950 panels (28471390 for thresholds, 28471391 for comparisons).
No independent confirmation should be inferred from this exploration.
Using the #4950 combined graph, for samples u = −7,…,+7 we tried
p(u) = exp(−0.5(u/3.5)²) cos(2π·3400·u/16000 + 0.012u²).
The endpoint score E(t) is a dot product of p against both endpoints
summed, divided by sqrt(2∑p²) and the RMS of the 512-sample beam prefix.
For family f, use its three forward interior offsets d. For each d,u use
the component at t+d+u. With component sum B and size s, take
∑p(u) B/s divided by sqrt(∑p(u)²/s) and the same prefix RMS. Let Y(t)
be the higher interior score across families.

For k = 1, 3, 10, 30 and 231, take the best Y among the k highest E values
over trial starts 620,…,850. Also try the largest Y(t)+b(E(t)−max E)
for b = 0.1, 0.25, 0.5. For each of these eight choices take the higher
of the background and endpoint-only control per calibration scene, then
the 3,960th or 3,920th smallest across scenes. Count strict exceedances.

Below each row lists W2 hits in both orders, P5 hits in both orders,
background hits and endpoint-only hits among the same 4,000 development
scenes. Both orders agreed on all test decisions in this pilot.

    rule       rank 3960             rank 3920
    k=1        3133 3123  6 12       3270 3252 27 29
    k=3        3347 3319 17 21       3469 3446 31 36
    k=10       3317 3259 19 25       3419 3374 45 55
    k=30       3174 3129 27 28       3335 3280 69 73
    k=231      2946 2900 42 42       3039 2988 74 74
    b=0.1      3013 2965 38  7       3123 3074 79 15
    b=0.25     3114 3055 34  2       3191 3137 62  6
    b=0.5      3201 3155 35  4       3307 3283 58  9

