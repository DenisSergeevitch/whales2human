import TransferGuard

example : ∀ A B earlier registered tolerance G : Rat, earlier + tolerance ≤ A →
    A ≤ B + tolerance → B ≤ registered → registered - earlier ≤ G →
    0 ≤ B-earlier ∧ B-earlier ≤ G := TransferGuard.order

example : ∀ V D e G r s a t d : Rat, 0 ≤ V → V < 1450 → 0 ≤ r → r ≤ G →
    s = r+a-t → 1450*(t-a) ≤ d → 1450*(a-t) ≤ d →
    (d ≤ V*s+e ∨ d ≤ -V*s+e) → 1450*(V*G+e) ≤ (1450-V)*D →
    d ≤ D := TransferGuard.displacement

example : ∀ H H0 j Ri D R c : Rat, H0 ≤ H → 0 < H0 → 0 < j → H ≤ j*Ri →
    Ri ≤ R+D → 0 ≤ D → j*(H0*c+D) ≤ H0 → H*c ≤ R := TransferGuard.range

example : ∀ (floors : List (Rat × Bool)) (available : Rat) (f : Nat),
    (floors.filter (fun r => !r.2)).length ≤ f →
    (∀ r ∈ floors, r.2 = true → r.1 ≤ available) →
    (floors.filter (fun r => decide (available < r.1))).length ≤ f := TransferGuard.budget

#check TransferGuard.order
#check TransferGuard.displacement
#check TransferGuard.range
#check TransferGuard.budget
#print axioms TransferGuard.order
#print axioms TransferGuard.displacement
#print axioms TransferGuard.range
#print axioms TransferGuard.budget
