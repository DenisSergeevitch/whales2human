import Std
/-! A finite resolution limit. This proof uses Lean's standard library only. -/
namespace Whale

/-- Every positive block of size n supplies n raw cyclic shifts. -/
theorem block_cube (n : Nat) : n ^ 3 ≤ 3 ^ n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases small : n < 5
    · have tab : ∀ i : Fin 5, i.val ^ 3 ≤ 3 ^ i.val := by decide
      exact tab ⟨n, small⟩
    let k := n - 3
    have hk : n = k + 3 := by unfold k; omega
    have hm : n ≤ 3 * k := by unfold k; omega
    have h := ih k (by omega)
    calc
      n ^ 3 ≤ (3 * k) ^ 3 := Nat.pow_le_pow_left hm _
      _ = 3 ^ 3 * k ^ 3 := Nat.mul_pow _ _ _
      _ ≤ 3 ^ 3 * 3 ^ k := Nat.mul_le_mul_left _ h
      _ = 3 ^ n := by rw [← Nat.pow_add]; congr 1; omega

theorem product_cube (ns : List Nat) : ns.prod ^ 3 ≤ 3 ^ ns.sum := by
  induction ns with
  | nil => decide
  | cons n ns ih =>
    rw [List.prod_cons, List.sum_cons, Nat.mul_pow, Nat.pow_add]
    exact Nat.mul_le_mul (block_cube n) ih

theorem at_most_eighteen (ns : List Nat) (h : ns.sum ≤ 8) : ns.prod ≤ 18 := by
  have bound := Nat.le_trans (product_cube ns) (Nat.pow_le_pow_right (by decide : 0 < 3) h)
  apply Classical.byContradiction
  intro bad
  have big := Nat.pow_le_pow_left (show 19 ≤ ns.prod by omega) 3
  have contradiction : 19 ^ 3 ≤ (3 : Nat) ^ 8 := Nat.le_trans big bound
  exact (by decide : ¬ 19 ^ 3 ≤ (3 : Nat) ^ 8) contradiction

/-- No one-sided exact tail with at least the observed transformation can be ≤ 1/20. -/
theorem need_nine (ns : List Nat) (r : Nat) (identity : 1 ≤ r)
    (passes : 20 * r ≤ ns.prod) : 9 ≤ ns.sum := by
  apply Classical.byContradiction
  intro bad
  have := at_most_eighteen ns (by omega)
  omega

/-- Lists of local losses relative to each block minimum, in nonnegative units. -/
def sums : List (List Nat) → List Nat
  | [] => [0]
  | b :: bs => b.flatMap fun i ↦ (sums bs).map fun j ↦ i + j

theorem length_sums (bs : List (List Nat)) :
    (sums bs).length = (bs.map List.length).prod := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    simp only [sums, List.map_cons, List.prod_cons]
    induction b with
    | nil => simp
    | cons c b hb =>
      rw [List.flatMap_cons, List.length_append, List.length_map, hb, List.length_cons]
      rw [Nat.succ_mul, ih, Nat.add_comm]

/-- A tie at the global optimum requires a tie in every component. -/
theorem zero_count (bs : List (List Nat)) :
    (sums bs).count 0 = (bs.map fun b ↦ b.count 0).prod := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    simp only [sums, List.map_cons, List.prod_cons]
    induction b with
    | nil => simp
    | cons c b hb =>
      rw [List.flatMap_cons, List.count_append, hb, List.count_cons]
      cases c with
      | zero => simp [ih, Nat.succ_mul, Nat.add_comm]
      | succ c =>
        have h : 0 ∉ (sums bs).map (fun j ↦ c.succ + j) := by
          simp only [List.mem_map, not_exists, not_and]
          intro j _
          omega
        rw [List.count_eq_zero_of_not_mem h]
        simp

/-- A concrete design with one hit and two misses per three cyclic placements. -/
def triple : List (List Nat) := [[0,1,1], [0,1,1], [0,1,1]]

theorem nine_witness :
    (triple.map List.length).sum = 9 ∧
    (sums triple).length = 27 ∧ (sums triple).count 0 = 1 ∧
    20 * (sums triple).count 0 ≤ (sums triple).length := by decide +kernel

/-- Upper-tail resolution for the actual 2 / 3 / 1 split, even if labels were free. -/
theorem three_dates (r : Nat) (h : 0 < r) :
    ([2,3,1] : List Nat).prod < 20 * r := by
  have eq : ([2,3,1] : List Nat).prod = 6 := by decide
  omega

/-- At p=1/22 and q=2/23 one correctly boosted case out of three clears 0.01.
    The unboosted baseline on an all-zero panel has less loss than this threshold. -/
theorem score_witness :
    let p : Rat := 1 / 22
    let q : Rat := 2 * p / (1 + p)
    q = 2 / 23 ∧ (1 - p)^2 - (1 - q)^2 > 3 / 100 ∧ p^2 < 1 / 100 := by
  decide +kernel

end Whale
