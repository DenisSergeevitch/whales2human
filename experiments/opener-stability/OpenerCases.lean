import Opener
import OpenerData

/-!
Conditional finite certificates. The table is checked in Lean. Whether
it encloses particular fitted forecasts is checked outside Lean.
-/
namespace Opener

def rule (b d e : Bool) : Bool := b && !d && !e

/-- These tests use a spare micro-unit on each side of zero.
    a,b,c,d,e are the five unobserved endpoints in source order. -/
theorem cells (a b c d e : Bool) :
    (if d then (cell a b c d e).twoHigh < -1 else 1 < (cell a b c d e).twoLow) ∧
    (if b && !e then 1 < (cell a b c d e).sixLow else (cell a b c d e).sixHigh < -1) ∧
    (rule b d e = true → 1 < (cell a b c d e).allLow) := by
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> decide

/-- Scores of either set of folds, in micro-Brier. allM and allG
    denote minima over the full panel and all applicable omissions.
    M is the 2% margin, G is raw gain. -/
structure Panel where
  allM : Rat
  allG : Rat
  m2 : Rat
  g2 : Rat
  m26 : Rat
  g26 : Rat
  order : allM ≤ allG ∧ m2 ≤ g2 ∧ m26 ≤ g26 ∧ allG ≤ g2 ∧ allG ≤ g26

def enclosed (z : Cell) (p : Panel) : Prop :=
  z.allLow ≤ p.allM ∧ z.twoLow ≤ p.m2 ∧ p.g2 ≤ z.twoHigh ∧
  z.sixLow ≤ p.m26 ∧ p.g26 ≤ z.sixHigh

/-- Covers both strict positivity and a tolerance of 0.0001 micro-units. -/
theorem pass (a b c d e : Bool) (p : Panel) (eps : Rat) (h0 : 0 ≤ eps) (h1 : eps ≤ 1)
    (bounds : enclosed (cell a b c d e) p) :
    (eps < p.m2 ↔ d = false) ∧ (eps < p.g2 ↔ d = false) ∧
    (eps < p.m26 ↔ b = true ∧ e = false) ∧ (eps < p.g26 ↔ b = true ∧ e = false) ∧
    (eps < p.allM ↔ rule b d e = true) ∧ (eps < p.allG ↔ rule b d e = true) := by
  have table := cells a b c d e
  have ordered := p.order
  unfold enclosed at bounds
  unfold rule at *
  cases b <;> cases d <;> cases e <;> simp only [Bool.not_false, Bool.not_true,
    Bool.true_and, Bool.false_and, Bool.false_eq_true, if_true, if_false] at * <;> grind

def same (asked x y : Bool) : Prop := asked = true → x = y

def decides (A B C D E : Bool) : Prop :=
  ∀ a b c d e a' b' c' d' e' : Bool, same A a a' → same B b b' →
    same C c c' → same D d d' → same E e e' → rule b d e = rule b' d' e'

/-- A nonadaptive set of readings determines the verdict for every outcome
    exactly when it contains the three indicated coordinates. -/
theorem leastReview (A B C D E : Bool) :
    decides A B C D E ↔ B = true ∧ D = true ∧ E = true := by
  constructor
  · intro dec
    have hb := dec false true false false false false false false false false
    have hd := dec false true false false false false true false true false
    have he := dec false true false false false false true false false true
    simp [same, rule] at hb hd he
    grind
  · intro h a b c d e a' b' c' d' e' _ hb _ hd he
    rw [hb h.1, hd h.2.1, he h.2.2]

def passing (fixZero : Bool) : List (Bool × Bool × Bool × Bool × Bool) :=
  let bits := [false, true]
  bits.flatMap fun a =>
  (if fixZero then [false] else bits).flatMap fun b =>
  bits.flatMap fun c =>
  bits.flatMap fun d =>
  bits.flatMap fun e =>
  if rule b d e then [(a,b,c,d,e)] else []

theorem count : (passing false).length = 4 ∧ passing true = [] := by decide

/-- The conditional 2 March oracle certificate uses a feasible point
    and a supporting plane for each of eight surviving label patterns. -/
theorem edgeCaps (c d e : Bool) :
    0 < (edge c d e).bLo ∧ 500000*(edge c d e).ceiling < 6751*(edge c d e).bLo := by
  cases c <;> cases d <;> cases e <;> simp only [edge] <;> grind

theorem oracleUpper (c d e : Bool) (B G : Rat)
    (hb : (edge c d e).bLo ≤ B) (hg : G ≤ (edge c d e).ceiling) :
    G/B < 6751/500000 ∧ G/B < 1/50 := by
  obtain ⟨pos, cap⟩ := edgeCaps c d e
  have hp : 0 < B := by grind
  have h : G/B < 6751/500000 := by
    rw [Rat.div_lt_iff' hp]
    have eq : (6751/500000 : Rat)*500000 = 6751 := Rat.div_mul_cancel (by decide)
    have : 500000*(B*(6751/500000)) = B*6751 := by grind
    grind
  have step : (6751/500000 : Rat) < 1/50 := by grind
  grind

theorem oracleLower (B G : Rat) (pos : 0 < B)
    (hb : B ≤ (edge false false false).bHi)
    (hg : (edge false false false).attainable ≤ G) :
    13501/1000000 < G/B := by
  have cert : 13501*(edge false false false).bHi <
      1000000*(edge false false false).attainable := by simp only [edge]; grind
  rw [Rat.lt_div_iff pos]
  have eq : (13501/1000000 : Rat)*1000000 = 13501 := Rat.div_mul_cancel (by decide)
  have : 1000000*(13501/1000000*B) = 13501*B := by grind
  grind

end Opener
