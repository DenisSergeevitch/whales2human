"""Independent recount of identity-reply-plan.md (stdlib only, brute force)."""
import csv, hashlib, math, os, sys

ROOT = sys.argv[1]
S19A = os.path.join(ROOT, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
S05 = os.path.join(ROOT, "S05", "Haifa_annotations.csv")
SHA = {S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       S05: "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]

for path, want in SHA.items():
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if got != want:
        sys.exit("checksum mismatch: " + path)
print("checksums OK")


# Same time precision as identity_reply.py: math.fsum(start, ICIs) rounded to
# 1 ns (9 decimals); equal rounded times are ties (end == t0 counts as finished).
def clock(st, ici):
    return round(st, 9), round(math.fsum([st] + ici), 9)


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


# ---- S19A: list of coda dicts per tag
s19 = {}
with open(S19A, newline="") as f:
    for i, r in enumerate(csv.DictReader(f)):
        if r["Tag"] not in DEV + LATER:
            continue
        n = int(float(r["nClicks"]))
        ici = [float(r["ICI%d" % k]) for k in range(1, n) if "ICI%d" % k in r]
        if len(ici) < n - 1:
            print("note: zero-based data index %d (CSV row %d, header = 1) %s nClicks=%d but only %d ICI "
                  "columns; using those (sum %.4f, Duration %s)"
                  % (i, i + 2, r["Tag"], n, len(ici), math.fsum(ici), r["Duration"]))
        st, en = clock(float(r["TsTo"]), ici)
        s19.setdefault(r["Tag"], []).append(dict(
            row=i, rec=r["REC"], role=r["Whale"], start=st, end=en,
            ici=ici, lab=(r["guy_coda_type"] == "1+1+3")))


def ratio_pred(ici, T):
    if len(ici) != 4:
        return False
    den = max(ici[2], ici[3])
    return den > 0 and min(ici[0], ici[1]) / den > T


# ---- threshold T from S19A dev tags
dev_codas = [c for t in DEV for c in s19[t]]
best_T, best_agree = None, -1
for k in range(61):
    T = round(1.0 + 0.05 * k, 2)
    agree = sum(1 for c in dev_codas if ratio_pred(c["ici"], T) == c["lab"])
    if agree > best_agree:
        best_T, best_agree = T, agree
print("\nS05 threshold T = %.2f, agreement %d / %d dev codas"
      % (best_T, best_agree, len(dev_codas)))

# ---- S05 codas per recording (all one 'date' group, keyed by recording)
s05 = {}
with open(S05, newline="") as f:
    for i, r in enumerate(csv.DictReader(f)):
        ici = []
        for k in range(1, 40):
            v = num(r.get("ICI%d" % k))
            if v is None or v == 0:
                break
            ici.append(v)
        st, en = clock(float(r["TfS"]), ici)
        s05.setdefault(r["Recording"], []).append(dict(
            row=i, rec=r["Recording"], role=r["SegmentWhale"], start=st,
            end=en, ici=ici, lab=ratio_pred(ici, best_T)))


def events(codas, rule="conservative"):
    """Return (scored events, counts dict) applying the plan's rules.

    "already" = a recipient coda starts strictly inside (caller start, t0), as in
    plan step 3. "extra" (post hoc label) = the conservative screen that was
    scored: a recipient coda starting exactly at t0 or an earlier one still
    active at t0. rule="plan" keeps the "extra" triggers.
    """
    cnt = {k: 0 for k in ["rows", "no_recipient", "inactive", "history_short",
                          "already_1+1+3", "already_other", "extra_1+1+3", "extra_other", "events",
                          "scored_1+1+3", "scored_other", "unknown_1+1+3", "unknown_other"]}
    out = []
    for c in codas:
        cnt["rows"] += 1
        cls = "1+1+3" if c["lab"] else "other"
        t0 = c["end"]
        same = [x for x in codas if x["rec"] == c["rec"]]
        prior = [x for x in same if x is not c and x["role"] != c["role"] and x["end"] <= t0]
        if not prior:
            cnt["no_recipient"] += 1; continue
        last = prior[0]
        for x in prior:
            if (x["end"], x["row"]) > (last["end"], last["row"]):
                last = x
        b = last["role"]
        if t0 - last["end"] > 10:
            cnt["inactive"] += 1; continue
        own = sorted([x for x in same if x["role"] == b and x["end"] <= t0], key=lambda x: x["start"])
        if len(own) < 2 or not (0 < own[-1]["start"] - own[-2]["start"] <= 30):
            cnt["history_short"] += 1; continue
        if any(x["role"] == b and c["start"] < x["start"] < t0 for x in same):
            cnt["already_" + cls] += 1; continue
        if rule == "conservative" and any(
                x["role"] == b and x["start"] <= t0 and (x["start"] > c["start"] or x["end"] > t0)
                for x in same):
            cnt["extra_" + cls] += 1; continue
        cnt["events"] += 1
        nxt = [x["start"] for x in same if x["role"] == b and x["start"] > t0]
        if not nxt or min(nxt) - t0 > 10:
            cnt["unknown_" + cls] += 1; continue
        cnt["scored_" + cls] += 1
        feats = [1.0, math.log10(max(t0 - last["end"], 0.001)),
                 math.log10(own[-1]["start"] - own[-2]["start"]),
                 math.log10(max(t0 - c["start"], 0.001)), 1.0 if last["lab"] else 0.0]
        out.append((feats, 1.0 if c["lab"] else 0.0, math.log10(min(nxt) - t0)))
    return out, cnt


def xs(e, full):
    return e[0] + [e[1]] if full else e[0]


def ols(evs, full):
    X = [xs(e, full) for e in evs]; y = [e[2] for e in evs]; p = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(p)] + [sum(r[i] * yy for r, yy in zip(X, y))]
         for i in range(p)]
    for i in range(p):  # Gauss-Jordan with partial pivoting
        piv = max(range(i, p), key=lambda k: abs(A[k][i]))
        A[i], A[piv] = A[piv], A[i]
        for k in range(p):
            if k != i:
                fct = A[k][i] / A[i][i]
                A[k] = [a - fct * b for a, b in zip(A[k], A[i])]
    return [A[i][p] / A[i][i] for i in range(p)]


