import Std
/-!
# Certificate for a one-dimensional absolute loss with arbitrary blockwise bijections

Integers encode data and a rational slope a / d, with a nonnegative and d positive.
A negative slope is handled by negating the cue before ordering it. The same positive
weight scales both coordinates of every row in a block. The sign in the third column
is a bounded subgradient in integer units, not an observation.
-/
namespace Transport

structure Row where
  r : Int
  s : Int
  z : Int

abbrev Block := List Row
abbrev Panel := List Block

def mag (x : Int) : Int := if 0 ≤ x then x else -x

theorem uncross {x y u v : Int} (h : x ≤ y) (g : u ≤ v) :
    mag (x-u) + mag (y-v) ≤ mag (x-v) + mag (y-u) := by
  unfold mag
  split <;> split <;> split <;> split <;> omega

def err (a d r s : Int) := mag (d*r - a*s)

def cost (a d : Int) : Block → List Int → Int
  | p :: ps, y :: ys => err a d p.r y + cost a d ps ys
  | _, _ => 0

def sorted : Block → Bool
  | [] => true
  | p :: ps => ps.all (fun q ↦ decide (p.r ≤ q.r ∧ p.s ≤ q.s)) && sorted ps

/-- Swap the least remaining cue with the one currently matched to the first row. -/
theorem insert_min {a d : Int} (ha : 0 ≤ a) (hd : 0 ≤ d) (p : Row) (v : Int)
    (hv : p.s ≤ v) (front back : List Int) (rs : Block)
    (hr : ∀ q ∈ rs, p.r ≤ q.r) (hn : front.length < rs.length) :
    err a d p.r p.s + cost a d rs (front ++ v :: back) ≤
      err a d p.r v + cost a d rs (front ++ p.s :: back) := by
  induction front generalizing rs with
  | nil =>
    cases rs with
    | nil => simp at hn
    | cons q qs =>
      have cross := uncross (Int.mul_le_mul_of_nonneg_left (hr q (by simp)) hd)
        (Int.mul_le_mul_of_nonneg_left hv ha)
      simp only [List.nil_append, cost, err]
      omega
  | cons c cs ih =>
    cases rs with
    | nil => simp at hn
    | cons q qs =>
      have t := ih qs (fun r h ↦ hr r (by simp [h])) (by simpa using hn)
      simp only [List.cons_append, cost]
      omega

