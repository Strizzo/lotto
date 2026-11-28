"""Walk-forward scoring for a fixed five-number forecast on a single wheel."""
from math import comb

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from lotto.data.loader import NUMBER_COLUMNS

RULES = ('hot', 'cold', 'overdue', 'repeat', 'uniform_control')
CHANCE = 1 - comb(85, 5) / comb(90, 5)


def wheel_forecasts(draws, window, rng):
    """Yield zero-based tickets for each target, before incorporating that target."""
    values = draws.to_numpy(dtype=int) - 1
    counts = np.zeros(90, dtype=int)
    last_seen = np.full(90, -1)
    for i, draw in enumerate(values):
        if i >= window:
            observed_at = np.maximum(last_seen, i - window - 1)
            tickets = (np.argsort(-counts, kind='stable')[:5], np.argsort(counts, kind='stable')[:5],
                       np.argsort(observed_at, kind='stable')[:5], values[i-1], rng.choice(90, 5, replace=False))
            yield i, tickets
            counts[values[i-window]] -= 1
        counts[draw] += 1
        last_seen[draw] = i


def holm(p_values):
    order = np.argsort(p_values)
    adjusted = np.zeros(len(order))
    scaled = np.array(p_values)[order] * np.arange(len(order), 0, -1)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(scaled))
    return adjusted


def evaluate(draws, *, after=None, window=250, seed=20261128):
    if window < 1:
        raise ValueError("A forecast needs a positive training window")
    scores = np.zeros((len(RULES), 6), dtype=int)
    for wheel, group in draws.groupby('wheel', sort=True):
        group = group.sort_values('date')
        numbers = group[NUMBER_COLUMNS]
        actual = numbers.to_numpy() - 1
        dates = group.date.to_numpy()
        rng = np.random.Generator(np.random.PCG64([seed, *wheel.encode('ascii')]))
        for i, tickets in wheel_forecasts(numbers, window, rng):
            if after is None or dates[i] > after:
                outcome = set(actual[i])
                for index, ticket in enumerate(tickets):
                    scores[index, len(outcome.intersection(ticket))] += 1
    rows = []
    for name, tally in zip(RULES, scores):
        total, hits = int(tally.sum()), int(tally[1:].sum())
        if not total:
            raise ValueError("No eligible draws to score")
        test = binomtest(hits, total, CHANCE, alternative='greater')
        ci = binomtest(hits, total).proportion_ci(method='exact')
        rows.append(dict(rule=name, draws=total, hit_draws=hits, rate=hits/total, chance=CHANCE,
                         ci_low=ci.low, ci_high=ci.high, p_greater=test.pvalue,
                         **{f'matches_{k}': int(n) for k, n in enumerate(tally)}))
    result = pd.DataFrame(rows)
    mask = result.rule != 'uniform_control'
    result.loc[mask, 'p_holm'] = holm(result.loc[mask, 'p_greater'])
    return result
