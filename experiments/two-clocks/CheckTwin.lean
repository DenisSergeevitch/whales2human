import TwinArrival

open Std Lean.Grind
variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R]
  [OrderedRing R]

example : ∀ (p q s z k : R), 0 ≤ q → 0 ≤ s → -1 ≤ z → z ≤ 1 → k ≤ 1 - z →
    s*s = p*p + q*q - 2*p*q*z → k*q ≤ s + q - p := TwinArrival.projection

example : ∀ (p q s c v d l g e h : R), 0 ≤ v → v ≤ c → 0 ≤ h → l ≤ h →
    c*d + q - p ≤ c*g →
    ((l ≤ 0 ∧ s ≤ c*(d+l) + e - v*l) ∨ (0 ≤ l ∧ s ≤ c*(d+l) + e + v*l)) →
    s + q - p ≤ c*(g+h) + e + v*h := TwinArrival.budget

example : ∀ (x y k j d u v : R), d ≤ x+y → k*x ≤ u → j*y ≤ v → 0 ≤ k → 0 ≤ j →
    d*k*j ≤ j*u + k*v := TwinArrival.two

example : ∀ (q D b t Dmin low high : R), q*t = D*b → Dmin ≤ D → 0 ≤ Dmin → 0 ≤ low →
    low ≤ b → t ≤ high → 0 ≤ q → Dmin*low ≤ q*high := TwinArrival.distance

example : ∀ (p q s z k c v d l g e h D b t Dmin low high : R), 0 ≤ q → 0 ≤ s →
    -1 ≤ z → z ≤ 1 → 0 ≤ k → k ≤ 1 - z → s*s = p*p + q*q - 2*p*q*z →
    0 ≤ v → v ≤ c → 0 ≤ h → c*d + q - p ≤ c*g →
    ((l ≤ 0 ∧ s ≤ c*(d+l) + e - v*l) ∨ (0 ≤ l ∧ s ≤ c*(d+l) + e + v*l)) →
    q*t = D*b → Dmin ≤ D → 0 ≤ Dmin → 0 ≤ low → low ≤ b → t ≤ high → 0 ≤ high →
    high*(c*(g+h) + e + v*h) < k*(Dmin*low) → h < l := TwinArrival.excluded

#print axioms TwinArrival.projection
#print axioms TwinArrival.budget
#print axioms TwinArrival.two
#print axioms TwinArrival.distance
#print axioms TwinArrival.excluded
