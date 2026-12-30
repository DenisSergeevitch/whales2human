import Std

/-!
Precision limits for a fixed list of opportunities. Pressure and lag extraction,
the data bounds in each band and their physical interpretation are external.
The wait can take any value in a linearly ordered field.
-/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace RiseWarning

/-- M caps all hits. At least F alarms are compulsory and at most K
of those compulsory alarms can hit. Each extra hit costs another alarm. -/
def Counts (n h F M K : Nat) : Prop := h ≤ M ∧ F + h ≤ n + K

/-- Do not take the numerator from one selected set and the denominator from another. -/
theorem charge (n h F M K : Nat) (covered : Counts n h F M K)
    (capacity : 6*M + 5*K ≤ 5*F) : 11*h ≤ 5*n := by
  unfold Counts at covered
  omega

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R]
  [OrderedRing R]

/-- Nonnegative probability changes cannot improve a negative outcome. -/
theorem noGain (p q : R) (p0 : 0 ≤ p) (lift : p ≤ q) : p*p ≤ q*q := by
  have a := mul_nonneg (show 0 ≤ q-p by grind) (show 0 ≤ q+p by grind)
  grind

/-- For a positive outcome even knowing the answer only saves its existing loss. -/
theorem positive (p q : R) : (1-p)*(1-p) - (1-q)*(1-q) ≤ (1-p)*(1-p) := by
  by_cases up : q ≤ 1
  · have a := mul_nonneg (show 0 ≤ 1-q by grind) (show 0 ≤ 1-q by grind)
    grind
  · have a := mul_nonneg (show 0 ≤ q-1 by grind) (show 0 ≤ q-1 by grind)
    grind

/-- A feasible count of five hits in eleven alarms attains, but cannot beat, the limit. -/
theorem attained : 11 * (5 : Nat) = 5 * 11 ∧ 2 * (5 : Nat) < 11 := by decide

/-- Adjacent closed bands cover every real wait from 3 through 480 seconds,
including exact cutoffs. Each premise concerns that wait only. -/
theorem ceiling (u : R) (n h : Nat) (left : 3 ≤ u) (right : u ≤ 480)
    (c0 : 3 ≤ u → u ≤ 7 → Counts n h 306 177 85)
    (c1 : 7 ≤ u → u ≤ 9 → Counts n h 175 98 50)
    (c2 : 9 ≤ u → u ≤ 11 → Counts n h 103 59 29)
    (c3 : 11 ≤ u → u ≤ 12 → Counts n h 72 33 21)
    (c4 : 12 ≤ u → u ≤ 13 → Counts n h 50 24 13)
    (c5 : 13 ≤ u → u ≤ 15 → Counts n h 32 15 8)
    (c6 : 15 ≤ u → u ≤ 17 → Counts n h 17 9 6)
    (c7 : 17 ≤ u → u ≤ 22 → Counts n h 13 6 5)
    (c8 : 22 ≤ u → u ≤ 91 → Counts n h 10 5 4)
    (c9 : 91 ≤ u → u ≤ 127 → Counts n h 10 4 4)
    (c10 : 127 ≤ u → u ≤ 279 → Counts n h 10 5 4)
    (c11 : 279 ≤ u → u ≤ 480 → Counts n h 10 4 3) :
    11*h ≤ 5*n := by
  by_cases t0 : u ≤ 7
  · exact charge n h 306 177 85 (c0 left t0) (by decide)
  by_cases t1 : u ≤ 9
  · exact charge n h 175 98 50 (c1 (by grind) t1) (by decide)
  by_cases t2 : u ≤ 11
  · exact charge n h 103 59 29 (c2 (by grind) t2) (by decide)
  by_cases t3 : u ≤ 12
  · exact charge n h 72 33 21 (c3 (by grind) t3) (by decide)
  by_cases t4 : u ≤ 13
  · exact charge n h 50 24 13 (c4 (by grind) t4) (by decide)
  by_cases t5 : u ≤ 15
  · exact charge n h 32 15 8 (c5 (by grind) t5) (by decide)
  by_cases t6 : u ≤ 17
  · exact charge n h 17 9 6 (c6 (by grind) t6) (by decide)
  by_cases t7 : u ≤ 22
  · exact charge n h 13 6 5 (c7 (by grind) t7) (by decide)
  by_cases t8 : u ≤ 91
  · exact charge n h 10 5 4 (c8 (by grind) t8) (by decide)
  by_cases t9 : u ≤ 127
  · exact charge n h 10 4 4 (c9 (by grind) t9) (by decide)
  by_cases t10 : u ≤ 279
  · exact charge n h 10 5 4 (c10 (by grind) t10) (by decide)
  exact charge n h 10 4 3 (c11 (by grind) right) (by decide)


/-- Split the alarm table into hits and misses inside/outside the compulsory set. -/
theorem split (n h F M K forcedHits forcedMisses otherHits otherMisses : Nat)
    (events : h = forcedHits + otherHits)
    (total : n = forcedHits + forcedMisses + otherHits + otherMisses)
    (compulsory : F ≤ forcedHits + forcedMisses)
    (allCap : h ≤ M)
    (forcedCap : forcedHits ≤ K) : Counts n h F M K := by
  unfold Counts
  omega

/-- A nonnegative-weight forecast. Zero weight allows missing labels to be excluded. -/
structure Tick (R : Type) [Field R] [LE R] where
  w : R
  p : R
  q : R
  up : Bool
  hit : Bool
  weight : 0 ≤ w
  base : 0 ≤ p
  lift : p ≤ q
  fixed : up = false → q = p

def saving (s : Tick R) : R :=
  let y : R := if s.hit then 1 else 0
  s.w * ((y-s.p)*(y-s.p) - (y-s.q)*(y-s.q))

def room (s : Tick R) : R :=
  if s.up && s.hit then s.w * ((1-s.p)*(1-s.p)) else 0

theorem one (s : Tick R) : saving s ≤ room s := by
  have w := s.weight
  cases a : s.up with
  | false =>
    have f := s.fixed a
    simp [saving, room, a, f]
    grind
  | true =>
    cases y : s.hit with
    | true =>
      have v := positive s.p s.q
      have g := mul_nonneg w (show 0 ≤ (1-s.p)*(1-s.p) -
        ((1-s.p)*(1-s.p) - (1-s.q)*(1-s.q)) by grind)
      simp only [saving, room, a, y, Bool.true_and, if_true]
      grind
    | false =>
      have v := noGain s.p s.q s.base s.lift
      have g := mul_nonneg w (show 0 ≤ s.q*s.q - s.p*s.p by grind)
      simp only [saving, room, a, y, Bool.true_and, Bool.false_eq_true, if_false]
      grind

def total (f : Tick R → R) : List (Tick R) → R
  | [] => 0
  | t :: ts => f t + total f ts

/-- No independence assumptions. The baseline and eligibility are fixed. -/
theorem limit (data : List (Tick R)) : total saving data ≤ total room data := by
  induction data with
  | nil => simp only [total, le_refl]
  | cons a xs ih =>
    have step := one a
    simp only [total]
    grind

end RiseWarning
