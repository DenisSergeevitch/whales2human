#!/usr/bin/env python3
"""Blinded visual-review card generators and word-joiners for:
  1. Stage A call verification (`cards.py call`): verifies genuine isolated sperm-whale codas vs
     foraging trains or mooring noise BEFORE selecting encounter anchors or computing departures.
  2. Stage B surface-departure echograms (`cards.py surface`): randomized 20-min (-1..+19 min)
     echogram pairs (call vs same-encounter control moment >= 15 min away), marking the exact
     pre-registered 6 to 12 min window, with key hidden until surface_words.txt is committed.
"""
import argparse, csv, pathlib
import numpy as np


def make_call_cards(calls_csv, shapes_dir, out_dir, seed=20261226):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = list(csv.DictReader(open(calls_csv)))
    by_enc = {}
    for r in rows:
        if r["readable"] == "1":
            by_enc.setdefault(int(r["encounter"]), []).append(r)

    # Select up to 5 cleanest readable calls per encounter (lowest clutter, tie-break earliest clock)
    selected = []
    for eid, cs in sorted(by_enc.items()):
        cs.sort(key=lambda r: (float(r["clutter"]), float(r["clock"])))
        selected.extend(cs[:5])

    rng = np.random.default_rng(seed)
    order = rng.permutation(len(selected))
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "key.csv", "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n")
        W.writerow(["number", "encounter", "call", "deployment", "kind", "clutter"])
        for n, idx in enumerate(order, 1):
            r = selected[idx]
            W.writerow([n, r["encounter"], r["call"], r["deployment"], r["kind"], r["clutter"]])

    # Draw 6 cards per sheet (each shows +/- 3 s click levels, highlighted coda clicks in orange, and mean 6-band spectrum)
    shapes_dir = pathlib.Path(shapes_dir)
    for p in range(0, len(order), 6):
        fig, axes = plt.subplots(3, 2, figsize=(16, 12), dpi=90)
        for ax in axes.flat:
            ax.axis("off")
        for n, ax in zip(range(p, min(p + 6, len(order))), axes.flat):
            r = selected[order[n]]
            npz_path = shapes_dir / r["deployment"] / f"{r['file']}_{float(r['start']):.4f}.npz"
            ax.axis("on")
            if npz_path.exists():
                z = np.load(npz_path)
                ct, cs = z["ctx_t"], z["ctx_s"]
                mt, ms = z["call_t"], z["call_s"]
                ax.vlines(ct, 15.0, cs, color="#9ab8d9", lw=1.0, label="nearby clicks")
                ax.vlines(mt, 15.0, ms, color="#e6550d", lw=2.2, label="candidate coda")
                ax.scatter(mt, ms, color="#e6550d", s=22, zorder=5)
                gaps_ms = np.diff(mt) * 1e3
                gtxt = " ".join(f"{g:.0f}" for g in gaps_ms)
                ax.set_xlim(-2.6, max(2.6, float(mt[-1]) + 2.0))
                ax.set_ylim(15.0, max(40.0, float(np.max(cs)) + 3.0) if len(cs) else 40.0)
                ax.set_title(f"#{n+1} | n={len(mt)} | gaps(ms): [{gtxt}]", loc="left", fontsize=9.5)
                ax.set_xlabel("Seconds from first click", fontsize=8)
                ax.set_ylabel("SNR (dB)", fontsize=8)
                ax.grid(alpha=0.25)
            else:
                ax.text(0.5, 0.5, f"#{n+1} missing npz", ha="center", va="center")
        plt.tight_layout(pad=0.6)
        plt.savefig(out / f"call{p // 6 + 1:02d}.png")
        plt.close(fig)
    print(f"Drew {len(order)} blinded call cards across {(len(order) + 5) // 6} sheets in {out} ({len(by_enc)} encounters)")


def make_surface_cards(moments_csv, arrays_dir, out_dir, seed=20261226):
    """Draw paired randomized 20-min (-1..+19 min) echograms marking the exact 6-12 min window."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from scipy.ndimage import gaussian_filter
    import core as C

    rows = [r for r in csv.DictReader(open(moments_csv)) if r["turned"] == "" and r["whole"] == "1"]
    by_call = {}
    for r in rows:
        by_call.setdefault(r["call"], []).append(r)

    rng = np.random.default_rng(seed)
    jobs = []
    for call_id, rs in sorted(by_call.items()):
        own = [r for r in rs if float(r["moment"]) == 0.0]
        far = [r for r in rs if abs(float(r["moment"])) >= C.QUARTER_S]
        if own and far:
            ctrl_m = float(rng.choice([float(r["moment"]) for r in far]))
            jobs.append((call_id, 0.0))
            jobs.append((call_id, ctrl_m))

    order = rng.permutation(len(jobs))
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "key.csv", "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n")
        W.writerow(["number", "call", "moment"])
        for n, idx in enumerate(order, 1):
            W.writerow([n, jobs[idx][0], jobs[idx][1]])

    arrays_dir = pathlib.Path(arrays_dir)
    for p in range(0, len(order), 6):
        fig, axes = plt.subplots(3, 2, figsize=(20, 18), dpi=75)
        for ax in axes.flat:
            ax.axis("off")
        for n, ax in zip(range(p, min(p + 6, len(order))), axes.flat):
            call_id, mom = jobs[order[n]]
            safe = call_id.replace(":", "__").replace("@", "_")
            y = np.load(arrays_dir / f"{safe}_AN.npz")
            A, N = y["A"], y["N"]
            k0 = int(round((C.BEFORE_S + mom - 60.0) / C.COLUMN))
            sl = (A / np.maximum(N, 1.0))[k0 : k0 + 240]
            M = gaussian_filter(sl.T, (1.0, 1.0))
            ax.axis("on")
            vmax = max(0.35, float(np.percentile(M[25:], 99.7))) if M.shape[0] > 25 else 0.5
            ax.imshow(M, origin="upper", aspect="auto", extent=[-1, 19, C.FAR_MS, 0], cmap="Blues", vmin=0, vmax=vmax, interpolation="nearest")
            ax.axvline(0, color="#888888", lw=0.8, ls=":")
            ax.axvline(6, color="#e6550d", lw=1.4)
            ax.axvline(12, color="#e6550d", lw=1.4)
            ax.axvspan(6, 12, 0.0, 0.02, color="#e6550d", alpha=0.85)
            ax.set_title(f"#{n+1}", loc="left", fontsize=12)
            ax.set_xticks(range(-1, 20))
            ax.set_ylabel("Delay (ms)", fontsize=9)
            ax.set_xlabel("Minutes from reference (orange = 6 to 12 min)", fontsize=9)
            ax.grid(alpha=0.25)
        plt.tight_layout(pad=0.5)
        plt.savefig(out / f"surface{p // 6 + 1:02d}.png")
        plt.close(fig)
    print(f"Drew {len(order)} blinded surface echograms ({len(order)//2} encounter pairs) in {out}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("call")
    p1.add_argument("--calls", required=True)
    p1.add_argument("--shapes", required=True)
    p1.add_argument("--out", required=True)
    p2 = sub.add_parser("surface")
    p2.add_argument("--moments", required=True)
    p2.add_argument("--arrays", required=True)
    p2.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "call":
        make_call_cards(args.calls, args.shapes, args.out)
    else:
        make_surface_cards(args.moments, args.arrays, args.out)


if __name__ == "__main__":
    main()
