"""Generate the numerical inputs outside the repository. Run audit.py --lean DIR."""
from collections import Counter
from fractions import Fraction
from math import lcm

import choice
import weights


def signed_certificate(groups, sign):
    blocks, scale = weights.prepare(groups, "any" if sign > 0 else "negative")
    data = []
    knots = Counter()
    base = 0
    for mult, residuals, (s,) in blocks:
        block = []
        for r, cue in zip(residuals, s, strict=True):
            a, b = mult*r, sign*mult*cue
            block.append((a, b))
            base += abs(a)
            if b:
                knots[Fraction(a, b)] += abs(b)
        data.append(block)
    # Locate the weighted median without enumerating assignments or fitting a regression.
    total, used = sum(knots.values()), 0
    for weight in sorted(knots):
        used += knots[weight]
        if 2*used >= total:
            break
    if not knots or weight <= 0:
        raise ValueError("expected an interior minimum for these panels")
    a, d = weight.numerator, weight.denominator
    ties = []
    slope = 0
    for block in data:
        for r, s in block:
            diff = d*r - a*s
            if diff:
                slope += s if diff > 0 else -s
            else:
                ties.append(s)
    if len(ties) != 1 or not ties[0]:
        raise ValueError("expected one nonzero cue at the median")
    price = Fraction(-slope, ties[0])
    k = price.denominator
    if abs(price) > 1:
        raise ArithmeticError("invalid subgradient")
    height, rows = 0, []
    for block in data:
        line = []
        for r, s in block:
            z = price.numerator if d*r == a*s else (k if d*r > a*s else -k)
            height += r*z
            line.append(f"⟨{r}, {s}, {z}⟩")
        rows.append("[" + ",\n ".join(line) + "]")
    return ",\n".join(rows), k, height, a, d, scale, base


def continuous(groups, namespace, expected):
    pos, k, h, a, d, scale, base = signed_certificate(groups, 1)
    neg, k2, h2, _, _, _, _ = signed_certificate(groups, -1)
    if expected != (base - Fraction(h, k)) / scale or h*k2 > h2*k:
        raise ArithmeticError("inconsistent optimum")
    n = sum(map(len, groups.values()))
    if namespace == "Development":
        bound = """theorem below_one_ms (a d : Int) (hd : 0 < d)
    (ys : List (List Int)) (hy : feasible pos ys) :
    d * base - total a d pos ys < d * scale := by
  have b := optimum a d hd ys hy
  unfold dual size at b
  unfold base scale
  omega"""
    else:
        bound = f"""theorem above_two_ms :
    {d} * base - total {a} {d} pos (choices pos) > 2 * {d} * scale := by
  decide +kernel"""
    return f"""import Transport
namespace {namespace}
open Transport
set_option maxRecDepth 12000
set_option maxHeartbeats 4000000

def pos : Panel := [{pos}]
def neg : Panel := [{neg}]
def scale : Int := {scale}
def base : Int := {base}
def dual : Int := {h}
def size : Int := {k}
theorem dimensions : pos.length = {len(groups)} ∧ (pos.map List.length).sum = {n} := by
  decide +kernel
theorem baseline : total 0 1 pos (choices pos) = base := by decide +kernel
theorem matching : mirrors pos neg = true := by decide +kernel
theorem pos_valid : valid size pos = true := by decide +kernel
theorem pos_r : dot Row.r pos = dual := by decide +kernel
theorem pos_s : dot Row.s pos = 0 := by decide +kernel
theorem neg_valid : valid {k2} neg = true := by decide +kernel
theorem neg_r : dot Row.r neg = {h2} := by decide +kernel
theorem neg_s : dot Row.s neg = 0 := by decide +kernel

theorem optimum (a d : Int) (hd : 0 < d) (ys : List (List Int)) (hy : feasible pos ys) :
    d * dual ≤ size * total a d pos ys := by
  by_cases ha : 0 ≤ a
  · exact certified (by decide +kernel) ha (by omega) pos_valid hy pos_s pos_r
  · have mirror := flip_panel a d pos neg ys matching hy
    have hc := certified (a := -a) (d := d) (by decide +kernel) (by omega) (by omega)
      neg_valid mirror.1 neg_s neg_r
    rw [mirror.2] at hc
    unfold dual size
    omega

theorem attains : feasible pos (choices pos) ∧
    {d} * dual = size * total {a} {d} pos (choices pos) := by
  exact ⟨ordered_feasible _, by decide +kernel⟩

{bound}
#print axioms optimum
#print axioms attains
end {namespace}
"""


def discrete(groups):
    counts = Counter()
    for key, group in groups.items():
        counts[key[0]] += len(group)
    common = lcm(*counts.values())
    scale = common * len(counts) * 1000
    rows, gain = [], 0
    for key, group in groups.items():
        mult = common // counts[key[0]]
        costs = choice.matrix(group)
        value, picks, u, v = choice.certify(costs)
        gain -= value * mult
        block = []
        for i, f in enumerate(group):
            j = picks[i]
            opening, target = f.case.b.gaps[:2]
            gain += abs(target - f.base) * mult
            data = (opening, f.case.p.gaps[1], f.base, target, group[j].case.a.gaps[1], u[i], v[j])
            block.append("⟨" + ", ".join(str(x*mult) for x in data) + "⟩")
        rows.append("[" + ",\n ".join(block) + "]")
    table = ",\n".join(rows)
    print("choice upper bound in ms", Fraction(gain, scale))
    return f"""import Selector
namespace Discrete
open Selector
set_option maxRecDepth 16000
set_option maxHeartbeats 8000000
def rows : List Block := [{table}]
theorem dimensions : rows.length = 133 ∧ (rows.map List.length).sum = 509 := by
  decide +kernel
theorem witness : rows.all valid = true := by decide +kernel
theorem tight : feasible rows rows ∧ saving rows rows = {gain} := by
  exact ⟨attainable rows, by decide +kernel⟩
theorem below_two_ms (ys : List Block) (h : feasible rows ys) :
    saving rows ys < 2 * {scale} := by
  have hi := maximum rows ys witness h
  rw [tight.2] at hi
  omega
#print axioms tight
#print axioms below_two_ms
end Discrete
"""


def emit(folder, name, source):
    with (folder / f"{name}.lean").open("x", encoding="utf-8") as output:
        output.write(source)
