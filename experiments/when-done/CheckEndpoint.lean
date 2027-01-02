import Endpoint
open Endpoint

example : ∀ (e c p : Rat), 0 ≤ e → 0 ≤ c →
    loss e c (best e c) ≤ loss e c p := Endpoint.lower

example : ∀ (s : Cell) (p : Rat), 0 ≤ gap s p := Endpoint.gap_nonneg

example : ∀ (rows : List Cell),
    total (fun s => cost s s.ageOnly) rows - total (fun s => cost s s.fitted) rows =
    total (fun s => gap s s.ageOnly) rows - total (fun s => gap s s.fitted) rows :=
  Endpoint.split

example : ∀ (rows : List Cell),
    total (fun s => cost s (best s.ended s.continuing)) rows ≤
    total (fun s => cost s s.fitted) rows := Endpoint.floorBound

#check Endpoint.lower
#check Endpoint.gap_nonneg
#check Endpoint.split
#check Endpoint.floorBound
#print axioms Endpoint.lower
#print axioms Endpoint.gap_nonneg
#print axioms Endpoint.split
#print axioms Endpoint.floorBound
