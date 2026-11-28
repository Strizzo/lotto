import unittest
from math import comb

import numpy as np
import pandas as pd

from lotto.data.loader import NUMBER_COLUMNS, preprocess_data
from lotto.evaluation.backtest import Backtest
from lotto.evaluation.prediction import CHANCE, evaluate, holm, wheel_forecasts
from lotto.utils.combinatorics import ticket_probability
from tests.test_data import frame


class DateSafePortfolio(unittest.TestCase):
    def test_all_wheels_settled_once_and_abstentions_retained(self):
        seen = []

        class Recorder:
            def __init__(self, history, *args, **kwargs):
                seen.append(list(history.date.dt.day))

            def generate_bets(self):
                if len(seen) == 2:
                    return []
                return [dict(wheel=w, combination=(1, 2), amount=1., payout=250.)
                        for w in ('Bari', 'Roma', 'Torino')]

        rows = [[f'2020-01-0{day}', wheel, 1, 2, 3, 4, 5] for day in (3, 1, 2) for wheel in ('Roma', 'Bari')]
        results = Backtest(preprocess_data(frame(rows)), Recorder, 100, last_n_draws=1).run(verbose=False)
        self.assertEqual(seen, [[1, 1], [2, 2]])
        self.assertEqual([results[x] for x in ('total_tests', 'active_dates', 'tickets', 'hits',
                                               'total_investment', 'total_winnings')], [2, 1, 2, 2, 2., 500.])
        self.assertAlmostEqual(results['expected_winnings'], 500 * comb(5, 2)/comb(90, 2))


class Forecasts(unittest.TestCase):
    def test_target_and_future_cannot_change_ticket(self):
        numbers = pd.DataFrame([[1, 2, 3, 4, 5], [2, 3, 4, 5, 6], [10, 20, 30, 40, 50]], columns=NUMBER_COLUMNS)
        def first(data):
            _, tickets = next(wheel_forecasts(data, 2, np.random.default_rng(7)))
            return [t.tolist() for t in tickets]
        tickets = first(numbers)
        numbers.iloc[-1] = [70, 71, 72, 73, 74]
        self.assertEqual(first(numbers), tickets)
        self.assertEqual(tickets[0], [1, 2, 3, 4, 0])
        self.assertEqual(tickets[1], [6, 7, 8, 9, 10])
        self.assertEqual(tickets[1], tickets[2])

    def test_rolling_window_matches_direct_recount(self):
        rng = np.random.default_rng(21)
        values = np.array([rng.choice(90, 5, replace=False) for _ in range(35)])
        for i, tickets in wheel_forecasts(pd.DataFrame(values+1), 8, rng):
            past = values[i-8:i]
            counts = np.bincount(past.ravel(), minlength=90)
            seen = [max([j for j, row in enumerate(past) if n in row], default=-1) for n in range(90)]
            for tick, scores in zip(tickets[:3], (-counts, counts, seen)):
                np.testing.assert_array_equal(tick, np.argsort(scores, kind='stable')[:5])

    def test_planted_repeat_and_date_cutoff(self):
        rows = [[d, w, 11, 12, 13, 14, 15] for d in pd.date_range('2020-01-01', periods=20) for w in ('Bari', 'Roma')]
        result = evaluate(preprocess_data(frame(rows)), window=4, after=pd.Timestamp('2020-01-10')).set_index('rule')
        self.assertEqual(result.at['repeat', 'draws'], 20)
        self.assertEqual(result.at['repeat', 'matches_5'], 20)
        self.assertLess(result.at['repeat', 'p_holm'], .05)
        self.assertTrue(pd.isna(result.at['uniform_control', 'p_holm']))

    def test_null_and_multiple_comparisons(self):
        masses = [comb(5, k)*comb(85, 5-k)/comb(90, 5) for k in range(6)]
        self.assertAlmostEqual(CHANCE, sum(masses[1:]))
        self.assertAlmostEqual(ticket_probability(2), 10/4005)
        np.testing.assert_allclose(holm([.04, .002, .03, .8]), [.09, .008, .09, .8])
