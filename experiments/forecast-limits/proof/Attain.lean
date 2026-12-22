import Std
/-!
# Attainability for fixed binary gates

All quantities are exact rationals. Rows and transformations are lists, so repetitions count.
An assignment is just a Boolean function on row indices. No exchangeability is assumed.
-/
namespace Whale

variable {ι : Type}

def loss (p : Rat) (y : Bool) : Rat := (p - if y then 1 else 0)^2

def inc (p q : Rat) (y : Bool) : Rat := loss p y - loss q y

theorem brier_le (p q : Rat) (y : Bool) : inc p q y ≤ loss p y := by
  have sq (r : Rat) : 0 ≤ r ^ 2 := by
    by_cases h : r ≤ 0
    · have t := Rat.mul_nonneg (a := -r) (b := -r) (by grind) (by grind)
      grind
    · have t := Rat.mul_nonneg (a := r) (b := r) (by grind) (by grind)
      grind
  unfold inc
  have h : 0 ≤ loss q y := sq _
  grind

theorem brier_mono {p q : Rat} (h : p ≤ q) : inc p q false ≤ inc p q true := by
  simp only [inc, loss, Bool.false_eq_true, ↓reduceIte]
  grind

theorem brier_strict {p q : Rat} (hp : 0 ≤ p) (hq : q ≤ 1) (h : p < q) :
    inc p q false < 0 ∧ 0 < inc p q true := by
  have h₀ := Rat.mul_pos (a := q - p) (b := q + p) (by grind) (by grind)
  have h₁ := Rat.mul_pos (a := q - p) (b := 2 - q - p) (by grind) (by grind)
  simp only [inc, loss, Bool.false_eq_true, ↓reduceIte]
  constructor <;> grind

/-- Changes already include weights. Slow rows use the baseline. -/
def gain (I : List ι) (c : ι → Bool → Rat) (x y : ι → Bool) : Rat :=
  (I.map fun i ↦ if x i then c i (y i) else 0).sum

/-- The observed gain minus the gain under a competing assignment. -/
def lead (I : List ι) (c : ι → Bool → Rat) (x z y : ι → Bool) : Rat :=
  gain I c x y - gain I c z y

theorem gain_max (I : List ι) (c : ι → Bool → Rat) (x y : ι → Bool)
    (hc : ∀ i, c i false ≤ c i true) : gain I c x y ≤ gain I c x x := by
  induction I with
  | nil => simp [gain]
  | cons i I ih =>
    have ht := hc i
    simp only [gain, List.map_cons, List.sum_cons] at *
    cases hx : x i <;> cases hy : y i <;> simp <;> grind

theorem lead_max (I : List ι) (c : ι → Bool → Rat) (x z y : ι → Bool)
    (hc : ∀ i, c i false ≤ c i true) : lead I c x z y ≤ lead I c x z x := by
  induction I with
  | nil => simp [lead, gain]
  | cons i I ih =>
    have ht := hc i
    simp only [lead, gain, List.map_cons, List.sum_cons] at *
    cases hx : x i <;> cases hz : z i <;> cases hy : y i <;> simp <;> grind

/-- Count upper-tail comparisons. A tolerance can include near ties. -/
def tail (I : List ι) (c : ι → Bool → Rat) (x y : ι → Bool)
    (Z : List (ι → Bool)) (eps : Rat) : Nat :=
  Z.countP fun z ↦ decide (lead I c x z y ≤ eps)

theorem tail_min (I : List ι) (c : ι → Bool → Rat) (x y : ι → Bool)
    (Z : List (ι → Bool)) (eps : Rat) (hc : ∀ i, c i false ≤ c i true) :
    tail I c x x Z eps ≤ tail I c x y Z eps := by
  induction Z with
  | nil => simp [tail]
  | cons z Z ih =>
    have h := lead_max I c x z y hc
    simp only [tail, List.countP_cons, decide_eq_true_eq] at *
    split <;> split <;> grind

/-- Attainability of a gain, arbitrary deletion gates and a right-tail cutoff at once. -/
def passes (I : List ι) (D : List (List ι)) (c : ι → Bool → Rat)
    (x y : ι → Bool) (Z : List (ι → Bool)) (eps target : Rat) (k : Nat) : Prop :=
  target ≤ gain I c x y ∧ (∀ J ∈ D, 0 < gain J c x y) ∧ tail I c x y Z eps ≤ k

