/-
Proposal 1, torque filter: a steady hand always gets through, and strength never passes today's ceiling.

Units: torque in sensor counts. Strength in steps of 0.004 (212 = 0.848, 150 = 0.600). One frame = 0.01 s.
Filter: f' = (5 f + r) / 6, i.e. 0.05 s at 100 Hz. To stay in the integers, F k = 6^k * f k, so F (k+1) = 5 * F k + 6^k * r k.
-/

/-- The filtered value lies between -250 and any bound the readings keep, so it can never invent torque. -/
theorem filter_bounded (f r f' B : Int) (h : 6 * f' = 5 * f + r) (hf : -B ≤ f ∧ f ≤ B) (hr : -B ≤ r ∧ r ≤ B) :
    -B ≤ f' ∧ f' ≤ B := by omega

/-- Worst start: the filter sits at -250 (shake or push the other way). A hand of at least +200 on every frame
brings the filtered value to at least 150 after 13 frames (0.13 s). -/
theorem hand_reaches_filter (r F : Nat → Int) (h0 : -250 ≤ F 0) (hr : ∀ k, 200 ≤ r k)
    (hF : ∀ k, F (k + 1) = 5 * F k + 6 ^ k * r k) : 150 * 6 ^ 13 ≤ F 13 := by
  have a := hF 0; have b := hF 1; have c := hF 2; have d := hF 3; have e := hF 4; have f := hF 5; have g := hF 6
  have h := hF 7; have i := hF 8; have j := hF 9; have k := hF 10; have l := hF 11; have m := hF 12
  have r0 := hr 0; have r1 := hr 1; have r2 := hr 2; have r3 := hr 3; have r4 := hr 4; have r5 := hr 5; have r6 := hr 6
  have r7 := hr 7; have r8 := hr 8; have r9 := hr 9; have r10 := hr 10; have r11 := hr 11; have r12 := hr 12
  simp at a b c d e f g h i j k l m ⊢
  omega

/-- It stays there while the hand stays. -/
theorem hand_stays (f r f' : Int) (h : 6 * f' = 5 * f + r) (hf : 150 ≤ f) (hr : 200 ≤ r) : 150 ≤ f' := by omega

/-- The torque used is a mix of raw and filtered (the fade), so it is at least 150 when both are. w is the share in 1/100. -/
theorem mix_ge (raw f x w : Int) (hw : 0 ≤ w ∧ w ≤ 100) (h : 100 * x = w * f + (100 - w) * raw) (hf : 150 ≤ f)
    (hr : 150 ≤ raw) : 150 ≤ x := by
  have h1 : w * 150 ≤ w * f := Int.mul_le_mul_of_nonneg_left hf hw.1
  have h2 : (100 - w) * 150 ≤ (100 - w) * raw := Int.mul_le_mul_of_nonneg_left hr (by omega)
  omega

/-- With torque used at 150 or more, each frame lowers strength by at least 3 steps until 150 (0.600).
From the ceiling 212 (below 45 mph) that takes at most 21 frames. The step rule is checked against the real code. -/
theorem strength_falls (g : Nat → Int) (h0 : g 0 ≤ 212) (hs : ∀ k, g (k + 1) ≤ max 150 (g k - 3)) (n : Nat) :
    g n ≤ max 150 (212 - 3 * n) := by
  induction n with
  | zero => simp; omega
  | succ n ih => have := hs n; omega

theorem strength_down_in_21 (g : Nat → Int) (h0 : g 0 ≤ 212) (hs : ∀ k, g (k + 1) ≤ max 150 (g k - 3)) : g 21 ≤ 150 := by
  have := strength_falls g h0 hs 21; omega

/-- Strength never passes the ceiling, whatever the sensor does. up is the largest rise per frame. -/
theorem never_above_ceiling (g : Nat → Int) (ceil up : Int) (h0 : g 0 ≤ ceil)
    (hs : ∀ k, g (k + 1) ≤ min ceil (g k + up)) (n : Nat) : g n ≤ ceil := by
  cases n with
  | zero => exact h0
  | succ n => have := hs n; omega

#print axioms hand_reaches_filter
#print axioms strength_down_in_21
