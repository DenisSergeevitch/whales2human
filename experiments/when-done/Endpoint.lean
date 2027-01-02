import Std

/-!
Rational certificate for end-of-row scores. Each cell groups equal last-click
age and, if desired, rank. These results do not prove that the input rows are
correctly assigned, or that a receiving whale was listening.
-/
namespace Endpoint

def loss (ended continuing p : Rat) : Rat :=
  ended * ((1-p)*(1-p)) + continuing * (p*p)

def best (ended continuing : Rat) : Rat := ended / (ended+continuing)

theorem square (x : Rat) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have h' : 0 ≤ -x := by grind
    have := Rat.mul_nonneg h' h'
    grind

theorem calibrated (e c : Rat) (he : 0 ≤ e) (hc : 0 ≤ c) :
    (e+c) * best e c = e := by
  unfold best
  by_cases h : e+c = 0
  · grind
  · have h' := Rat.div_mul_cancel (a := e) h
    grind

theorem excess (e c p q : Rat) (bal : (e+c)*q=e) :
    loss e c p = loss e c q + (e+c)*((p-q)*(p-q)) := by
  have prod := congrArg (fun v => v*(p-q)) bal
  unfold loss
  grind

theorem lower (e c p : Rat) (he : 0 ≤ e) (hc : 0 ≤ c) :
    loss e c (best e c) ≤ loss e c p := by
  have z := excess e c p (best e c) (calibrated e c he hc)
  have h := Rat.mul_nonneg (Rat.add_nonneg he hc) (square (p-best e c))
  grind

structure Cell where
  ended : Rat
  continuing : Rat
  width : Rat
  ageOnly : Rat
  fitted : Rat
  ended_nonneg : 0 ≤ ended
  continuing_nonneg : 0 ≤ continuing
  width_nonneg : 0 ≤ width

def cost (s : Cell) (p : Rat) : Rat := s.width * loss s.ended s.continuing p

def gap (s : Cell) (p : Rat) : Rat :=
  let x := p - best s.ended s.continuing
  s.width * ((s.ended+s.continuing) * (x*x))

theorem gap_nonneg (s : Cell) (p : Rat) : 0 ≤ gap s p :=
  Rat.mul_nonneg s.width_nonneg
    (Rat.mul_nonneg (Rat.add_nonneg s.ended_nonneg s.continuing_nonneg) (square _))

theorem compare (s : Cell) :
    cost s s.ageOnly - cost s s.fitted = gap s s.ageOnly - gap s s.fitted := by
  have bal := calibrated s.ended s.continuing s.ended_nonneg s.continuing_nonneg
  have x := excess _ _ s.ageOnly _ bal
  have y := excess _ _ s.fitted _ bal
  unfold cost gap
  rw [x,y]
  grind

def total (f : Cell → Rat) : List Cell → Rat
  | [] => 0
  | r :: rows => f r + total f rows

/-- Summing the exact changes preserves the common cells and their widths. -/
theorem split (rows : List Cell) :
    total (fun s => cost s s.ageOnly) rows - total (fun s => cost s s.fitted) rows =
    total (fun s => gap s s.ageOnly) rows - total (fun s => gap s s.fitted) rows := by
  induction rows with
  | nil => rfl
  | cons r rows ih =>
    simp only [total]
    have h := compare r
    grind

/-- If only age is known, no rational report beats the empirical age-only
minimum on the same weighted finite partition. Use one cell per age. -/
theorem floorBound (rows : List Cell) :
    total (fun s => cost s (best s.ended s.continuing)) rows ≤
    total (fun s => cost s s.fitted) rows := by
  induction rows with
  | nil => simp [total]
  | cons r rows ih =>
    have z := Rat.mul_le_mul_of_nonneg_left
      (lower _ _ r.fitted r.ended_nonneg r.continuing_nonneg) r.width_nonneg
    change cost r (best r.ended r.continuing) ≤ cost r r.fitted at z
    simp only [total]
    grind

end Endpoint
