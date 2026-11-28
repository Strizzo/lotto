"""Descriptive checks of the regional draw series and comparison with operator records."""
import argparse
import json
from itertools import combinations

import numpy as np
from scipy.stats import chi2, norm

from lotto.data.loader import NUMBER_COLUMNS, load_and_preprocess
from lotto.data.operator import CUTOFF, digest, read_operator
from lotto.evaluation.prediction import CHANCE


def compare(legacy, operator):
    start = operator.date.min()
    left = legacy[legacy.date >= start].set_index(['date', 'wheel'])
    right = operator[(operator.date <= CUTOFF) & operator.wheel.isin(legacy.wheel.unique())].set_index(['date', 'wheel'])
    common = left.index.intersection(right.index)
    a, b = left.loc[common].to_numpy(), right.loc[common].to_numpy()
    different = (np.sort(a, axis=1) != np.sort(b, axis=1)).any(axis=1)
    def keys(index):
        return [f'{day.date()} {wheel}' for day, wheel in index]
    return dict(legacy_only_keys=keys(left.index.difference(right.index)),
                operator_only_keys=keys(right.index.difference(left.index)), shared=len(common), legacy_only=len(left.index.difference(right.index)),
                operator_only=len(right.index.difference(left.index)),
                different_ball_order_or_set=int((a != b).any(axis=1).sum()),
                different_sets=[f'{day.date()} {wheel}' for day, wheel in common[different]])


def diagnostics(frame):
    data = frame.sort_values(['date', 'wheel'])
    numbers = data[NUMBER_COLUMNS].to_numpy()
    counts = np.bincount(numbers.ravel(), minlength=91)[1:]
    expected = len(data) * 5/90
    # The covariance on the 89-dimensional sum-zero subspace is smaller
    # than the multinomial covariance by the finite-population factor 85/89.
    statistic = float(np.sum((counts-expected)**2 / expected) * 89/85)
    overlaps = comparisons = 0
    for _, rows in data.groupby('date', sort=False):
        outcomes = [set(row) for row in rows[NUMBER_COLUMNS].to_numpy()]
        for first, second in combinations(outcomes, 2):
            comparisons += 1
            overlaps += bool(first & second)
    gaps = []
    runs_ps, lag_ps = [], []
    for _, rows in data.groupby('wheel'):
        balls = rows[NUMBER_COLUMNS].to_numpy()
        for number in range(1, 91):
            gaps.extend(np.diff(np.flatnonzero((balls == number).any(axis=1))))
        first = balls[:, 0]
        high = first > 45
        a, n = int(high.sum()), len(high)
        b = n - a
        runs = 1 + int(np.count_nonzero(high[1:] != high[:-1]))
        mean = 1 + 2*a*b/n
        variance = 2*a*b*(2*a*b-n)/(n*n*(n-1))
        runs_ps.append(2*norm.sf(abs(runs - mean)/np.sqrt(variance)))
        for lag in range(1, 51):
            corr = np.corrcoef(first[:-lag], first[lag:])[0, 1]
            lag_ps.append(2*norm.sf(abs(corr)*np.sqrt(n-lag)))
    decades = []
    for decade, rows in data.groupby(data.date.dt.year // 10 * 10):
        observed = np.bincount(rows[NUMBER_COLUMNS].to_numpy().ravel(), minlength=91)[1:]
        deviations = observed / (len(rows)*5/90) - 1
        decades.append(deviations)
    family = 1 + len(runs_ps) + len(lag_ps)
    raw_p = float(chi2.sf(statistic, 89))
    return dict(draws=len(data), dates=data.date.nunique(), wheels=data.wheel.nunique(),
                first=str(data.date.min().date()), last=str(data.date.max().date()),
                marginal_chi2=statistic, marginal_asymptotic_p=raw_p,
                diagnostic_family_size=family, marginal_bonferroni_p=min(1, family*raw_p),
                min_runs_bonferroni_p=min(1, family*min(runs_ps)),
                min_lag_bonferroni_p=min(1, family*min(lag_ps)),
                wheel_pairs=comparisons, shared_number_pairs=overlaps, observed_overlap=overlaps/comparisons,
                chance_overlap=CHANCE, completed_within_wheel_gaps=len(gaps), mean_gap=float(np.mean(gaps)),
                chance_mean_uncensored_gap=18, decades=len(decades),
                number_81_above_expectation_decades=int((np.array(decades)[:, 80] > 0).sum()),
                number_36_above_expectation_decades=int((np.array(decades)[:, 35] > 0).sum()),
                adjacent_decade_mean_correlation=float(np.mean([np.corrcoef(a,b)[0,1] for a,b in zip(decades,decades[1:])])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operator_zip')
    args = parser.parse_args()
    legacy = load_and_preprocess('data/italian_lotto_results.csv')
    operator = read_operator(args.operator_zip)
    print(json.dumps(dict(operator_sha256=digest(operator), comparison=compare(legacy, operator),
                          historical=diagnostics(legacy)), indent=2))


if __name__ == '__main__':
    main()
