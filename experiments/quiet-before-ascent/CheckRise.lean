import RiseWarning
import Terminal

open Std Lean.Grind Lean.Grind.OrderedRing RiseWarning

example (n h f m k : Nat) (cover : h ≤ m ∧ f + h ≤ n + k)
    (test : 6*m + 5*k ≤ 5*f) : 11*h ≤ 5*n :=
  RiseWarning.charge n h f m k cover test

example (n h f m k a b c d : Nat)
    (ev : h = a+c) (allRows : n = a+b+c+d) (forced : f ≤ a+b)
    (allHits : h ≤ m) (forcedHits : a ≤ k) :
    h ≤ m ∧ f+h ≤ n+k := RiseWarning.split n h f m k a b c d ev allRows forced allHits forcedHits

example : 11 * (5 : Nat) = 5 * 11 ∧ 2 * (5 : Nat) < 11 := RiseWarning.attained

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R]
  [OrderedRing R]

example (t : R) (N H : Nat) (a : 3 ≤ t) (b : t ≤ 480)
    (w0 : 3 ≤ t → t ≤ 7 → H ≤ 177 ∧ 306 + H ≤ N + 85)
    (w1 : 7 ≤ t → t ≤ 9 → H ≤ 98 ∧ 175 + H ≤ N + 50)
    (w2 : 9 ≤ t → t ≤ 11 → H ≤ 59 ∧ 103 + H ≤ N + 29)
    (w3 : 11 ≤ t → t ≤ 12 → H ≤ 33 ∧ 72 + H ≤ N + 21)
    (w4 : 12 ≤ t → t ≤ 13 → H ≤ 24 ∧ 50 + H ≤ N + 13)
    (w5 : 13 ≤ t → t ≤ 15 → H ≤ 15 ∧ 32 + H ≤ N + 8)
    (w6 : 15 ≤ t → t ≤ 17 → H ≤ 9 ∧ 17 + H ≤ N + 6)
    (w7 : 17 ≤ t → t ≤ 22 → H ≤ 6 ∧ 13 + H ≤ N + 5)
    (w8 : 22 ≤ t → t ≤ 91 → H ≤ 5 ∧ 10 + H ≤ N + 4)
    (w9 : 91 ≤ t → t ≤ 127 → H ≤ 4 ∧ 10 + H ≤ N + 4)
    (w10 : 127 ≤ t → t ≤ 279 → H ≤ 5 ∧ 10 + H ≤ N + 4)
    (w11 : 279 ≤ t → t ≤ 480 → H ≤ 4 ∧ 10 + H ≤ N + 3) :
    11*H ≤ 5*N := RiseWarning.ceiling t N H a b
      w0 w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11

example (row : Tick R) : saving row ≤ room row := one row

example (rows : List (Tick R)) :
    total (fun r =>
        let y : R := if r.hit then 1 else 0
        r.w * ((y-r.p)*(y-r.p) - (y-r.q)*(y-r.q))) rows ≤
    total (fun r => if r.up && r.hit then r.w * ((1-r.p)*(1-r.p)) else 0) rows :=
  RiseWarning.limit rows

#print axioms RiseWarning.charge
#print axioms RiseWarning.split
#print axioms RiseWarning.attained
#print axioms RiseWarning.ceiling
#print axioms RiseWarning.noGain
#print axioms RiseWarning.positive
#print axioms RiseWarning.one
#print axioms RiseWarning.limit

example (s : List (Nat × Bool)) (p : s.map Prod.fst = Terminal.fees)
    (cheap : Terminal.bill s ≤ 295) : 2 * Terminal.successes s < 55 :=
  Terminal.underBudget s p cheap

example : Terminal.fees.length = 55 ∧ Terminal.debt 31 Terminal.fees = 572 ∧
    (Terminal.fees.take 28).sum = 296 := Terminal.values

example (f : List Nat) (possible : Nat) (groups : f.length = 35)
    (bad : f.sum ≤ 7) (total : possible + Terminal.intact f ≤ 55) :
    2 * possible < 55 := Terminal.seven f possible groups bad total

example (x y z u v w a t : R)
    (h0 : x + 1 ≤ a) (h1 : y ≤ x+28) (h2 : z ≤ y+28)
    (h3 : u ≤ z+28) (h4 : v ≤ u + 28) (h5 : w ≤ v + 28)
    (h6 : a + 150 < w + 29) (h7 : a ≤ t) (h8 : t ≤ a+150) :
    (∀ q, x-1 ≤ q → q ≤ x+1 → t-30 < q ∧ q ≤ t) ∨
    (∀ q, y-1 ≤ q → q ≤ y+1 → t-30 < q ∧ q ≤ t) ∨
    (∀ q, z-1 ≤ q → q ≤ z+1 → t-30 < q ∧ q ≤ t) ∨
    (∀ q, u-1 ≤ q → q ≤ u+1 → t-30 < q ∧ q ≤ t) ∨
    (∀ q, v-1 ≤ q → q ≤ v+1 → t-30 < q ∧ q ≤ t) ∨
    (∀ q, w-1 ≤ q → q ≤ w+1 → t-30 < q ∧ q ≤ t) :=
  Terminal.chain x y z u v w a t h0 h1 h2 h3 h4 h5 h6 h7 h8

example (d h : Nat) (atMostSeven : d ≤ 7) (other : h + 35 ≤ 55 + d) :
    2 * h < 55 := Terminal.dateLoss d h atMostSeven other

example (x y z rest n cost : Nat) (size : n = x + y + z + rest)
    (four : rest ≤ 14) (a : 28 + x ≤ n) (b : 28 + y ≤ n) (c : 28 + z ≤ n)
    (price : 6 * n ≤ cost) : 35 ≤ n ∧ 210 ≤ cost :=
  Terminal.dateBudget x y z rest n cost size four a b c price

#print axioms Terminal.discount
#print axioms Terminal.values
#print axioms Terminal.underBudget
#print axioms Terminal.losses
#print axioms Terminal.seven
#print axioms Terminal.dateLoss
#print axioms Terminal.dateBudget
#print axioms Terminal.disjoint
#print axioms Terminal.point
#print axioms Terminal.chain
