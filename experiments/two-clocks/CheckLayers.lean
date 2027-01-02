import LayerArrival

open Std Lean.Grind
variable {F : Type} [Field F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

example : ∀ (x R L k : F), (x-R)*(x-R)+2*k*x*R ≤ L*L → 0 ≤ x → 0 ≤ R → 0 ≤ k →
    (x-R)*(x-R) ≤ L*L := LayerArrival.saving

example : ∀ (s b y U w : F), 0 ≤ s → 0 ≤ U → 0 ≤ w → w ≤ b → 0 ≤ y → s-b ≤ y →
    y*y + 2*w*s ≤ U*U → s-b+w ≤ U := LayerArrival.shift

example : ∀ (x R b s y U M g m A B : F), 0 ≤ x → 0 ≤ R → 0 ≤ s → 0 ≤ y → 0 ≤ U →
    R ≤ b → s ≤ A*x → b ≤ B*R → m ≤ 1 → 0 ≤ g → g ≤ 1 → g*A ≤ M → s-b ≤ y →
    y*y+2*M*x*R ≤ U*U → (g-(1-m)*B)*R ≤ U+m*b-s := LayerArrival.lower

#print axioms LayerArrival.saving
#print axioms LayerArrival.shift
#print axioms LayerArrival.lower
