import Std

/-!
The averaging step for finite randomized lists with rational probabilities.
A row is a list used on the all-agreement path. The graph, the pointwise
block inequalities and the empirical failure sets are checked separately.
-/
namespace RoleAudit

/-- Finite sum, retaining repetitions in either list. -/
def total {X : Type} : List X → (X → Rat) → Rat
  | [], _ => 0
  | x :: xs, f => f x + total xs f

private theorem mono {X : Type} (xs : List X) (f g : X → Rat)
    (h : ∀ x ∈ xs, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    have a := h x (by simp)
    have b := ih (fun y hy ↦ h y (by simp [hy]))
    simp only [total]
    grind

private theorem subscale {X : Type} (xs : List X) (w : X → Rat) (c : Rat) :
    total xs (fun x ↦ w x * c) = total xs w * c := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => simp [total, ih, Rat.add_mul]

private theorem distribute {X : Type} (xs : List X) (f g : X → Rat) (a : Rat) :
    total xs (fun x ↦ a * f x + g x) = a * total xs f + total xs g := by
  induction xs with
  | nil => simp [total, Rat.zero_add]
  | cons x xs ih =>
    simp only [total, ih]
    grind

private theorem transpose {X Y : Type} (xs : List X) (ys : List Y)
    (w : X → Rat) (v : Y → Rat) (miss : X → Y → Rat) :
    total xs (fun x ↦ w x * total ys (fun y ↦ v y * miss x y)) =
      total ys (fun y ↦ v y * total xs (fun x ↦ w x * miss x y)) := by
  induction xs with
  | nil =>
    simp only [total, Rat.mul_zero]
    induction ys with
    | nil => rfl
    | cons y ys ih => simp [total, ← ih, Rat.zero_add]
  | cons x xs ih =>
    simp only [total, ih]
    rw [← distribute]
    congr 1
    funext y
    grind

/-- If each panel obeys a block bound and each failure is missed with probability
at most r, the hard cap k must pay at least the charge less the risk allowance. -/
theorem budget (X Y : Type) (panels : List X) (faults : List Y)
    (w : X → Rat) (v : Y → Rat) (miss : X → Y → Rat) (charge k r : Rat)
    (mass : total panels w = 1) (hw : ∀ p ∈ panels, 0 ≤ w p)
    (hv : ∀ e ∈ faults, 0 ≤ v e)
    (pointwise : ∀ p ∈ panels, charge ≤ k + total faults (fun e ↦ v e * miss p e))
    (risk : ∀ e ∈ faults, total panels (fun p ↦ w p * miss p e) ≤ r) :
    charge ≤ k + total faults v * r := by
  have key : charge - k ≤ total faults v * r := by
    calc
      charge - k = total panels (fun p ↦ w p * (charge - k)) := by
        rw [subscale, mass, Rat.one_mul]
      _ ≤ total panels (fun p ↦ w p * total faults (fun e ↦ v e * miss p e)) := by
        apply mono
        intro p hp
        apply Rat.mul_le_mul_of_nonneg_left _ (hw p hp)
        have := pointwise p hp
        grind
      _ = total faults (fun e ↦ v e * total panels (fun p ↦ w p * miss p e)) :=
        transpose panels faults w v miss
      _ ≤ total faults (fun e ↦ v e * r) := by
        exact mono _ _ _ (fun e he ↦ Rat.mul_le_mul_of_nonneg_left (risk e he) (hv e he))
      _ = total faults v * r := subscale faults v r
  grind

/-- Two or three possible errors, respectively. The three-error bound is one-sided. -/
theorem fivePercent (k r : Rat) (risk : 20 * r ≤ 1) :
    (51 ≤ k + 53 * r → 48 < k) ∧ (54 ≤ k + 56 * r → 51 < k) := by
  grind

end RoleAudit
