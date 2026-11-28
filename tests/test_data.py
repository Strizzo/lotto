import unittest

import pandas as pd

from lotto.data.transformers import add_lag_features
from lotto.data.loader import NUMBER_COLUMNS, preprocess_data


def frame(rows):
    return pd.DataFrame(rows, columns=['date', 'wheel', *NUMBER_COLUMNS])


class DrawValidation(unittest.TestCase):
    def test_placeholders_and_order(self):
        draws = frame([['2020-01-01', 'Bari', 0, 0, 0, 0, 0], ['2020-01-02', 'Roma', 90, 60, 30, 2, 1]])
        self.assertEqual(preprocess_data(draws)[NUMBER_COLUMNS].values.tolist(), [[90, 60, 30, 2, 1]])

    def test_ambiguous_rows_fail(self):
        row = ['2020-01-01', 'Bari', 1, 2, 3, 4, 5]
        for last in [0, 4, 5.5, 91, None]:
            with self.subTest(last=last), self.assertRaises(ValueError):
                preprocess_data(frame([row[:-1] + [last]]))
        with self.assertRaises(ValueError):
            preprocess_data(frame([row, row]))

    def test_lags_follow_the_previous_draw_on_each_wheel(self):
        rows = [['2020-01-02', 'Roma', 5, 4, 3, 2, 1], ['2020-01-01', 'Bari', 60, 4, 3, 2, 1],
                ['2020-01-01', 'Roma', 90, 4, 3, 2, 1]]
        data = add_lag_features(preprocess_data(frame(rows)), lags=[1])
        self.assertEqual(data.loc[0, 'Roma_lag1_number1'], 90)
        self.assertEqual(data.loc[0, 'Roma_lag1_date'], pd.Timestamp('2020-01-01'))
        self.assertTrue(data['Bari_lag1_number1'].isna().all())
