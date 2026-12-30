"""Slope quarter-delay audit. Distances in metres, output in samples."""
from math import dist, sqrt

scale = 9766 / 1500
drop = 4 / (3 * scale)
threshold = (2500 + drop**2) / (2 * drop)
print(f"One-sample threshold: {threshold:.6f} m")

for r in (1000, 5000, 10000, threshold):
    d = -2500 / (r + sqrt(r*r - 2500))
    bound = -0.75 * d * scale

    # Triangulate from the two endpoint ranges, then time each path.
    z = (100**2 + r*r - (r+d)**2) / 200
    source = (sqrt(r*r - z*z), 175 + z)
    a, b, c = [dist(source, (0, depth)) * scale for depth in (175, 200, 275)]
    residual = (3*a + c)/4 - b
    assert abs(residual - bound) < 1e-8
    assert abs(c - a - d*scale) < 1e-8
    if r == threshold:
        assert abs(residual - 1) < 1e-8
    print(f"{r:.6f} m: depth {source[1]:.6f}, max {bound:.6f}, replay {residual:.6f}")

# Post-plan review check. Units of 1/60 sample make the aperture,
# half-sample boxes and quarter of an axial lag exact integers.
length = 4 * 9766
floor = 10 * length
early = late = kept = 0
# A further 0.1 sample per mark moves each endpoint corner by 6
# and the opposite middle-box edge by 6 more, even after clipping.
extra = 12
ceiling = 100 * length
early_back = late_back = late_back_capped = 0
for n in range(-652, 653):
    # Smallest jointly feasible endpoint times (u,v) in the two boxes.
    u = max(-30, 60*n - 30 - length)
    v = max(60*n - 30, -30 - length)
    # And the largest. At a nonaxial upper corner the limit is open.
    U = min(30, 60*n + 30 + length)
    V = min(60*n + 30, 30 + length)
    # Project the source onto the receiver axis at the range floor.
    # 2*length*z = floor^2 + length^2 - (floor + v - u)^2.
    twice_l_z = floor**2 + length**2 - (floor + v - u)**2
    middle_squared = floor**2 + (length//4)**2 - twice_l_z//4
    assert twice_l_z % 4 == 0
    # Upper corner at a finite range, in the same squared units.
    limit_squared = (3*ceiling**2 + (ceiling + V - U)**2)//4 - 3*length**2//16
    feasible = []
    for k in range(n//4 - 8, n//4 + 2):
        if not -1000 <= 250*n - 1000*k <= 7108:
            continue
        latest = 60*k + 30
        earliest = 60*k - 30
        upper = (3*U + V)//4
        if (floor + latest - u)**2 < middle_squared:
            early += 1
            early_back += (floor + latest + extra - u)**2 >= middle_squared
        elif earliest > upper or (earliest == upper and abs(V-U) < length):
            late += 1
            late_back += earliest - extra < upper or (
                earliest - extra == upper and abs(V-U) == length)
            late_back_capped += (ceiling + earliest - extra - U)**2 <= limit_squared
        else:
            kept += 1
            feasible.append(k)
    if n in (-652, 0, 600, 652):
        print(f"lag {n}: {feasible}")
print(f"global {early + late + kept}, early {early}, late {late}, retained {kept}")
print(f"±0.6: restored early {early_back}, late {late_back}, "
      f"total {kept + early_back + late_back}")
print(f"±0.6 with 10 km ceiling: restored original late {late_back_capped}")
