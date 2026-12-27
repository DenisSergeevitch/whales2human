import Std

/-! Rational parts of the power, missing-form and audit certificates.
No recorded animal is asserted to have a particular response probability. -/
namespace Choice

def mix (p x y : Rat) := p*x + (1-p)*y

theorem mix_mono (p x y a b : Rat) (h0 : 0 ≤ p) (h1 : p ≤ 1)
    (hx : x ≤ a) (hy : y ≤ b) : mix p x y ≤ mix p a b := by
  have := Rat.mul_le_mul_of_nonneg_left hx h0
  have := Rat.mul_le_mul_of_nonneg_left hy (show 0 ≤ 1-p by grind)
  unfold mix
  grind

theorem both (p x y v : Rat) (hp : 0 ≤ p) (hp' : p ≤ 1) (hx : x ≤ v) (hy : y ≤ v) :
    mix p x y ≤ v := by
  have h := mix_mono p x y v v hp hp' hx hy
  unfold mix at *
  grind

/-- Power minus price times size after a binary split. -/
theorem split_price (p q s₁ s₀ b₁ b₀ t a b : Rat)
    (first : q*a = t*p) (last : (1-q)*b=t*(1-p)) :
    mix q b₁ b₀ - t*mix p s₁ s₀ = mix q (b₁-a*s₁) (b₀-b*s₀) := by
  unfold mix
  grind

/-- After orienting the favorable outcome, two posterior prices have
    mean t under the alternative and ratio bounded by the odds bound. -/
theorem odds (p q t G : Rat) (hp : 0 < p) (hpq : p ≤ q) (hq : q < 1)
    (ht : 0 < t) (hg : q*(1-p) ≤ G*p*(1-q)) :
    ∃ a b : Rat, 0 < a ∧ a ≤ b ∧ b ≤ G*a ∧ mix q a b=t ∧
      q*a=t*p ∧ (1-q)*b=t*(1-p) := by
  have pos : 0 < q := by grind
  have neg : 0 < 1-q := by grind
  let a := t*p/q
  let b := t*(1-p)/(1-q)
  have f : a*q=t*p := Rat.div_mul_cancel (Rat.ne_of_gt pos)
  have l : b*(1-q)=t*(1-p) := Rat.div_mul_cancel (Rat.ne_of_gt neg)
  have xx := Rat.mul_pos ht hp
  have pq := Rat.mul_le_mul_of_nonneg_left hpq (show 0 ≤ t by grind)
  have ga := Rat.mul_le_mul_of_nonneg_left hg (show 0 ≤ t by grind)
  have ab := Rat.mul_pos pos neg
  refine ⟨a,b,?_,?_,?_,?_,by grind,by grind⟩
  · apply Rat.lt_of_mul_lt_mul_right (b := a) (c := q) _ (by grind)
    grind
  · have ah : a ≤ t := by
      apply Rat.le_of_mul_le_mul_right _ pos
      grind
    have bh : t ≤ b := by
      apply Rat.le_of_mul_le_mul_right _ neg
      grind
    grind
  · apply Rat.le_of_mul_le_mul_right _ ab
    rw [show b*(q*(1-q)) = b*(1-q)*q by grind,
        show G*a*(q*(1-q)) = G*(a*q)*(1-q) by grind, f, l]
    exact (show t*(1-p)*q ≤ G*(t*p)*(1-q) by
      rw [show t*(1-p)*q = t*(q*(1-p)) by grind,
          show G*(t*p)*(1-q) = t*(G*p*(1-q)) by grind]
      exact ga)
  · unfold mix
    grind

theorem terminal (p t : Rat) (h0 : 0 ≤ p) (h1 : p ≤ 1) :
    p-t*p ≤ max (1-t) 0 := by
  by_cases test : t ≤ 1
  · have := Rat.mul_nonneg (show 0 ≤ 1-t by grind) (show 0 ≤ 1-p by grind)
    grind
  · have := Rat.mul_nonneg (show 0 ≤ t-1 by grind) h0
    grind

theorem price (s b a t v : Rat) (size : s ≤ a) (nonneg : 0 ≤ t)
    (envelope : b-t*s ≤ v) : b ≤ v+t*a := by
  have := Rat.mul_le_mul_of_nonneg_left size nonneg
  grind

/-- An affine upper correction survives each transition without amplification. -/
theorem carry (p a b x y u v C D t : Rat) (hp : 0 ≤ p) (hp' : p ≤ 1)
    (mean : mix p a b = t) (hu : x ≤ u + C + D*a) (hv : y ≤ v + C + D*b) :
    mix p x y ≤ mix p u v + C + D*t := by
  have h := mix_mono _ _ _ _ _ hp hp' hu hv
  rw [← mean]
  rw [show mix p (u+C+D*a) (v+C+D*b) = mix p u v + C + D*mix p a b by
    unfold mix
    grind] at h
  exact h

theorem square (x : Rat) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have e : 0 ≤ -x := by grind
    have := Rat.mul_nonneg e e
    grind

/-- Let the moving left endpoint be x(1+uh) between x and x(1+h).
    l gives the inverse-price interpolation coefficient. -/
theorem fraction (h u l : Rat) (hh : 0 ≤ h) (hu : 0 ≤ u) (hu' : u ≤ 1)
    (link : l*(1+u*h)=u*(1+h)) :
    0 ≤ l ∧ l ≤ 1 ∧ 0 ≤ l-u ∧ 4*(l-u) ≤ h := by
  have pos : 0 < 1+u*h := by
    have := Rat.mul_nonneg hu hh
    grind
  have f := Rat.mul_nonneg hu (show 0 ≤ 1-u by grind)
  have hf := Rat.mul_nonneg hh f
  have := Rat.mul_nonneg hh (square (2*u-1))
  have := Rat.mul_nonneg hu (square h)
  constructor
  · apply Rat.le_of_mul_le_mul_right _ pos
    have := Rat.mul_nonneg hu hh
    grind
  constructor
  · apply Rat.le_of_mul_le_mul_right _ pos
    grind
  constructor
  · apply Rat.le_of_mul_le_mul_right _ pos
    grind
  · apply Rat.le_of_mul_le_mul_right _ pos
    grind

/-- q₀, q₁ and q are the three left weights. K=G/(G-1).
    The equations use t/x instead of division by an endpoint. -/
theorem coordinates (K h u l q₀ q₁ q : Rat) (hh : 0 ≤ h) (hu : 0 ≤ u)
    (a : l*(1+u*h)=u*(1+h))
    (b : (K-q₁)*(1+h)=K-q₀)
    (c : (K-q)*(1+u*h)=K-q₀) :
    (1-u)*q=(1-l)*q₀+(l-u)*K ∧ u*q=l*q₁-(l-u)*K := by
  have pos : 0 < 1+u*h := by
    have := Rat.mul_nonneg hu hh
    grind
  have eq : ∀ x y : Rat, x*(1+u*h)=y*(1+u*h) → x=y := by
    intro x y he
    have := Rat.le_of_mul_le_mul_right (show x*(1+u*h) ≤ y*(1+u*h) by grind) pos
    have := Rat.le_of_mul_le_mul_right (show y*(1+u*h) ≤ x*(1+u*h) by grind) pos
    grind
  constructor <;> apply eq <;> grind

theorem interpolate (K h u l q₀ q₁ q x₀ x₁ y₀ y₁ : Rat)
    (hh : 0 ≤ h) (hu : 0 ≤ u) (a : l*(1+u*h)=u*(1+h))
    (b : (K-q₁)*(1+h)=K-q₀) (c : (K-q)*(1+u*h)=K-q₀) :
    mix q (mix u x₁ x₀) (mix u y₁ y₀) =
      mix l (mix q₁ x₁ y₁) (mix q₀ x₀ y₀) +
      (l-u)*(mix K x₀ y₀ - mix K x₁ y₁) := by
  obtain ⟨f,g⟩ := coordinates K h u l q₀ q₁ q hh hu a b c
  unfold mix
  grind

theorem chordCap (K h u l q₀ q₁ q x₀ x₁ y₀ y₁ M U : Rat)
    (hh : 0 ≤ h) (hu : 0 ≤ u) (hu' : u ≤ 1) (a : l*(1+u*h)=u*(1+h))
    (b : (K-q₁)*(1+h)=K-q₀) (c : (K-q)*(1+u*h)=K-q₀)
    (hm : 0 ≤ M) (e : mix K x₀ y₀ - mix K x₁ y₁ ≤ M)
    (f : mix q₁ x₁ y₁ ≤ U) (g : mix q₀ x₀ y₀ ≤ U) :
    4*(mix q (mix u x₁ x₀) (mix u y₁ y₀)-U) ≤ h*M := by
  obtain ⟨pos,one,lo,hi⟩ := fraction h u l hh hu hu' a
  rw [interpolate K h u l q₀ q₁ q x₀ x₁ y₀ y₁ hh hu a b c]
  have := both _ _ _ _ pos one f g
  have := Rat.mul_le_mul_of_nonneg_left e lo
  have := Rat.mul_le_mul_of_nonneg_right hi hm
  grind

/-- A finite experiment. An observable randomization can choose two
    different subtrees. Each binary transition is oriented so that the
    designated outcome is at least as likely under the second law. -/
inductive Possible (G : Rat) : Nat → Rat → Rat → Prop where
  | stop {n : Nat} {v : Rat} (lo : 0 ≤ v) (hi : v ≤ 1) : Possible G n v v
  | observe {n : Nat} {p q x y u v : Rat}
      (pos : 0 < p) (ordered : p ≤ q) (small : q < 1)
      (range : q*(1-p) ≤ G*p*(1-q))
      (l : Possible G n x u) (r : Possible G n y v) :
      Possible G (n+1) (mix p x y) (mix q u v)
  | pool {n : Nat} {p x y u v : Rat}
      (lo : 0 ≤ p) (hi : p ≤ 1) (l : Possible G n x u) (r : Possible G n y v) :
      Possible G n (mix p x y) (mix p u v)

/-- Any supersolution controls every history-dependent experiment of
    that depth, including common randomization and early stopping. -/
theorem envelope (G : Rat) (W : Nat → Rat → Rat)
    (base : ∀ n t, 0 < t → max (1-t) 0 ≤ W n t)
    (step : ∀ n p a b, 0 ≤ p → p ≤ 1 → 0 < a → a ≤ b → b ≤ G*a →
      mix p (W n a) (W n b) ≤ W (n+1) (mix p a b))
    (n : Nat) (s v : Rat) (ach : Possible G n s v) (t : Rat) (ht : 0 < t) :
    v - t*s ≤ W n t := by
  induction ach generalizing t with
  | @stop n v lo hi =>
    have := terminal v t lo hi
    have := base n t ht
    grind
  | @observe n p q x y u v pos ordered small bound _ _ l r =>
    obtain ⟨a,b,ha,hab,hg,e,hx,hy⟩ := odds p q t G pos ordered small ht bound
    have h₁ : 0 ≤ q := by grind
    have h₂ : q ≤ 1 := by grind
    rw [split_price p q x y u v t a b hx hy]
    have h := mix_mono _ _ _ _ _ h₁ h₂ (l a ha) (r b (by grind))
    have hh := step n q a b h₁ h₂ ha hab hg
    rw [e] at hh
    exact Rat.le_trans h hh
  | @pool n p x y u v lo hi _ _ l r =>
    rw [split_price p p x y u v t t t (by grind) (by grind)]
    exact both _ _ _ _ lo hi (l t ht) (r t ht)

theorem rounded (p q x y : Rat) (increasing : p ≤ q) (decreasing : y ≤ x) :
    mix p x y ≤ mix q x y := by
  have := Rat.mul_nonneg (show 0 ≤ q-p by grind) (show 0 ≤ x-y by grind)
  unfold mix
  grind

end Choice
