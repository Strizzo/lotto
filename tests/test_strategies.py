import unittest

from lotto.strategies.kelly import allocate_budget, kelly_criterion


class Allocation(unittest.TestCase):
    def test_budget_after_rounding(self):
        bets = [dict(kelly_fraction=1/6) for _ in range(6)]
        allocated = allocate_budget(bets, 1)
        self.assertEqual(sum(round(b['amount']*100) for b in allocated), 100)
        self.assertAlmostEqual(kelly_criterion(.1, 2), .1)
