import Std

/-! Finite audit for a closed inventory of local cue slots.
Indices are ranks of *decision times*, not marks of individual identity.
The constraints on each recording are checked outside this file.
-/

namespace CueAudit

inductive Admissible : List Nat → List Nat → Prop where
  | nil : Admissible [] []
  | cons {i t : Nat} {is ts : List Nat} :
      i ≤ t → Admissible is ts → Admissible (i :: is) (t :: ts)

theorem sum_bound {is ts : List Nat} (h : Admissible is ts) : is.sum ≤ ts.sum := by
  induction h with
  | nil => exact Nat.le_refl _
  | cons hij _ ih => simp only [List.sum_cons]; omega

theorem tight {is ts : List Nat} (h : Admissible is ts)
    (hs : is.sum = ts.sum) : is = ts := by
  induction h with
  | nil => rfl
  | @cons i t is ts hi ht ih =>
    have hb := sum_bound ht
    simp only [List.sum_cons] at hs
    have hi' : i = t := by omega
    have ht' : is.sum = ts.sum := by omega
    rw [hi', ih ht']

/-- Every on-time bijection preserves the original pairings, group by group. -/
theorem unique_assignment {is ts : List Nat} (p : is.Perm ts) (h : Admissible is ts) :
    is = ts := tight h p.sum_nat

/-- Any genuine reassignment spends a later cue on at least one earlier target. -/
theorem change_requires_future {is ts : List Nat} (p : is.Perm ts) (hne : is ≠ ts) :
    ¬ Admissible is ts := fun h => hne (unique_assignment p h)

/-- Equal inventory is essential. A repeated past cue need not be the current one. -/
theorem reuse : Admissible [0, 0] [0, 1] ∧ [0, 0] ≠ [0, 1] := by
  constructor
  · exact .cons (by decide) (.cons (by decide) .nil)
  · decide

/-- The upper bound obtained by independent layer maxima remains valid
    without assuming that the maximizing decisions are mutually compatible. -/
inductive BoundedLayers : List Int → List Int → Prop where
  | nil : BoundedLayers [] []
  | cons {x y : Int} {xs ys : List Int} :
      x ≤ y → BoundedLayers xs ys → BoundedLayers (x :: xs) (y :: ys)

theorem aggregate_upper {xs ys : List Int} (h : BoundedLayers xs ys) :
    xs.sum ≤ ys.sum := by
  induction h with
  | nil => exact Int.le_refl _
  | cons h _ ih => simp only [List.sum_cons]; omega

/-- For equal weights the best sum of k active slopes in {−1,0,1} uses
    the positives first, then zeros, then any necessary negatives.
    p,m are counts of positive and negative slopes selected by any assignment,
    pos,zero are total available counts in the block. -/
theorem best_k_slopes (p m k pos zero : Int)
    (hp : p ≤ pos) (hk : p ≤ k) (hm : 0 ≤ m) (hz : k - p - m ≤ zero) :
    p - m ≤ min k pos - max 0 (k - pos - zero) := by
  omega

/-- A two-pair exchange under absolute loss. Applies to residuals when
    no row-dependent clipping is made. -/
def dist (x r : Int) : Int := max (x-r) (r-x)

theorem rearrangement (u v r s : Int) (hu : u ≤ v) (hr : r ≤ s) :
    dist u r + dist v s ≤ dist u s + dist v r := by
  unfold dist
  omega

/- For a fixed cut on the cue axis, each edge sends an active (high)
   or inactive cue from a donor slot to a target slot. -/
structure Edge where
  src : Nat
  dst : Nat
  high : Bool

def inside (t i : Nat) : Int := if i ≤ t then 1 else 0

def flux (t : Nat) (e : Edge) : Int := inside t e.dst - inside t e.src

def highFlux (t : Nat) (e : Edge) : Int := if e.high then flux t e else 0

def late (e : Edge) : Int := if e.dst < e.src then 1 else 0

theorem one_edge (t : Nat) (e : Edge) : flux t e ≤ late e := by
  unfold flux inside late
  split <;> split <;> split <;> omega

theorem perm_int {x y : List Int} (p : x.Perm y) : x.sum = y.sum := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp only [List.sum_cons]; omega
  | swap => simp only [List.sum_cons]; omega
  | trans _ _ ih1 ih2 => exact ih1.trans ih2

theorem drift_identity (xs : List Edge) (u : Nat) :
    (xs.map (flux u)).sum =
    ((xs.map Edge.dst).map (inside u)).sum - ((xs.map Edge.src).map (inside u)).sum := by
  induction xs with
  | nil => rfl
  | cons e l ih =>
    simp only [List.map_cons, List.sum_cons]
    unfold flux at *
    omega

theorem drift_bound (xs : List Edge) (t u : Nat) :
    (xs.map (highFlux t)).sum - (xs.map (highFlux u)).sum +
    (xs.map (flux u)).sum ≤ (xs.map late).sum := by
  induction xs with
  | nil => simp
  | cons e l ih =>
    have key : highFlux t e - highFlux u e + flux u e ≤ late e := by
      have h1 := one_edge t e
      have h2 := one_edge u e
      unfold highFlux
      split <;> omega
    simp only [List.map_cons, List.sum_cons]
    omega

/-- For *any* two chronological prefixes, the difference in excess
    high assignments is at most the total number of future donors.
    This is the necessary prefix-range test used in the budget DP. -/
theorem prefix_range (xs : List Edge) (t u : Nat)
    (h : (xs.map Edge.dst).Perm (xs.map Edge.src)) :
    (xs.map (highFlux t)).sum - (xs.map (highFlux u)).sum ≤ (xs.map late).sum := by
  have hp := perm_int (h.map (inside u))
  have hf := drift_identity xs u
  have hb := drift_bound xs t u
  omega

/-- An oracle certified only by membership in the permutation class
    cannot use information about the input matching. The proposition P
    can include a shared curve, the other blocks and the scoring rule. -/
theorem shuffle_invariance {α : Type} {x y : List α} (p : x.Perm y)
    (P : List α → Prop) :
    (∃ z, z.Perm x ∧ P z) ↔ (∃ z, z.Perm y ∧ P z) := by
  constructor
  · rintro ⟨z, h, good⟩
    exact ⟨z, h.trans p, good⟩
  · rintro ⟨z, h, good⟩
    exact ⟨z, h.trans p.symm, good⟩

end CueAudit

#print axioms CueAudit.unique_assignment
#print axioms CueAudit.change_requires_future
#print axioms CueAudit.reuse
#print axioms CueAudit.aggregate_upper
#print axioms CueAudit.best_k_slopes
#print axioms CueAudit.rearrangement
#print axioms CueAudit.prefix_range
#print axioms CueAudit.shuffle_invariance
