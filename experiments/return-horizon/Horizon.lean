import Std

/-!
A probability forecast can move a fraction a toward a second forecast.
At each horizon we may choose a different a. A single distribution of
horizons is used on both dates. These algebraic implications take the
empirical coefficient inequalities as hypotheses.
-/
namespace Horizon

def move (a g d : Rat) : Rat := a*g + a*(1-a)*d

theorem brier (p q y a : Rat) :
    (p-y)*(p-y) - (p+a*(q-p)-y)*(p+a*(q-p)-y) =
      move a ((p-y)*(p-y) - (q-y)*(q-y)) ((p-q)*(p-q)) := by
  unfold move
  grind

theorem flip (p q : Rat) :
    ((p-1)*(p-1)-(q-1)*(q-1)) - (p*p-q*q) = 2*(q-p) := by
  grind

theorem square (x : Rat) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have := Rat.mul_nonneg hn hn
    grind

theorem point (a g d u : Rat) (ha : 0 ≤ a) (hb : a ≤ 1) (hd : 0 ≤ d)
    (h₀ : d ≤ 4*u) (h₁ : 4*g+d ≤ 4*u) : move a g d ≤ u := by
  have p := Rat.mul_nonneg ha (show 0 ≤ 4*u-(4*g+d) by grind)
  have q := Rat.mul_nonneg (show 0 ≤ 1-a by grind) (show 0 ≤ 4*u-d by grind)
  have r := Rat.mul_nonneg hd (square (2*a-1))
  unfold move
  grind

structure Row where
  weight : Rat
  amount : Rat
  g : Rat
  h : Rat
  d : Rat
  e : Rat

def Valid (u : Rat) (s : Row) : Prop :=
  0 ≤ s.weight ∧ 0 ≤ s.amount ∧ s.amount ≤ 1 ∧ 0 ≤ s.d+s.e ∧
    s.d+s.e ≤ 8*u ∧ 4*(s.g+s.h)+(s.d+s.e) ≤ 8*u

def first (s : Row) : Rat := move s.amount s.g s.d

def second (s : Row) : Rat := move s.amount s.h s.e

def total (f : Row → Rat) : List Row → Rat
  | [] => 0
  | s::tail => s.weight * f s + total f tail

theorem rowBound (s : Row) (u : Rat) (v : Valid u s) :
    s.weight * first s + s.weight * second s ≤ 2*u*s.weight := by
  obtain ⟨hw,ha,hb,hd,h₀,h₁⟩ := v
  have h := point s.amount (s.g+s.h) (s.d+s.e) (2*u) ha hb hd (by grind) (by grind)
  have h' : 0 ≤ 2*u-(first s+second s) := by
    unfold first second
    unfold move at *
    grind
  have := Rat.mul_nonneg hw h'
  grind

theorem summed (xs : List Row) (u : Rat) (v : ∀ s ∈ xs, Valid u s) :
    total first xs + total second xs ≤ 2*u*total (fun _ => 1) xs := by
  induction xs with
  | nil =>
    simp only [total]
    grind
  | cons s xs ih =>
    have a := rowBound s u (v s (by simp))
    have b := ih (by
      intro t ht
      exact v t (List.mem_cons_of_mem _ ht))
    simp only [total]
    grind

theorem ceiling (xs : List Row) (u : Rat) (v : ∀ s ∈ xs, Valid u s)
    (mass : total (fun _ => 1) xs = 1) :
    total first xs ≤ u ∨ total second xs ≤ u := by
  have := summed xs u v
  rw [mass] at this
  grind

/-- The endpoint factor has expectation at most one if its slope
opposes the difference between true and comparison probability. -/
theorem safeFactor (p q t f₀ f₁ : Rat)
    (h₀ : (1-p)*f₀ = 1-q) (h₁ : p*f₁ = q)
    (side : (t-p)*(f₁-f₀) ≤ 0) :
    (1-t)*f₀ + t*f₁ ≤ 1 := by
  grind

end Horizon
