import Std

/-!
Bound for the 35 retained rows on 1 April 2015. Inputs are absolute binary residuals
multiplied by 90. For y = 0 the residual equals q, for y = 1 it equals 1 - q. Each is
affine in the probability q. Thus mixtures of forecasts mix these residuals linearly.
The program audit.py checks these integer rows against S01. Lean checks the bound.
-/

namespace PrefixAudit

/-- Three nonnegative absolute errors, in the order baseline, P, combined. -/
structure Row where
  p : Int
  r : Int
  s : Int

/-- Error floor for a single forecast. -/
def best (x : Row) : Int := min x.p (min x.r x.s)

/-- An oracle may vary all three weights by observation. The denominator is common. -/
inductive Mix (d : Int) : List Row → List Int → Prop
| nil : Mix d [] []
| cons {x : Row} {xs : List Row} {es : List Int} (a b c : Int)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hs : a + b + c = d)
    (h : Mix d xs es) : Mix d (x :: xs) ((a*x.p + b*x.r + c*x.s) :: es)

/-- Total squared gain, with denominator 90² d² removed. -/
def total (d : Int) : List Row → List Int → Int
  | x :: xs, e :: es => (d*x.p)*(d*x.p) - e*e + total d xs es
  | _, _ => 0

/-- Sum of the best possible gains in units of 1/90². -/
def ceiling : List Row → Int
  | [] => 0
  | x :: xs => x.p*x.p - best x*best x + ceiling xs

/-- Even a hindsight mixture cannot beat a row's smallest binary error. -/
theorem bound {d : Int} {xs : List Row} {es : List Int} (hd : 0 < d)
    (h : Mix d xs es) (valid : ∀ x ∈ xs, 0 ≤ best x) :
    total d xs es ≤ ceiling xs * (d*d) := by
  induction h with
  | nil => simp [total, ceiling]
  | @cons x xs es a b c ha hb hc hs tail ih =>
    have a1 := Int.mul_le_mul_of_nonneg_left (Int.min_le_left x.p (min x.r x.s)) ha
    have b1 := Int.mul_le_mul_of_nonneg_left
      (Int.le_trans (Int.min_le_right x.p _) (Int.min_le_left x.r x.s)) hb
    have c1 := Int.mul_le_mul_of_nonneg_left
      (Int.le_trans (Int.min_le_right x.p _) (Int.min_le_right x.r x.s)) hc
    have lo : d * best x ≤ a*x.p + b*x.r + c*x.s := by
      rw [← hs, Int.add_mul, Int.add_mul]
      exact Int.add_le_add (Int.add_le_add a1 b1) c1
    have pos := Int.mul_nonneg (Int.le_of_lt hd) (valid x (by simp))
    have sq := Int.le_trans (Int.mul_le_mul_of_nonneg_left lo pos)
      (Int.mul_le_mul_of_nonneg_right lo (Int.le_trans pos lo))
    have rest := ih (fun v hv ↦ valid v (by simp [hv]))
    rw [total, ceiling]
    grind

/-- Selecting a best vertex on each row attains the ceiling with denominator one. -/
theorem attain (xs : List Row) :
    Mix 1 xs (xs.map best) ∧ total 1 xs (xs.map best) = ceiling xs := by
  induction xs with
  | nil => exact ⟨Mix.nil, rfl⟩
  | cons x xs ih =>
    constructor
    · have h : best x = x.p ∨ best x = x.r ∨ best x = x.s := by
        unfold best
        omega
      rcases h with h | h | h
      · simpa [h] using Mix.cons (x := x) 1 0 0 (by decide) (by decide) (by decide) rfl ih.1
      · simpa [h] using Mix.cons (x := x) 0 1 0 (by decide) (by decide) (by decide) rfl ih.1
      · simpa [h] using Mix.cons (x := x) 0 0 1 (by decide) (by decide) (by decide) rfl ih.1
    · simp [total, ceiling, ih.2]

/-- Repeated groups from the retained S01 records. -/
def data : List Row :=
  List.replicate 12 ⟨0, 0, 0⟩ ++ [⟨6, 5, 0⟩] ++
  List.replicate 12 ⟨6, 5, 5⟩ ++ List.replicate 3 ⟨12, 10, 10⟩ ++
  List.replicate 5 ⟨18, 15, 15⟩ ++
  [⟨24, 20, 20⟩] ++ [⟨42, 50, 50⟩]

/-- Explicit arithmetic for one fixed day. -/
theorem counts : data.length = 35 ∧ ceiling data = 971 ∧ data.all (fun x ↦ 0 ≤ best x) := by
  decide +kernel

/-- Every rational mixture falls strictly below an average gain of 1/200 on that day. -/
theorem below {d : Int} (hd : 0 < d) {es : List Int} (h : Mix d data es) :
    200 * total d data es < (data.length : Int) * 90 * 90 * (d*d) := by
  have z := bound hd h (by simpa [List.all_eq_true] using counts.2.2)
  rw [counts.2.1] at z
  rw [counts.1]
  have pos : 0 < d*d := Int.mul_pos hd hd
  omega

end PrefixAudit

#print axioms PrefixAudit.bound
#print axioms PrefixAudit.attain
#print axioms PrefixAudit.counts
#print axioms PrefixAudit.below
