"""What stands beside the planned score, without a vote. Called by `water.py looks`."""
import numpy as np

import water as w

ODD = ("20180628T100050Z", "20180628T102050Z")                          # tracks that click every 1.5 to 2 s, maybe not sperm whales


def looks(D, W, rng):
    main = W["a6_mean"]
    U = D.of(main)

    def line(name, D, z, U):
        if np.isfinite(U).sum() >= 20:
            w.show(name, w.score(D, z, U, rng))

    print("Other water")
    for k in ("a6_50", "a6_200", "radar"):
        line(k, D, D.z, D.of(W[k]))
    print("Water of hours before (-) and after (+)")
    for d in (-48, -24, -12, -6, -3, 3, 6, 12, 24, 48):
        line(f"{d:+d} h", D, D.z, D.of(main, d))
    print("Water turned clockwise, as if the whales kept an angle to it")
    for a in (45, 90, 135):
        line(f"{a} degrees", D, D.z, U * np.exp(-1j * np.radians(a)))
    print("Without the usual water: the mean of all hours taken away")
    line("changes of the water only", D, D.z, U - np.nanmean(list(main.values())))
    print("Other whales")
    for name, keep in [(d, lambda x, d=d: x["deployment"] == d) for d in w.NORTH] + [
            ("days surely of sperm whales", lambda x: x["kind"] == "sperm"),
            ("without two recordings with odd clicks", lambda x: not x["rec"].startswith(ODD)),
            ("heard in 6 minutes or more", lambda x: x["last"] - x["first"] >= 5)]:
        E = w.Data(keep)
        line(name, E, E.z, E.of(main))
    fast = np.abs(D.across(U)) >= np.nanmedian(np.abs(D.across(U)))
    line("the half with the faster water across", D, D.z, np.where(fast, U, np.nan))
    print("Other measures of the drift")
    line("direction only", D, np.sign(D.s), U)
    line("degrees a minute, cut at 1.5", D, np.clip(D.s, -1.5, 1.5), U)
    print("Without one encounter")
    v = [w.value(D, D.z, np.where(D.unit == u, np.nan, U)) for u in range(D.unit.max() + 1)]
    print(f"    from {min(v):+.3f} to {max(v):+.3f}")
    print("Two whales of one recording, 12 degrees apart or more, before and after the water is taken out of each drift")
    p = D.across(U)
    k = np.nansum(D.w * D.z * p) / np.nansum(D.w * p * p)
    print(f"    {len(D.i)} pairs: {D.pairs(D.z):+.2f} before, {D.pairs(D.z - k * p):+.2f} after")
    print("Degrees a minute for each m/s of water across the line of sight. A whale carried bodily at a distance of R km makes 3.44 / R")
    s = np.clip(D.s, -3, 3)
    a, t = D.one.T @ (D.w * p * p), D.one.T @ (D.w * s * p)
    q = rng.multinomial(len(a), np.full(len(a), 1 / len(a)), size=w.DRAWS)
    lo, hi = np.percentile((q @ t) / (q @ a), [2.5, 97.5])
    v, f = t.sum() / a.sum(), w.widening(a)
    print(f"    {v:+.3f} ({v - f * (v - lo):+.3f} to {v + f * (hi - v):+.3f})")
    if "model_200" in W:
        print("Water of the model, last so that the draws above are the same without it")
        for k in ("model_200", "model_500", "model_800"):
            line(k, D, D.z, D.of(W[k]))
