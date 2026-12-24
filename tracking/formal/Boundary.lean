import Std
/- Exact cross products for rational scores in fixed units. Positive cost is
   required. This algebra does not assume the cost is fixed on actual turns. -/
namespace SERI
def below (n d m e : Int) : Prop := n * e < m * d

theorem sign_at_zero (n d : Int) : below n d 0 1 ↔ n < 0 := by
  simp [below]

theorem more_adversarial_entropy (benign a b cost : Int)
    (hc : 0 < cost) (h : a < b) :
    below (benign - b) cost (benign - a) cost := by
  exact Int.mul_lt_mul_of_pos_right (Int.sub_lt_sub_left h benign) hc

-- A larger adversarial entropy with a changed denominator can raise the score.
theorem changed_cost_counterexample :
    below (5 - 1) 8 (5 - 2) 3 := by unfold below; decide

theorem tie_is_zero (h : Int) : h - h = 0 := by omega
end SERI
