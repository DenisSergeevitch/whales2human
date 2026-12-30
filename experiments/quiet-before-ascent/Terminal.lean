import Std

/-!
A conditional certificate on the 55 terminal onsets. Prices come from the
raw-data audit, not from Lean. Non-overlap within each tag makes each paid
mark chargeable to at most one of these 55 onsets.
-/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace Terminal

def fees : List Nat := [
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  21, 22, 22, 23, 28, 28, 29, 30, 31, 31, 31, 33, 33, 35, 35,
  36, 36, 37, 37, 37, 37, 39, 40, 40, 41, 41, 41, 42, 44, 45,
  45, 45, 46, 46, 48, 49, 50, 63]

def debt (u : Nat) : List Nat → Nat
  | [] => 0
  | c :: cs => u - c + debt u cs

def successes : List (Nat × Bool) → Nat
  | [] => 0
  | (_, yes) :: cs => (if yes then 1 else 0) + successes cs

def bill : List (Nat × Bool) → Nat
  | [] => 0
  | (v, yes) :: cs => (if yes then v else 0) + bill cs

/-- The total shortage at a test price can be spent only once. -/
theorem discount (u : Nat) (s : List (Nat × Bool)) :
    u * successes s ≤ bill s + debt u (s.map Prod.fst) := by
  induction s with
  | nil => simp [successes, bill, debt]
  | cons p ps ih =>
    obtain ⟨v, b⟩ := p
    cases b <;> simp [successes, bill, debt, Nat.mul_add] <;> omega

theorem values : fees.length = 55 ∧ debt 31 fees = 572 ∧
    (fees.take 28).sum = 296 := by decide

/-- Sorting the supplied prices does not restrict which flags may be true. -/
theorem underBudget (s : List (Nat × Bool)) (prices : s.map Prod.fst = fees)
    (budget : bill s ≤ 295) : 2 * successes s < 55 := by
  have h := discount 31 s
  rw [prices, values.2.1] at h
  omega

/-- Number of failures by disjoint six-mark group. -/
def intact : List Nat → Nat
  | [] => 0
  | n :: ns => (if n = 0 then 1 else 0) + intact ns

theorem losses (f : List Nat) : f.length ≤ intact f + f.sum := by
  induction f with
  | nil => simp [intact]
  | cons n ns ih =>
    by_cases z : n = 0 <;> simp [intact, z] <;> omega

theorem seven (bad : List Nat) (targets : Nat)
    (checked : bad.length = 35) (failures : bad.sum ≤ 7)
    (excluded : targets + intact bad ≤ 55) : 2*targets < 55 := by
  have h := losses bad
  omega

/-- Count the loss of all confirmations on one date. The 55 targets stay fixed. -/
theorem dateLoss (lost possible : Nat) (cap : lost ≤ 7)
    (covered : possible + 35 ≤ 55 + lost) : 2 * possible < 55 := by omega

/-- vivogf's capacity argument. Four dates together can cover at most 14 starts.
Losing each of the other three dates must still leave 28 covered. -/
theorem dateBudget (a b c small n checks : Nat) (total : n = a + b + c + small)
    (capacity : small ≤ 14) (dropA : 28 + a ≤ n) (dropB : 28 + b ≤ n)
    (dropC : 28 + c ≤ n) (disjointChecks : 6 * n ≤ checks) :
    35 ≤ n ∧ 210 ≤ checks := by omega

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R]
  [IsLinearOrder R] [OrderedRing R]

/-- A mark cannot witness both of two probes spaced at least 30 seconds apart. -/
theorem disjoint (t u x : R) (apart : t+30 ≤ u)
    (left : x ≤ t) (right : u-30 < x) : False := by grind

/-- The true time y may differ by a second from recorded time x. -/
def secure (x t : R) : Prop := ∀ y : R, x-1 ≤ y → y ≤ x+1 → t-30 < y ∧ y ≤ t

theorem point (x t : R) (a : x+1 ≤ t) (b : t < x+29) :
    secure x t := by unfold secure; grind

/-- No quiet cutoff anywhere in the 150-second span. All six marks are
assumed genuine. Cross-check these inequalities on the private selection. -/
theorem chain (x₁ x₂ x₃ x₄ x₅ x₆ a t : R)
    (first : x₁+1 ≤ a) (b : x₂ ≤ x₁+28) (c : x₃ ≤ x₂+28)
    (d : x₄ ≤ x₃+28) (e : x₅ ≤ x₄+28) (f : x₆ ≤ x₅+28)
    (last : a+150 < x₆+29) (lo : a ≤ t) (hi : t ≤ a+150) :
    secure x₁ t ∨ secure x₂ t ∨ secure x₃ t ∨
    secure x₄ t ∨ secure x₅ t ∨ secure x₆ t := by
  by_cases h₁ : t < x₁+29
  · exact Or.inl (point _ _ (by grind) h₁)
  right
  by_cases h₂ : t < x₂+29
  · exact Or.inl (point _ _ (by grind) h₂)
  right
  by_cases h₃ : t < x₃+29
  · exact Or.inl (point _ _ (by grind) h₃)
  right
  by_cases h₄ : t < x₄+29
  · exact Or.inl (point _ _ (by grind) h₄)
  right
  by_cases h₅ : t < x₅+29
  · exact Or.inl (point _ _ (by grind) h₅)
  exact Or.inr (point _ _ (by grind) (by grind))

end Terminal
