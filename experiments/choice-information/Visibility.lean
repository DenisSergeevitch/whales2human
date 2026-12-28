import Choice

namespace Visibility
open Choice

/-- Let h be the mass hidden among the correct predictions, m the
    total hidden fraction, a the follow-up sampling probability. -/
def pooled (q h a : Rat) := q-h+a*h

theorem recorded (q h a : Rat) (ha : 0 < a) : (q-h) + (a*h)/a = q := by
  have h1 : (a*h)/a*a=a*h := Rat.div_mul_cancel (Rat.ne_of_gt ha)
  have p : (a*h)/a=h := by
    have := Rat.le_of_mul_le_mul_right (show (a*h)/a*a ≤ h*a by grind) ha
    have := Rat.le_of_mul_le_mul_right (show h*a ≤ (a*h)/a*a by grind) ha
    grind
  rw [p]
  grind

/-- This box is admissible for both laws when m ≤ q and q+d ≤ 1−m. -/
theorem eraseFlag (q d a m : Rat) (hd : 0 ≤ d) (ha : a ≤ 1) (hm : 0 ≤ m) :
    (∃ h₀ h₁ : Rat, 0 ≤ h₀ ∧ h₀ ≤ m ∧ 0 ≤ h₁ ∧ h₁ ≤ m ∧
      pooled q h₀ a = pooled (q+d) h₁ a) ↔ d ≤ (1-a)*m := by
  constructor
  · rintro ⟨x,y,hx,_,_,hy,e⟩
    have := Rat.mul_le_mul_of_nonneg_left (show y-x ≤ m by grind) (show 0 ≤ 1-a by grind)
    unfold pooled at e
    grind
  · intro gap
    by_cases h : a=1
    · refine ⟨0,0,by decide,hm,by decide,hm,?_⟩
      rw [h, show (1-1 : Rat)=0 by grind, Rat.zero_mul] at gap
      have ez : d = 0 := by grind
      rw [ez]
      unfold pooled
      grind
    have pos : 0 < 1-a := by grind
    let y := d/(1-a)
    have eq : y*(1-a) = d := Rat.div_mul_cancel (Rat.ne_of_gt pos)
    refine ⟨0,y,by decide,hm,?_,?_,?_⟩
    · apply Rat.le_of_mul_le_mul_right _ pos
      grind
    · apply Rat.le_of_mul_le_mul_right _ pos
      grind
    · unfold pooled
      grind

/-- A *fixed* pair of per-label detection probabilities, constrained to
    give the same coverage on two distinct laws, cannot be selective. -/
theorem commonChannel (p d f g c : Rat) (hd : 0 < d)
    (a : mix p f g = c) (b : mix (p+d) f g = c) : f = c ∧ g = c := by
  unfold mix at *
  have eq : f = g := by
    have := Rat.le_of_mul_le_mul_left (show d*f ≤ d*g by grind) hd
    have := Rat.le_of_mul_le_mul_left (show d*g ≤ d*f by grind) hd
    grind
  rw [eq] at a
  grind

/-- A score on the five observable cells is affine in the unknown allocation h. -/
def five (q m a h v₁ v₀ w₁ w₀ u : Rat) : Rat :=
  (q-h)*v₁ + (1-m-q+h)*v₀ + a*h*w₁ + a*(m-h)*w₀ + (1-a)*m*u

theorem hiddenMix (q m a z v₁ v₀ w₁ w₀ u : Rat) :
    five q m a (z*m) v₁ v₀ w₁ w₀ u =
    mix z (five q m a m v₁ v₀ w₁ w₀ u) (five q m a 0 v₁ v₀ w₁ w₀ u) := by
  unfold five mix
  grind

def blend : List Rat → (List Bool → Rat) → Rat
  | [], f => f []
  | r::rs, f => mix r (blend rs (fun s => f (true::s))) (blend rs (fun s => f (false::s)))

/-- Independent, potentially nonidentical endpoints. If the conditional
    value only depends on how many are high, there are n+1 cases to check. -/
theorem vertices (rs : List Rat) (f : List Bool → Rat) (lo hi : Rat)
    (prob : ∀ r ∈ rs, 0 ≤ r ∧ r ≤ 1)
    (edge : ∀ s : List Bool, s.length=rs.length → lo ≤ f s ∧ f s ≤ hi) :
    lo ≤ blend rs f ∧ blend rs f ≤ hi := by
  induction rs generalizing f with
  | nil => exact edge [] rfl
  | cons r rs ih =>
    obtain ⟨h0,h1⟩ := prob r (by simp)
    have tail : ∀ z ∈ rs, 0 ≤ z ∧ z ≤ 1 := by
      intro z hz
      exact prob z (by simp [hz])
    have left := ih (fun s => f (true::s)) tail (fun s hs => edge (true::s) (by simp [hs]))
    have right := ih (fun s => f (false::s)) tail (fun s hs => edge (false::s) (by simp [hs]))
    simp only [blend]
    constructor
    · have step := mix_mono _ _ _ _ _ h0 h1 left.1 right.1
      rw [show mix r lo lo=lo by unfold mix; grind] at step
      exact step
    · exact both _ _ _ _ h0 h1 left.2 right.2

structure Atom where
  p : Rat
  q : Rat
  r : Rat
  h0 : 0 ≤ r
  h1 : r ≤ 1

def mass (l : Rat) (x : Atom) := min x.q (l*x.p)
def reject0 (x : Atom) := x.r*x.p
def reject1 (x : Atom) := x.r*x.q

theorem overlap (xs : List Atom) (l : Rat) :
    (xs.map reject1).sum - l*(xs.map reject0).sum ≤
    (xs.map Atom.q).sum - (xs.map (mass l)).sum := by
  induction xs with
  | nil => simp <;> grind
  | cons x xs ih =>
    have h : reject1 x - l*reject0 x ≤ x.q-mass l x := by
      unfold reject1 reject0 mass
      have neg := x.h0
      have pos := x.h1
      rw [Rat.min_def]
      split
      · have := Rat.mul_nonneg neg (show 0 ≤ l*x.p - x.q by grind)
        grind
      · have := Rat.mul_nonneg (show 0 ≤ 1-x.r by grind) (show 0 ≤ x.q - l*x.p by grind)
        grind
    simp only [List.map_cons,List.sum_cons]
    grind

/-- The common probability of starting cancels on either scored response. -/
theorem identicalRate (p a b : Rat) (hp : 0 < p) (hb : 0 < b) :
    p*a/(p*b)=a/b := by
  have pb := Rat.mul_pos hp hb
  have xx : p*a/(p*b)*(p*b) = p*a := Rat.div_mul_cancel (Rat.ne_of_gt pb)
  have yy : a/b*b=a := Rat.div_mul_cancel (Rat.ne_of_gt hb)
  have zz : a/b*(p*b)=p*a := by
    rw [show a/b*(p*b)=p*(a/b*b) by grind, yy]
  have := Rat.le_of_mul_le_mul_right (show p*a/(p*b)*(p*b) ≤ a/b*(p*b) by grind) pb
  have := Rat.le_of_mul_le_mul_right (show a/b*(p*b) ≤ p*a/(p*b)*(p*b) by grind) pb
  grind

end Visibility
