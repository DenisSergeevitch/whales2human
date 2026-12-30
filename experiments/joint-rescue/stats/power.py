"""Optional design illustration. Gaussian approximation only, no field inputs."""
from math import sqrt
from statistics import NormalDist

normal = NormalDist()


def planning_point(d, target):
    # Four independent signs with means d, and a fifth sign with mean e.
    # Sign magnitudes 0.1. Weights (1/8,1/8,1/8,1/8,1/2).
    e = 0.08 - d
    guard_sd = sqrt(0.1**2 - d**2)
    gain_sd = sqrt(4*guard_sd**2/64 + (0.1**2 - e**2)/4)
    for n in range(1, 200001):
        gain = normal.cdf((0.04-0.02)*sqrt(n)/gain_sd - normal.inv_cdf(0.95))
        one = normal.cdf((d+0.01)*sqrt(n)/guard_sd - normal.inv_cdf(0.9875))
        # The overall statistic depends on the four guard statistics.
        if gain + one**4 - 1 >= target:
            return n
    raise ValueError("No crossing")


if __name__ == "__main__":
    print("Guard gain | 80% per test set | 90% per test set")
    for d in (0., 0.01, -0.005):
        print(f"{d:+.1%}", planning_point(d, 0.8), planning_point(d, 0.9))
