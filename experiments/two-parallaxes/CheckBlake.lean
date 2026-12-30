import Blake

open Std Lean.Grind

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

example : ∀ (a b u t x y k : R), (a-b)*(a-b) ≤ t*t → t*t+2*k*x*y ≤ u*u →
    (a-b)*(a-b) + 2*k*x*y ≤ u*u := Blake.contraction

example : ∀ (a b u x y k c h : R), 0 < a → 0 ≤ x → 0 ≤ y → 0 ≤ h →
    a ≤ u+b → u ≤ a+b → a ≤ c*x → h*c ≤ k →
    (a-b)*(a-b)+2*k*x*y ≤ u*u → h*y ≤ u+b-a := Blake.direct

example : ∀ (x y f g q v : R), 0 ≤ x → 0 ≤ y → x*f ≤ 1 → q ≤ y*g →
    g ≤ f+v → q*x ≤ y+v*x*y := Blake.coupling

example : ∀ (a b t z r m k c q v r₀ h s : R), 0 ≤ z → 0 ≤ t → r₀ ≤ r → 0 ≤ h →
    0 ≤ s → s ≤ h*m → s*v ≤ k → 2*s*r₀+h*h ≤ 2*h*m*r₀ →
    h*c ≤ (k-s*v)*r₀+s*q → q*z ≤ r+v*z*r → a ≤ c*z → m*r ≤ b →
    (a-b)*(a-b)+2*k*z*r ≤ t*t → h ≤ t+b-a := Blake.finite

example : ∀ (a b t z r : R), 0 ≤ z → 0 ≤ t → 10*a ≤ 11*z → 935*r ≤ 1000*b →
    ((93 ≤ 100*r ∧ 64*z ≤ 100*r+54*z*r ∧ 100*(a-b)*(a-b)+92*z*r ≤ 100*t*t) ∨
     (109 ≤ 100*r ∧ 64*z ≤ 100*r+37*z*r ∧ 100*(a-b)*(a-b)+70*z*r ≤ 100*t*t)) →
    41 ≤ 100*(t+b-a) := Blake.both

example : ∀ (d w g h : R), 250 ≤ d → 41*d ≤ 100*w → 4*g ≤ 43 →
    1000*w-1450*(g+29)-20000 ≤ 1470*h → 1691 < 100*h := Blake.forward

example : ∀ (w g h : R), 0 ≤ w → 16*g ≤ -3157 →
    1000*w-1450*(g+29)-20000 ≤ 1470*h → 152 < h := Blake.reverse

example : ∀ (w p q x y hi lo a b c d e f i j h k : R),
    w ≤ p → 0 ≤ q → x ≤ hi → lo ≤ y →
    e ≤ 2 → -2 ≤ f → -2 ≤ i → j ≤ 2 →
    1450*(hi+(a-b)+33) < 1000*w → 33 < lo+(c-d) →
    1000*p-1450*(x+(a-b)+(e-f))-20000 ≤ 1470*h →
    1000*q-1450*(-y+(d-c)+(j-i))-20000 ≤ 1470*k →
    15 < h ∧ 15 < k := Blake.delayPair

#print axioms Blake.contraction
#print axioms Blake.direct
#print axioms Blake.coupling
#print axioms Blake.finite
#print axioms Blake.both
#print axioms Blake.forward
#print axioms Blake.reverse
#print axioms Blake.delayPair
