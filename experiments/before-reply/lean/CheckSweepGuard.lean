import SweepGuard

example : ∀ x a H s t L : Rat, 0 ≤ x → 0 ≤ a → a ≤ H → a ≤ t*x → 0 ≤ t → 0 ≤ L →
    (H ≤ L ∨ t*H ≤ 2*L) → s*s ≤ x*x+a*a → s ≤ x+L := SweepGuard.caller

example : ∀ m b d P Q : Rat, m ≤ 1 → 0 ≤ b → 0 ≤ Q → b ≤ P → Q ≤ P →
    P*P+d*d ≤ Q*Q+b*b → m*P-Q ≤ m*b-d := SweepGuard.slants

example : ∀ U s z d x W L G lo hi : Rat, W ≤ x → 0 ≤ U → 0 ≤ z → W ≤ d →
    0 ≤ L → s ≤ x+L → s ≤ z+d → 0 ≤ G → G ≤ lo → G*G+2*G*L ≤ hi →
    z*z+hi+2*lo*(x-W) ≤ U*U → s-d+G ≤ U := SweepGuard.contract

example : ∀ R x U s z d b P Q m p W L G lo hi K e dt : Rat,
    m ≤ 1 → 0 ≤ m → p ≤ 1 → 0 ≤ R → R ≤ b → 0 ≤ U → 0 ≤ z → 0 ≤ Q →
    b ≤ P → Q ≤ P → P*P+d*d ≤ Q*Q+b*b → W ≤ d → 0 ≤ L → s ≤ x+L → m*R+p*x ≤ U →
    0 ≤ G → G ≤ lo → G*G+2*G*L ≤ hi → (W ≤ x → s ≤ z+d) →
    (W ≤ x → z*z+hi+2*lo*(x-W) ≤ U*U) → K ≤ 2*m*R-L-W*(1-p) → K ≤ G+m*P-Q →
    U+m*b-s ≤ 1450*dt+e → K ≤ 1450*dt+e := SweepGuard.timeLimit

#check SweepGuard.caller
#check SweepGuard.slants
#check SweepGuard.contract
#check SweepGuard.timeLimit
#print axioms SweepGuard.caller
#print axioms SweepGuard.slants
#print axioms SweepGuard.contract
#print axioms SweepGuard.timeLimit
