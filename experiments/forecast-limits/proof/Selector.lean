import Std
/-!
A minimum-error certificate for the two-gap selector. Each row includes the donor
assigned by the solver and a pair of integer prices. Permuting the donor rows
preserves the total donor price, even for coincident gaps.
-/
namespace Selector

structure Row where
  opening : Int
  prior : Int
  context : Int
  target : Int
  cue : Int
  u : Int
  v : Int

abbrev Block := List Row

def dist (a b : Int) := if b ≤ a then a - b else b - a

def error (r c : Row) : Int :=
  let takePrior := dist r.prior c.cue < dist r.opening c.cue
  dist (if takePrior then r.prior else r.opening) r.target

def valid (b : Block) : Bool :=
  b.all fun r ↦ decide (r.u + r.v = error r r) &&
    b.all fun c ↦ decide (r.u + c.v ≤ error r c)

def cost (rows donors : Block) : Int := (List.zipWith error rows donors).sum

theorem price_sum {xs ys : Block} (h : xs.Perm ys) :
    (xs.map Row.v).sum = (ys.map Row.v).sum := by
  induction h with
  | nil => rfl
  | cons _ _ ih => simp only [List.map_cons, List.sum_cons, ih]
  | swap => simp only [List.map_cons, List.sum_cons]; omega
  | trans _ _ ih₁ ih₂ => exact ih₁.trans ih₂

theorem dual (rs cs : Block) (n : rs.length = cs.length)
    (h : ∀ r ∈ rs, ∀ c ∈ cs, r.u + c.v ≤ error r c) :
    (rs.map Row.u).sum + (cs.map Row.v).sum ≤ cost rs cs := by
  induction rs generalizing cs with
  | nil => cases cs <;> simp_all [cost]
  | cons r rs ih =>
    cases cs with
    | nil => simp at n
    | cons c cs =>
      have he := h r (by simp) c (by simp)
      have ht := ih cs (by simpa using n)
        (fun u hu v hv ↦ h u (by simp [hu]) v (by simp [hv]))
      simp only [cost, List.zipWith_cons_cons, List.map_cons, List.sum_cons] at *
      omega

theorem tight (rs : Block) (h : ∀ r ∈ rs, r.u + r.v = error r r) :
    cost rs rs = (rs.map Row.u).sum + (rs.map Row.v).sum := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    have he := h r (by simp)
    have ht := ih (fun u hu ↦ h u (by simp [hu]))
    simp only [cost, List.zipWith_cons_cons, List.map_cons, List.sum_cons] at *
    omega

theorem best {rs cs : Block} (ok : valid rs = true) (h : cs.Perm rs) :
    cost rs rs ≤ cost rs cs := by
  simp only [valid, List.all_eq_true, Bool.and_eq_true, decide_eq_true_eq] at ok
  rw [tight rs (fun r hr ↦ (ok r hr).1), ← price_sum h]
  exact dual rs cs h.length_eq.symm (fun r hr c hc ↦ (ok r hr).2 c (h.mem_iff.mp hc))

def feasible : List Block → List Block → Prop
  | [], [] => True
  | b :: bs, c :: cs => c.Perm b ∧ feasible bs cs
  | _, _ => False

def saving : List Block → List Block → Int
  | b :: bs, c :: cs =>
    (b.map fun r ↦ dist r.context r.target).sum - cost b c + saving bs cs
  | _, _ => 0

theorem maximum (bs cs : List Block) (ok : bs.all valid = true) (h : feasible bs cs) :
    saving bs cs ≤ saving bs bs := by
  induction bs generalizing cs with
  | nil => simp [saving]
  | cons b bs ih =>
    cases cs with
    | nil => simp [feasible] at h
    | cons c cs =>
      rw [feasible] at h
      rw [List.all_cons, Bool.and_eq_true] at ok
      have step := best ok.1 h.1
      have rest := ih cs ok.2 h.2
      rw [saving, saving]
      omega

theorem attainable (bs : List Block) : feasible bs bs := by
  induction bs with
  | nil => exact True.intro
  | cons b bs ih => exact ⟨List.Perm.refl _, ih⟩

end Selector