theorem sorted_min {a d : Int} (ha : 0 ≤ a) (hd : 0 ≤ d)
    (rs : Block) (xs : List Int) (order : sorted rs = true)
    (perm : xs.Perm (rs.map Row.s)) : cost a d rs (rs.map Row.s) ≤ cost a d rs xs := by
  induction rs generalizing xs with
  | nil => simp [cost]
  | cons p ps ih =>
    simp only [sorted, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at order
    rw [List.map_cons] at perm
    cases xs with
    | nil => have := perm.length_eq; simp at this
    | cons v vs =>
      rw [List.map_cons, cost, cost]
      by_cases heq : v = p.s
      · subst v
        exact Int.add_le_add_left (ih vs order.2 perm.cons_inv) _
      have hm : p.s ∈ vs := by
        have hh := perm.mem_iff.mpr (List.mem_cons_self (a := p.s) (l := ps.map Row.s))
        exact (List.mem_cons.mp hh).resolve_left (Ne.symm heq)
      have hv : p.s ≤ v := by
        have hh : v ∈ ps.map Row.s :=
          (List.mem_cons.mp (perm.mem_iff.mp (by simp : v ∈ v :: vs))).resolve_left heq
        obtain ⟨q,hq,h⟩ := List.mem_map.mp hh
        exact h ▸ (order.1 q hq).2
      obtain ⟨l,r,rfl⟩ := List.mem_iff_append.mp hm
      have hlen : l.length < ps.length := by
        have hh := perm.length_eq
        simp only [List.length_append, List.length_cons, List.length_map] at hh
        omega
      have perm' : (l ++ v :: r).Perm (ps.map Row.s) := by
        apply List.Perm.cons_inv (a := p.s)
        exact (List.perm_middle.cons _).trans
          ((List.Perm.swap _ _ _).trans ((List.perm_middle.symm.cons _).trans perm))
      have bound := ih _ order.2 perm'
      have sub := insert_min ha hd p v hv l r ps (fun q h ↦ (order.1 q h).1) hlen
      omega

def mass (field : Row → Int) (rs : Block) : Int := (rs.map fun p ↦ p.z * field p).sum

theorem support {z k t : Int} (hz : -k ≤ z ∧ z ≤ k) : z*t ≤ k*mag t := by
  unfold mag
  split
  · exact Int.mul_le_mul_of_nonneg_right hz.2 (by omega)
  · have h := Int.mul_le_mul_of_nonpos_right hz.1 (show t ≤ 0 by omega)
    rw [Int.neg_mul] at h
    rw [Int.mul_neg]
    omega

def bounded (k : Int) (rs : Block) :=
  rs.all fun p ↦ decide (-k ≤ p.z ∧ p.z ≤ k)

theorem dual_block {k : Int} (a d : Int) (rs : Block) (h : bounded k rs = true) :
    d * mass Row.r rs - a * mass Row.s rs ≤ k * cost a d rs (rs.map Row.s) := by
  induction rs with
  | nil => simp [cost, mass]
  | cons p ps ih =>
    simp only [bounded, List.all_cons, Bool.and_eq_true, decide_eq_true_eq] at h
    have prior := ih h.2
    have row := support (t := d*p.r - a*p.s) h.1
    simp only [mass, List.map_cons, List.sum_cons, cost, err] at *
    grind

def feasible : Panel → List (List Int) → Prop
  | [], [] => True
  | b :: bs, y :: ys => y.Perm (b.map Row.s) ∧ feasible bs ys
  | _, _ => False

def total (a d : Int) : Panel → List (List Int) → Int
  | b :: bs, y :: ys => cost a d b y + total a d bs ys
  | _, _ => 0

def dot (field : Row → Int) (bs : Panel) := (bs.map (mass field)).sum

def valid (k : Int) (bs : Panel) := bs.all (fun b ↦ sorted b && bounded k b)

theorem lower {k a d : Int} (hk : 0 ≤ k) (ha : 0 ≤ a) (hd : 0 ≤ d)
    (bs : Panel) (ys : List (List Int))
    (h : valid k bs = true) (hp : feasible bs ys) :
    d * dot Row.r bs - a * dot Row.s bs ≤ k * total a d bs ys := by
  induction bs generalizing ys with
  | nil => cases ys <;> simp [dot, total]
  | cons b bs ih =>
    cases ys with
    | nil => simp [feasible] at hp
    | cons y ys =>
      simp only [valid, List.all_cons, Bool.and_eq_true] at h
      rw [feasible] at hp
      have htail := ih ys h.2 hp.2
      have hblock := dual_block a d b h.1.2
      have hmin := Int.mul_le_mul_of_nonneg_left (sorted_min ha hd b y h.1.1 hp.1) hk
      simp only [total, dot, List.map_cons, List.sum_cons] at *
      grind

def choices (bs : Panel) := bs.map fun b ↦ b.map Row.s

theorem ordered_feasible (bs : Panel) : feasible bs (choices bs) := by
  induction bs with
  | nil => exact True.intro
  | cons b bs ih => exact ⟨List.Perm.refl _, ih⟩

/-- Each signed problem has the same targets. Cue order is reversed after negation. -/
def flip (ys : List Int) := ys.map Int.neg

def mirrors : Panel → Panel → Bool
  | [], [] => true
  | b :: bs, c :: cs =>
    (b.map Row.r == c.map Row.r) &&
      ((flip (b.map Row.s)).reverse == c.map Row.s) && mirrors bs cs
  | _, _ => false

theorem flip_cost (a d : Int) (b c : Block) (ys : List Int)
    (same : b.map Row.r = c.map Row.r) :
    cost (-a) d c (flip ys) = cost a d b ys := by
  induction b generalizing c ys with
  | nil => cases c <;> simp_all [cost]
  | cons r rs ih =>
    cases c with
    | nil => simp at same
    | cons q qs =>
      simp only [List.map_cons, List.cons.injEq] at same
      cases ys with
      | nil => rfl
      | cons v vs =>
        change err (-a) d q.r (-v) + cost (-a) d qs (flip vs) =
          err a d r.r v + cost a d rs vs
        rw [ih qs vs same.2, same.1]
        simp [err, Int.neg_mul, Int.mul_neg]

theorem flip_panel (a d : Int) (bs cs : Panel) (ys : List (List Int))
    (hm : mirrors bs cs = true) (hy : feasible bs ys) :
    feasible cs (ys.map flip) ∧ total (-a) d cs (ys.map flip) = total a d bs ys := by
  induction bs generalizing cs ys with
  | nil =>
    cases cs <;> cases ys <;> simp_all [mirrors, feasible, total]
  | cons b bs ih =>
    cases cs with
    | nil => simp [mirrors] at hm
    | cons c cs =>
      cases ys with
      | nil => simp [feasible] at hy
      | cons v vs =>
        simp only [mirrors, Bool.and_eq_true, beq_iff_eq] at hm
        rw [feasible] at hy
        have z := ih cs vs hm.2 hy.2
        rw [List.map_cons, feasible, total, total, z.2, flip_cost a d b c v hm.1.1]
        refine ⟨⟨?_, z.1⟩, rfl⟩
        rw [← hm.1.2]
        exact (hy.1.map Int.neg).trans (List.reverse_perm _).symm

theorem certified {k a d intercept : Int} {bs : Panel} {ys : List (List Int)}
    (hk : 0 ≤ k) (ha : 0 ≤ a) (hd : 0 ≤ d)
    (h : valid k bs = true) (hp : feasible bs ys) (hz : dot Row.s bs = 0)
    (hi : dot Row.r bs = intercept) : d * intercept ≤ k * total a d bs ys := by
  have hlow := lower hk ha hd bs ys h hp
  simpa only [hz, hi, Int.mul_zero, Int.sub_zero] using hlow

end Transport
