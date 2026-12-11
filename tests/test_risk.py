import sys, unittest
sys.path.insert(0, ".")
from tailrisk.risk import gbm_prob_below, slippage_frac, max_position_usd, risk_report
from tailrisk.sample import sample_token


class TestRisk(unittest.TestCase):
    def test_gbm_monotonic_in_sigma(self):
        self.assertLess(gbm_prob_below(1, 0.5, 1.0, 7), gbm_prob_below(1, 0.5, 3.0, 7))

    def test_slippage(self):
        self.assertAlmostEqual(slippage_frac(1000, 1000), 0.5)

    def test_liquidity_binds_on_thin_pool(self):
        usd, binding = max_position_usd(10_000, 0.01, 0.5, pool_reserve_usd=10_000)
        self.assertEqual(binding, "liquidity_slippage")
        self.assertLess(usd, 250)

    def test_sample_report(self):
        r = risk_report(intended_usd=500, risk_budget_usd=50, **sample_token())
        self.assertTrue(0 <= r["risk_score_0_100"] <= 100)
        self.assertTrue(r["flags"])  # young pool + concentration must flag


if __name__ == "__main__":
    unittest.main()
