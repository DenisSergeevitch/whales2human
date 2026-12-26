import Choice
import Visibility
import Witness

open Choice Visibility Witness

example : ∀ p x y a b : Rat, 0 ≤ p → p ≤ 1 → x ≤ a → y ≤ b →
  mix p x y ≤ mix p a b := Choice.mix_mono
example : ∀ p x y v : Rat, 0 ≤ p → p ≤ 1 → x ≤ v → y ≤ v → mix p x y ≤ v := Choice.both
example : ∀ p q x y r s t a b : Rat, q*a=t*p → (1-q)*b=t*(1-p) →
  mix q r s - t*mix p x y = mix q (r-a*x) (s-b*y) := Choice.split_price
example : ∀ p q t G : Rat, 0 < p → p ≤ q → q < 1 → 0 < t → q*(1-p) ≤ G*p*(1-q) →
  ∃ a b : Rat, 0 < a ∧ a ≤ b ∧ b ≤ G*a ∧ mix q a b=t ∧
    q*a=t*p ∧ (1-q)*b=t*(1-p) := Choice.odds
example : ∀ p t : Rat, 0 ≤ p → p ≤ 1 → p-t*p ≤ max (1-t) 0 := Choice.terminal
example : ∀ s b a t v : Rat, s ≤ a → 0 ≤ t → b-t*s ≤ v → b ≤ v+t*a := Choice.price
example : ∀ p a b x y u v C D t : Rat, 0 ≤ p → p ≤ 1 → mix p a b = t →
  x ≤ u + C + D*a → y ≤ v + C + D*b → mix p x y ≤ mix p u v + C + D*t := Choice.carry
example : ∀ v : Rat, 0 ≤ v*v := Choice.square
example : ∀ h u l : Rat, 0 ≤ h → 0 ≤ u → u ≤ 1 → l*(1+u*h)=u*(1+h) →
  0 ≤ l ∧ l ≤ 1 ∧ 0 ≤ l-u ∧ 4*(l-u) ≤ h := Choice.fraction
example : ∀ K h u l s t q : Rat, 0 ≤ h → 0 ≤ u → l*(1+u*h)=u*(1+h) →
  (K-t)*(1+h)=K-s → (K-q)*(1+u*h)=K-s →
  (1-u)*q=(1-l)*s+(l-u)*K ∧ u*q=l*t-(l-u)*K := Choice.coordinates
example : ∀ K h u l s t q a b c d : Rat, 0 ≤ h → 0 ≤ u → l*(1+u*h)=u*(1+h) →
  (K-t)*(1+h)=K-s → (K-q)*(1+u*h)=K-s →
  mix q (mix u b a) (mix u d c) =
    mix l (mix t b d) (mix s a c) + (l-u)*(mix K a c-mix K b d) := Choice.interpolate
example : ∀ K h u l s t q a b c d M U : Rat, 0 ≤ h → 0 ≤ u → u ≤ 1 →
  l*(1+u*h)=u*(1+h) → (K-t)*(1+h)=K-s → (K-q)*(1+u*h)=K-s →
  0 ≤ M → mix K a c-mix K b d ≤ M → mix t b d ≤ U → mix s a c ≤ U →
  4*(mix q (mix u b a) (mix u d c) - U) ≤ h*M := Choice.chordCap
example : ∀ (G : Rat) (W : Nat → Rat → Rat),
  (∀ n t, 0 < t → max (1-t) 0 ≤ W n t) →
  (∀ n p a b, 0 ≤ p → p ≤ 1 → 0 < a → a ≤ b → b ≤ G*a →
   mix p (W n a) (W n b) ≤ W (n+1) (mix p a b)) →
  ∀ (n : Nat) (s v : Rat), Possible G n s v → ∀ t : Rat, 0 < t → v - t*s ≤ W n t :=
  Choice.envelope
example : ∀ p q x y : Rat, p ≤ q → y ≤ x → mix p x y ≤ mix q x y := Choice.rounded

example : ∀ q h a : Rat, 0 < a → (q-h)+(a*h)/a=q := Visibility.recorded
example : ∀ q d a m : Rat, 0 ≤ d → a ≤ 1 → 0 ≤ m →
  ((∃ x y : Rat, 0 ≤ x ∧ x ≤ m ∧ 0 ≤ y ∧ y ≤ m ∧
    pooled q x a = pooled (q+d) y a) ↔ d ≤ (1-a)*m) := Visibility.eraseFlag
example : ∀ p d f g c : Rat, 0 < d → mix p f g=c → mix (p+d) f g=c →
  f=c ∧ g=c := Visibility.commonChannel
example : ∀ q m a z A B C D E : Rat, five q m a (z*m) A B C D E =
  mix z (five q m a m A B C D E) (five q m a 0 A B C D E) := Visibility.hiddenMix
example : ∀ (rs : List Rat) (f : List Bool → Rat) (lo hi : Rat),
  (∀ r ∈ rs, 0 ≤ r ∧ r ≤ 1) →
  (∀ s : List Bool, s.length=rs.length → lo ≤ f s ∧ f s ≤ hi) →
  lo ≤ blend rs f ∧ blend rs f ≤ hi := Visibility.vertices
example : ∀ (xs : List Atom) (l : Rat), (xs.map reject1).sum-l*(xs.map reject0).sum ≤
  (xs.map Atom.q).sum-(xs.map (mass l)).sum := Visibility.overlap
example : ∀ p a b : Rat, 0 < p → 0 < b → p*a/(p*b)=a/b := Visibility.identicalRate

example : 20*tail 614 472542 527458 311 < 1000000^614 ∧
  5*tail 614 (11*472542) (9*527458) 311 > 4*(11*472542+9*527458)^614 :=
  Witness.realized
example : 20*tail 616 1 1 329 ≤ 2^616 ∧ residual 616 328 < tie 616 328 ∧
  5*weighted 616 328 < 4*tie 616 328*20^616 ∧
  20*tail 617 1 1 330 ≤ 2^617 ∧ residual 617 329 < tie 617 329 ∧
  5*weighted 617 329 > 4*tie 617 329*20^617 := Witness.balanced
example : let m := 1073741824
          let t := 161051
          let b := 59049
          let z := 11^80
          9*(m+1122819)^192 ≥ 11*m^192 ∧ 9*(m+1122818)^192 ≤ 11*m^192 ∧
          20*b*z*(8*m*712380379 + 1122819*432073438) + 8*m*m*t*(z+20*9^80) <
          16*8*m*m*b*z := Witness.gridCheck

#print axioms Choice.mix_mono
#print axioms Choice.both
#print axioms Choice.split_price
#print axioms Choice.odds
#print axioms Choice.terminal
#print axioms Choice.price
#print axioms Choice.carry
#print axioms Choice.square
#print axioms Choice.fraction
#print axioms Choice.coordinates
#print axioms Choice.interpolate
#print axioms Choice.chordCap
#print axioms Choice.envelope
#print axioms Choice.rounded
#print axioms Visibility.recorded
#print axioms Visibility.eraseFlag
#print axioms Visibility.commonChannel
#print axioms Visibility.hiddenMix
#print axioms Visibility.vertices
#print axioms Visibility.overlap
#print axioms Visibility.identicalRate
#print axioms Witness.realized
#print axioms Witness.balanced
#print axioms Witness.gridCheck
