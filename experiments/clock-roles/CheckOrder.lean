import Order

open OrderBudget

example : ∀ (x : Nat → Bool) (rs : List Entry),
    price x rs + lost (bit x) rs = potential rs := accounting

example : ∀ (x : Nat → Bool) (es : List Entry),
    compatible x es → charge es ≤ billed (bit x) es := coverage

example : ∀ (x : Nat → Nat), billed x arcs ≤ lost x rows := noDoubleCharge

example : ∀ (x : Nat → Bool), compatible x arcs → price x rows ≤ 12213901465 := upper

example : compatible witness arcs ∧ price witness rows = 12213901465 := tight

example : ∀ (x : Nat → Bool), compatible x arcs → ∀ saved : Nat, saved ≤ price x rows →
    200 * saved < 2503 * 1000000000 := belowTarget

#print axioms OrderBudget.accounting
#print axioms OrderBudget.coverage
#print axioms OrderBudget.noDoubleCharge
#print axioms OrderBudget.upper
#print axioms OrderBudget.tight
#print axioms OrderBudget.belowTarget
