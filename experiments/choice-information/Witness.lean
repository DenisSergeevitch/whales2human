import Std

namespace Witness

def factorial : Nat → Nat
  | 0 => 1
  | n+1 => (n+1)*factorial n

def atom (n x y k : Nat) :=
  factorial n / (factorial k * factorial (n-k)) * x^k * y^(n-k)

def tail (n x y k : Nat) : Nat :=
  ((List.range (n+1-k)).map (fun i => atom n x y (k+i))).sum

set_option maxRecDepth 5000 in
set_option maxHeartbeats 1500000 in
theorem realized :
  20 * tail 614 472542 527458 311 < 1000000^614 ∧
  5 * tail 614 (11*472542) (9*527458) 311 >
    4 * (11*472542+9*527458)^614 := by
  decide +kernel

/-- Above k always reject. At k randomize with numerator residual
    and denominator 20 times the null tie mass. -/
def residual (n k : Nat) := 2^n - 20*tail n 1 1 (k+1)
def tie (n k : Nat) := 20*atom n 1 1 k
def weighted (n k : Nat) :=
  tie n k * tail n 11 9 (k+1) + residual n k * atom n 11 9 k

set_option maxRecDepth 5000 in
set_option maxHeartbeats 3000000 in
theorem balanced :
    20*tail 616 1 1 329 ≤ 2^616 ∧ residual 616 328 < tie 616 328 ∧
    5*weighted 616 328 < 4*tie 616 328*20^616 ∧
    20*tail 617 1 1 330 ≤ 2^617 ∧ residual 617 329 < tie 617 329 ∧
    5*weighted 617 329 > 4*tie 617 329*20^617 := by
  decide +kernel

/-- Integer check of the final substitution for k=192. The two grid
    summarizers are inputs, not a formal verification of their generation. -/
theorem gridCheck :
    let m := 1073741824
    let t := 161051
    let b := 59049
    let z := 11^80
    9*(m+1122819)^192 ≥ 11*m^192 ∧
    9*(m+1122818)^192 ≤ 11*m^192 ∧
    20*b*z*(8*m*712380379+1122819*432073438) + 8*m*m*t*(z+20*9^80) <
      16*8*m*m*b*z := by
  decide +kernel

end Witness
