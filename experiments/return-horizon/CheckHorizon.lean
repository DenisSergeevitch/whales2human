import Horizon

open Horizon

example (p q y a : Rat) :
    (p-y)*(p-y) - (p+a*(q-p)-y)*(p+a*(q-p)-y) =
    move a ((p-y)*(p-y)-(q-y)*(q-y)) ((p-q)*(p-q)) := Horizon.brier p q y a

example (p q : Rat) :
    ((p-1)*(p-1)-(q-1)*(q-1)) - (p*p-q*q) = 2*(q-p) := Horizon.flip p q

example (x : Rat) : 0 ≤ x*x := Horizon.square x

example (a g d u : Rat) (ha : 0 ≤ a) (hb : a ≤ 1) (hd : 0 ≤ d)
    (h₀ : d ≤ 4*u) (h₁ : 4*g+d ≤ 4*u) : move a g d ≤ u :=
  Horizon.point a g d u ha hb hd h₀ h₁

example (s : Row) (u : Rat) (v : Valid u s) :
    s.weight * first s + s.weight * second s ≤ 2*u*s.weight := Horizon.rowBound s u v

example (xs : List Row) (u : Rat) (v : ∀ s ∈ xs, Valid u s) :
    total first xs + total second xs ≤ 2*u*total (fun _ => 1) xs := Horizon.summed xs u v

example (xs : List Row) (u : Rat)
    (v : ∀ s ∈ xs, 0 ≤ s.weight ∧ 0 ≤ s.amount ∧ s.amount ≤ 1 ∧ 0 ≤ s.d+s.e ∧
      s.d+s.e ≤ 8*u ∧ 4*(s.g+s.h)+(s.d+s.e) ≤ 8*u)
    (mass : total (fun _ => 1) xs = 1) :
    total (fun s => s.amount*s.g + s.amount*(1-s.amount)*s.d) xs ≤ u ∨
    total (fun s => s.amount*s.h + s.amount*(1-s.amount)*s.e) xs ≤ u :=
  Horizon.ceiling xs u v mass

example (p q t f₀ f₁ : Rat) (h₀ : (1-p)*f₀ = 1-q) (h₁ : p*f₁ = q)
    (side : (t-p)*(f₁-f₀) ≤ 0) :
    (1-t)*f₀ + t*f₁ ≤ 1 := Horizon.safeFactor p q t f₀ f₁ h₀ h₁ side

#check Horizon.brier
#check Horizon.flip
#check Horizon.square
#check Horizon.point
#check Horizon.rowBound
#check Horizon.summed
#check Horizon.ceiling
#check Horizon.safeFactor
#print axioms Horizon.brier
#print axioms Horizon.flip
#print axioms Horizon.square
#print axioms Horizon.point
#print axioms Horizon.rowBound
#print axioms Horizon.summed
#print axioms Horizon.ceiling
#print axioms Horizon.safeFactor