theorem joint_iff (I : List ι) (D : List (List ι)) (c : ι → Bool → Rat)
    (x : ι → Bool) (Z : List (ι → Bool)) (eps target : Rat) (k : Nat)
    (hc : ∀ i, c i false ≤ c i true) :
    (∃ y, passes I D c x y Z eps target k) ↔ passes I D c x x Z eps target k := by
  constructor
  · rintro ⟨y, h, hd, ht⟩
    refine ⟨Rat.le_trans h (gain_max I c x y hc), ?_, Nat.le_trans (tail_min I c x y Z eps hc) ht⟩
    intro J hJ
    have h₁ := hd J hJ
    have h₂ := gain_max J c x y hc
    grind
  · exact fun h ↦ ⟨x, h⟩

/-- A single binary response choice works for all rotations, ties and deletions. -/
theorem brier_joint (I : List ι) (D : List (List ι)) (p q w : ι → Rat)
    (x : ι → Bool) (Z : List (ι → Bool)) (eps target : Rat) (k : Nat)
    (hpq : ∀ i, p i ≤ q i) (hw : ∀ i, 0 ≤ w i) :
    let c := fun i y ↦ w i * inc (p i) (q i) y
    (∃ y, passes I D c x y Z eps target k) ↔ passes I D c x x Z eps target k :=
  joint_iff I D _ x Z eps target k fun i ↦
    Rat.mul_le_mul_of_nonneg_left (brier_mono (hpq i)) (hw i)

theorem lead_cons (i : ι) (I : List ι) (c : ι → Bool → Rat) (x z : ι → Bool) :
    lead (i :: I) c x z x =
    ((if x i then c i (x i) else 0) - (if z i then c i (x i) else 0)) + lead I c x z x := by
  simp only [lead, gain, List.map_cons, List.sum_cons]
  grind

theorem lead_tie (I : List ι) (c : ι → Bool → Rat) (x z : ι → Bool)
    (hc : ∀ i, c i false < 0 ∧ 0 < c i true) :
    0 ≤ lead I c x z x ∧ (lead I c x z x = 0 ↔ ∀ i ∈ I, x i = z i) := by
  induction I with
  | nil => simp [lead, gain] <;> grind
  | cons i I ih =>
    rw [lead_cons]
    have hi := hc i
    simp only [List.forall_mem_cons]
    cases hx : x i <;> cases hz : z i <;> simp <;> grind

/-- Exact upper-tail numerator for the most favourable response vector. -/
theorem tail_stabilizer (I : List ι) (c : ι → Bool → Rat) (x : ι → Bool)
    (Z : List (ι → Bool)) (hc : ∀ i, c i false < 0 ∧ 0 < c i true) :
    tail I c x x Z 0 = Z.countP (fun z ↦ I.all fun i ↦ x i == z i) := by
  induction Z with
  | nil => simp [tail]
  | cons z Z ih =>
    have h := lead_tie I c x z hc
    have he : lead I c x z x ≤ 0 ↔ (I.all fun i ↦ x i == z i) = true := by
      simp only [List.all_eq_true, beq_iff_eq]
      grind
    simp only [tail, List.countP_cons, decide_eq_true_eq] at *
    split <;> split <;> grind

/-- Retrospective cap. A perfect fit can only recover the baseline loss. -/
theorem weighted_cap (I : List ι) (p q w : ι → Rat) (y : ι → Bool)
    (hw : ∀ i, 0 ≤ w i) :
    (I.map fun i ↦ w i * inc (p i) (q i) (y i)).sum ≤
      (I.map fun i ↦ w i * loss (p i) (y i)).sum := by
  induction I with
  | nil => exact Rat.le_refl
  | cons i I ih =>
    have h := Rat.mul_le_mul_of_nonneg_left (brier_le (p i) (q i) (y i)) (hw i)
    simp only [List.map_cons, List.sum_cons]
    grind

theorem no_gate (I : List ι) (c : ι → Bool → Rat) (y : ι → Bool) :
    gain I c (fun _ ↦ false) y = 0 := by
  induction I with
  | nil => rfl
  | cons i I ih =>
    simp only [gain, List.map_cons, List.sum_cons, Bool.false_eq_true, ↓reduceIte] at *
    grind

end Whale