def mae(beta, evs, full):
    return sum(abs(sum(b * x for b, x in zip(beta, xs(e, full))) - e[2]) for e in evs) / len(evs)


def print_counts(title, groups, rule="conservative"):
    print("\n" + title)
    keys = None
    for name, codas in groups:
        _, c = events(codas, rule)
        if keys is None:
            keys = list(c)
            print("%-12s " % "unit" + " ".join("%13s" % k for k in keys) + "  reconcile")
        excl = (c["no_recipient"] + c["inactive"] + c["history_short"] + c["already_1+1+3"]
                + c["already_other"] + c["extra_1+1+3"] + c["extra_other"])
        ok = "OK" if c["rows"] == c["events"] + excl else "MISMATCH"
        print("%-12s " % name + " ".join("%13d" % c[k] for k in keys)
              + "  %d = %d + %d %s" % (c["rows"], c["events"], excl, ok))


EV = {t: events(s19[t])[0] for t in DEV + LATER}
print_counts("S19A counts per tag", [(t, s19[t]) for t in DEV + LATER])


def lodo(tags, title, EV=EV):
    print("\n" + title)
    print("%-8s %5s %10s %10s %10s %12s" % ("test", "n", "base_MAE", "full_MAE", "gain", "coef_1+1+3"))
    gains = []
    for t in tags:
        train = [e for u in tags if u != t for e in EV[u]]
        bb, bf = ols(train, False), ols(train, True)
        mb, mf = mae(bb, EV[t], False), mae(bf, EV[t], True)
        gains.append(mb - mf)
        print("%-8s %5d %10.5f %10.5f %10.5f %12.5f" % (t, len(EV[t]), mb, mf, mb - mf, bf[-1]))
    print("date-averaged gain %.5f; positive on %d/%d" %
          (sum(gains) / len(gains), sum(g > 0 for g in gains), len(gains)))


lodo(DEV, "LODO over 7 development dates")
lodo([t for t in DEV if t != "sw061b"], "LODO without sw061b (6 dates)")

devall = [e for t in DEV for e in EV[t]]
BB, BF = ols(devall, False), ols(devall, True)
print("\nDev-fit full model coefficients (int, gap, pace, dur, last113, caller113):",
      " ".join("%.5f" % b for b in BF))


def transfer(title, units):
    print("\n" + title)
    print("%-12s %5s %5s %5s %10s %10s %10s" % ("unit", "n", "n113", "nOth", "base_MAE", "full_MAE", "gain"))
    for name, evs in units:
        n1 = sum(1 for e in evs if e[1] == 1.0); n0 = len(evs) - n1
        if n1 < 5 or n0 < 5:
            print("%-12s %5d %5d %5d   (not scored: <5 of a class)" % (name, len(evs), n1, n0)); continue
        mb, mf = mae(BB, evs, False), mae(BF, evs, True)
        print("%-12s %5d %5d %5d %10.5f %10.5f %10.5f" % (name, len(evs), n1, n0, mb, mf, mb - mf))


transfer("Transfer: dev-fit models on later dates", [(t, EV[t]) for t in LATER])
recs = sorted(s05)
print_counts("S05 counts per recording", [(r, s05[r]) for r in recs])
transfer("S05: dev-fit models per recording", [(r, events(s05[r])[0]) for r in recs])

# ---- post hoc sensitivity: plan step 3 as written (only starts strictly inside the caller's coda)
print_counts("Planned rule: S19A counts per tag", [(t, s19[t]) for t in DEV + LATER], "plan")
EVP = {t: events(s19[t], "plan")[0] for t in DEV + LATER}
lodo(DEV, "Planned rule: LODO over 7 development dates", EVP)
lodo([t for t in DEV if t != "sw061b"], "Planned rule: LODO without sw061b (6 dates)", EVP)
print_counts("Planned rule: S05 counts per recording", [(r, s05[r]) for r in recs], "plan")
