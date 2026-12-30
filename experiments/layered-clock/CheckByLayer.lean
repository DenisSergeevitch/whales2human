import ByLayer

open Std Lean.Grind
variable {F : Type} [Field F]

example : ∀ (x y B C : F), (B+C)*(B*(x-y)*(x-y) + C*y*y) - B*C*x*x =
    ((B+C)*y-B*x)*((B+C)*y-B*x) := ByLayer.splice

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

example : ∀ (z p q : F), 0 < z → z*p ≤ z*q → p ≤ q := ByLayer.removeWeight

example : ∀ (k a b S B K r m : F), 0 ≤ a → 0 < b → 0 ≤ k → 0 ≤ r → 0 < K → 0 < S →
    a ≤ S → r*S ≤ a → k*b ≤ B → B ≤ b → k*S ≤ K → K ≤ S → b*K*m = B*a →
    k*r ≤ m ∧ k*m ≤ 1 := ByLayer.multiplier

example : ∀ (a S d q w : F), 0 ≤ w → 0 ≤ d → 0 ≤ q → S ≤ a+d → a*q ≤ 1 →
    (1+d*q)*w = q → w*S ≤ 1 := ByLayer.inverse

example : ∀ (S b B C : F), 0 ≤ b → b ≤ S → 0 ≤ B → 0 ≤ C → B ≤ b → C ≤ S-b →
    S*B*C ≤ b*(S-b)*(B+C) := ByLayer.capacity

example : ∀ (a b S B C L d : F), 0 ≤ a → 0 < b → 0 < S → a ≤ S → b ≤ S → S ≤ a+d →
    0 < B → 0 ≤ C → B ≤ b → C ≤ S-b → S*(b*b*(B+C)*L) ≤ (S*S-a*a)*(B*C) →
    b*S*L ≤ 2*d*(S-b) := ByLayer.budget

example : ∀ (a b S B C L d lo hi : F), 0 ≤ a → 0 < b → 0 < S → a ≤ S → b ≤ S → S ≤ a+d →
    0 < B → 0 ≤ C → B ≤ b → C ≤ S-b → S*(b*b*(B+C)*L) ≤ (S*S-a*a)*(B*C) →
    S*lo ≤ 1 → 1 ≤ b*hi → lo ≤ hi ∧ L ≤ 2*d*(hi-lo) := ByLayer.response

#print axioms ByLayer.splice
#print axioms ByLayer.removeWeight
#print axioms ByLayer.multiplier
#print axioms ByLayer.inverse
#print axioms ByLayer.capacity
#print axioms ByLayer.budget
#print axioms ByLayer.response
