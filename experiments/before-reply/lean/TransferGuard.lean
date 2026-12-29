import Std

/-!
Range transfer from earlier acoustic detections. Times in seconds and ranges
in metres. The input inequalities concern travel times, speed, and the chosen
angle or range constraints. No input is a probabilistic independence claim.
-/
namespace TransferGuard

/-- A late target arrival can still upper-bound the difference of the true
fastest arrivals, provided the earlier witness predates the earliest possible
response by the indicated allowance. -/
theorem order (A B earlier registered tolerance G : Rat)
    (anchor : earlier + tolerance ≤ A) (response : A ≤ B + tolerance)
    (late : B ≤ registered) (measured : registered-earlier ≤ G) :
    0 ≤ B-earlier ∧ B-earlier ≤ G := by
  grind

/-- Both signs of the emission gap are covered. Arrival order need not
imply emission order. The two motion inequalities express an absolute value. -/
theorem displacement (V D e G r s a t d : Rat)
    (speed : 0 ≤ V) (sub : V < 1450)
    (nonneg : 0 ≤ r) (later : r ≤ G)
    (difference : s = r+a-t)
    (outbound : 1450*(t-a) ≤ d) (inbound : 1450*(a-t) ≤ d)
    (motion : d ≤ V*s+e ∨ d ≤ -V*s+e)
    (envelope : 1450*(V*G+e) ≤ (1450-V)*D) : d ≤ D := by
  by_cases good : d ≤ D
  · exact good
  · have upper := Rat.mul_nonneg speed (show 0 ≤ 1450*G+d-1450*s by grind)
    have lower := Rat.mul_nonneg speed (show 0 ≤ 1450*G+d+1450*s by grind)
    have := Rat.mul_pos (show 0 < 1450-V by grind) (show 0 < d-D by grind)
    grind

/-- If H≤j Ri for the earlier range, a displacement envelope D and an
independent lower depth H0 imply R≥H c for any c≤1/j-D/H0. -/
theorem range (H H0 j Ri D R c : Rat) (height : H0 ≤ H) (pos : 0 < H0)
    (slope : 0 < j) (old : H ≤ j*Ri) (move : Ri ≤ R+D)
    (nonneg : 0 ≤ D) (lower : j*(H0*c+D) ≤ H0) : H*c ≤ R := by
  by_cases success : H*c ≤ R
  · exact success
  · have m1 := Rat.mul_nonneg (show 0 ≤ H0 by grind) (show 0 ≤ j*Ri-H by grind)
    have m2 := Rat.mul_nonneg (show 0 ≤ H by grind) (show 0 ≤ H0-j*(H0*c+D) by grind)
    have m3 := Rat.mul_nonneg (Rat.mul_nonneg (show 0 ≤ j by grind) nonneg)
      (show 0 ≤ H-H0 by grind)
    have m4 := Rat.mul_nonneg (show 0 ≤ j*H0 by exact Rat.le_of_lt (Rat.mul_pos slope pos))
      (show 0 ≤ R+D-Ri by grind)
    have := Rat.mul_pos (Rat.mul_pos slope pos) (show 0 < H*c-R by grind)
    grind

/-- Every candidate is retained, including duplicates and zero lower bounds.
If a putative response is possible then every floor above the available
time would consume one bad association from the budget. -/
theorem budget (floors : List (Rat × Bool)) (available : Rat) (f : Nat)
    (limit : (floors.filter (fun r => !r.2)).length ≤ f)
    (response : ∀ r ∈ floors, r.2 = true → r.1 ≤ available) :
    (floors.filter (fun r => decide (available < r.1))).length ≤ f := by
  have count : (floors.filter (fun r => decide (available < r.1))).length ≤
      (floors.filter (fun r => !r.2)).length := by
    clear limit
    induction floors with
    | nil => simp
    | cons r tail ih =>
      have here := response r (by simp)
      have k := ih (by intro item h; exact response item (by simp [h]))
      cases hit : r.2 with
      | false =>
        by_cases z : available < r.1
        · simpa [List.filter_cons, hit, z] using k
        · simpa [List.filter_cons, hit, z] using (Nat.le_succ_of_le k)
      | true =>
        have z : ¬available < r.1 := by have := here hit; grind
        simpa [List.filter_cons, hit, z] using k
  exact Nat.le_trans count limit

end TransferGuard
