import Std

/-! Finite identities used by the Brier calculation. All inputs have a
common denominator cleared. No theorem below assumes independence of rows.
The input extraction, continuous fits and numerical bounds are separate. -/

namespace RiskAudit

/-- Twice the linear term minus the square. -/
def improvement (e a : Int) : Int := e * e - (e - a) * (e - a)

theorem gain (e a : Int) : improvement e a = 2 * a * e - a * a := by
  unfold improvement
  grind

/-- The two directions of adjustment are u·d and −v·d.
    For the standard split, v = (7/8)w₀ and u = w₁. -/
theorem factor (e d u v : Int) :
    improvement e (u*d) - improvement e (-v*d) =
      (u+v) * (2*e*d - (u-v)*d*d) := by
  unfold improvement
  grind

/-- At fixed u,v, exchange one low and one high in the same block. -/
theorem prefer (e d f g u v : Int) (pos : 0 ≤ u + v)
    (order : 2*f*g - (u-v)*g*g ≤ 2*e*d - (u-v)*d*d) :
    improvement f (u*g) + improvement e (-v*d) ≤
    improvement f (-v*g) + improvement e (u*d) := by
  have h := Int.mul_le_mul_of_nonneg_left order pos
  rw [← factor, ← factor] at h
  omega

/-- Proof of optimality at an interior weight via the square remainder. -/
theorem quadratic (a b t : Int) :
    a*a - b * (2*a*t-b*t*t) = (a-b*t)*(a-b*t) := by
  grind

theorem upper (a b t : Int) : b*(2*a*t-b*t*t) ≤ a*a := by
  have hn : 0 ≤ (a-b*t)*(a-b*t) := by
    by_cases ht : 0 ≤ a-b*t
    · exact Int.mul_nonneg ht ht
    · have hl : a-b*t ≤ 0 := by omega
      exact Int.mul_nonneg_of_nonpos_of_nonpos hl hl
  have h := quadratic a b t
  omega

inductive OnTime : List Nat → List Nat → Prop where
  | nil : OnTime [] []
  | cons {d t : Nat} {ds ts : List Nat} :
    d ≤ t → OnTime ds ts → OnTime (d :: ds) (t :: ts)

theorem before {ds ts : List Nat} (h : OnTime ds ts) : ds.sum ≤ ts.sum := by
  induction h with
  | nil => exact Nat.le_refl _
  | cons _ _ ih => simp only [List.sum_cons]; omega

theorem tight {ds ts : List Nat} (h : OnTime ds ts) (e : ds.sum = ts.sum) :
    ds = ts := by
  induction h with
  | nil => rfl
  | @cons i j is js h1 h2 ih =>
    have le := before h2
    simp only [List.sum_cons] at e
    have he : i = j := by omega
    have ht : is.sum = js.sum := by omega
    rw [he, ih ht]

/-- Applies when physical release checks force donor ranks ≤ target ranks. -/
theorem no_change {ds ts : List Nat} (h : OnTime ds ts) (p : ds.Perm ts) :
    ds = ts := tight h p.sum_nat

/-- Affine dominance follows by checking both endpoints of a segment. -/
theorem inside (a b c d u v : Int) (ha : a ≤ b) (hc : c ≤ d) (hu : 0 ≤ u) (hv : 0 ≤ v) :
    u*a + v*c ≤ u*b + v*d := by
  exact Int.add_le_add (Int.mul_le_mul_of_nonneg_left ha hu)
    (Int.mul_le_mul_of_nonneg_left hc hv)

end RiskAudit

#print axioms RiskAudit.gain
#print axioms RiskAudit.factor
#print axioms RiskAudit.prefer
#print axioms RiskAudit.quadratic
#print axioms RiskAudit.upper
#print axioms RiskAudit.no_change
#print axioms RiskAudit.inside
