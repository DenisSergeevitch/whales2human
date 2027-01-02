import Std

/- The two choices at a trigger are upper bounds in billionths of squared error.
A true bit means that the lower of the two was selected. The physical premise
of an edge, and the derivation of the individual bounds, are checked separately. -/

namespace OrderBudget

abbrev Entry := Nat × Nat × Nat

def bit (x : Nat → Bool) (i : Nat) : Nat := if x i then 1 else 0

def price (x : Nat → Bool) : List Entry → Nat
  | [] => 0
  | (i, base, gap) :: tail =>
    (if x i then base else base + gap) + price x tail

def potential : List Entry → Nat
  | [] => 0
  | (_, base, gap) :: tail => base + gap + potential tail

def lost (x : Nat → Nat) : List Entry → Nat
  | [] => 0
  | (i, _, gap) :: tail => gap * x i + lost x tail

def charge : List Entry → Nat
  | [] => 0
  | (_, _, w) :: tail => w + charge tail

def billed (x : Nat → Nat) : List Entry → Nat
  | [] => 0
  | (i, j, w) :: tail => w * (x i + x j) + billed x tail

def compatible (x : Nat → Bool) (es : List Entry) : Prop :=
  ∀ e ∈ es, 1 ≤ bit x e.1 + bit x e.2.1

theorem accounting (x : Nat → Bool) (rs : List Entry) :
    price x rs + lost (bit x) rs = potential rs := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    rcases r with ⟨i, base, gap⟩
    simp only [price, lost, potential, bit]
    cases t : x i <;> simp <;> omega

theorem coverage (x : Nat → Bool) (es : List Entry) (ok : compatible x es) :
    charge es ≤ billed (bit x) es := by
  induction es with
  | nil => exact Nat.le_refl 0
  | cons e es ih =>
    rcases e with ⟨i, j, w⟩
    have paid : 1 ≤ bit x i + bit x j := ok _ List.mem_cons_self
    have rest : compatible x es := fun f hf ↦ ok f (List.mem_cons_of_mem _ hf)
    have one := Nat.mul_le_mul_left w paid
    rw [Nat.mul_one] at one
    exact Nat.add_le_add one (ih rest)

-- begin records
def rows : List Entry := [
    (0, 5597066, 109856752),
    (1, 12488561, 553051966),
    (2, 14587746, 119939742),
    (3, 14816342, 120350917),
    (4, 19006565, 147005731),
    (5, 20399392, 32457466),
    (6, 22361114, 63608577),
    (7, 31150922, 97980271),
    (8, 42165121, 59535072),
    (9, 45384751, 312504525),
    (10, 46359808, 142628472),
    (11, 52990614, 566990865),
    (12, 56801776, 159677605),
    (13, 73998802, 2370717),
    (14, 91609731, 238283087),
    (15, 102388394, 304234791),
    (16, 106073545, 80840515),
    (17, 115390703, 672862287),
    (18, 116863006, 207613651),
    (19, 117631892, 338080129),
    (20, 119458280, 151210739),
    (21, 120554140, 189245977),
    (22, 131615039, 126545311),
    (23, 137185449, 30537793),
    (24, 137742179, 160387847),
    (25, 142230219, 535820647),
    (26, 142354881, 55372769),
    (27, 157042074, 374002739),
    (28, 158967751, 11118629),
    (29, 187042477, 6784032),
    (30, 188639093, 437032456),
    (31, 191962068, 213384304),
    (32, 196209802, 168238973),
    (33, 204790192, 65814048),
    (34, 222612824, 201893331),
    (35, 250547460, 170819659),
    (36, 256010481, 171636082),
    (37, 264784182, 3867359),
    (38, 295764814, 136625620),
    (39, 302483651, 158233563),
    (40, 306886772, 12978560),
    (41, 313526680, 179689154),
    (42, 413167553, 29724289),
    (43, 561258758, 1331440)]

def arcs : List Entry := [
    (0, 36, 109856752),
    (1, 9, 312504525),
    (2, 21, 104019576),
    (2, 35, 15920166),
    (3, 25, 120350917),
    (4, 21, 85226401),
    (4, 36, 61779330),
    (13, 7, 2370717),
    (14, 5, 32457466),
    (14, 30, 205825621),
    (19, 7, 55114487),
    (19, 12, 117572855),
    (19, 30, 165392787),
    (22, 25, 119761279),
    (22, 29, 6784032),
    (23, 30, 30537793),
    (24, 25, 160387847),
    (32, 12, 42104750),
    (32, 34, 126134223),
    (33, 30, 35276255),
    (33, 35, 30537793),
    (38, 8, 59535072),
    (38, 34, 75759108),
    (38, 43, 1331440),
    (41, 10, 142628472)]

def witness (i : Nat) : Bool := [0, 2, 3, 4, 9, 10, 13, 14, 19, 22, 23, 24, 32, 33, 38].contains i
-- end records

set_option maxHeartbeats 1600000 in
theorem noDoubleCharge (x : Nat → Nat) : billed x arcs ≤ lost x rows := by
  simp only [arcs, rows, billed, lost, Nat.mul_add]
  omega

theorem upper (x : Nat → Bool) (ok : compatible x arcs) :
    price x rows ≤ 12213901465 := by
  have h := accounting x rows
  have h' := Nat.le_trans (coverage x arcs ok) (noDoubleCharge (bit x))
  have p : potential rows = 14433071129 := by decide
  have q : charge arcs = 2219169664 := by decide
  omega

theorem tight : compatible witness arcs ∧ price witness rows = 12213901465 := by
  constructor
  · have test : arcs.all (fun e ↦ witness e.1 || witness e.2.1) = true := by decide
    intro e he
    have h := List.all_eq_true.mp test e he
    cases ha : witness e.1 <;> cases hb : witness e.2.1 <;>
      simp [bit, ha, hb] at h ⊢
  · decide

theorem belowTarget (x : Nat → Bool) (ok : compatible x arcs)
    (saved : Nat) (localCaps : saved ≤ price x rows) :
    200 * saved < 2503 * 1000000000 := by
  have h := upper x ok
  omega

end OrderBudget
