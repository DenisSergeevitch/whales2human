import RoleAudit

/- Compare complete types independently of the proof bodies. -/
open RoleAudit

example : ∀ (X Y : Type) (panels : List X) (faults : List Y)
    (w : X → Rat) (v : Y → Rat) (miss : X → Y → Rat) (charge k r : Rat),
    total panels w = 1 →
    (∀ p ∈ panels, 0 ≤ w p) →
    (∀ e ∈ faults, 0 ≤ v e) →
    (∀ p ∈ panels, charge ≤ k + total faults (fun e ↦ v e * miss p e)) →
    (∀ e ∈ faults, total panels (fun p ↦ w p * miss p e) ≤ r) →
    charge ≤ k + total faults v * r := RoleAudit.budget

example : ∀ k r : Rat, 20 * r ≤ 1 →
    (51 ≤ k + 53 * r → 48 < k) ∧ (54 ≤ k + 56 * r → 51 < k) :=
  RoleAudit.fivePercent

#check RoleAudit.budget
#check RoleAudit.fivePercent
#print axioms RoleAudit.budget
#print axioms RoleAudit.fivePercent
