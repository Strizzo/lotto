import numpy as np
import pandas as pd

from lotto.constants import NUMBERS_PER_DRAW, TOTAL_NUMBERS, WHEEL_NAMES


NUMBER_COLUMNS = [f'number{i}' for i in range(1, NUMBERS_PER_DRAW + 1)]


def load_data(filepath):
    """Read a wheel-draw CSV and parse its draw dates."""
    return pd.read_csv(filepath, parse_dates=['date'])


def preprocess_data(df):
    """Remove all-zero placeholders. Reject ambiguous or malformed draws."""
    draws = df[['date', 'wheel', *NUMBER_COLUMNS]].copy()
    draws['date'] = pd.to_datetime(draws['date'], errors='raise')
    if draws.date.isna().any() or not draws.date.eq(draws.date.dt.normalize()).all():
        raise ValueError("Expected a calendar date for each draw")
    if not draws.wheel.isin(WHEEL_NAMES).all() or draws.duplicated(['date', 'wheel']).any():
        raise ValueError("Unknown wheel or duplicate date/wheel key")
    values = draws[NUMBER_COLUMNS].apply(pd.to_numeric, errors='raise')
    present = ~values.eq(0).all(axis=1)
    values = values.loc[present].to_numpy(dtype=float)
    if (not np.isfinite(values).all() or not (values == np.floor(values)).all()
            or (values < 1).any() or (values > TOTAL_NUMBERS).any()
            or (np.diff(np.sort(values, axis=1), axis=1) == 0).any()):
        raise ValueError("Expected five distinct integers in 1..90 or five zero placeholders")
    draws = draws.loc[present].copy()
    draws[NUMBER_COLUMNS] = values.astype(int)
    return draws.sort_values(['date', 'wheel'], ascending=[False, True]).reset_index(drop=True)


def load_and_preprocess(filepath):
    return preprocess_data(load_data(filepath))
