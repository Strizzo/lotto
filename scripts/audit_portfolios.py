"""Replay the original strategy portfolios with date-safe accounting."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import chain

import pandas as pd

from lotto.data.loader import load_and_preprocess
from lotto.data.operator import CUTOFF, read_operator
from lotto.evaluation.backtest import Backtest, settle
from lotto.strategies.combined import CombinedStrategy
from lotto.strategies.cycles import CyclesStrategy
from lotto.strategies.hot_cold import HotColdStrategy
from lotto.strategies.properties import PropertiesStrategy
from lotto.strategies.standard import StandardStrategy

STRATEGIES = dict(standard=StandardStrategy, hot_cold=HotColdStrategy, cycles=CyclesStrategy,
                  properties=PropertiesStrategy)


def init_worker(frame):
    global replay
    replay = Backtest(frame, CombinedStrategy, 100, last_n_draws=25)


def score_date(index):
    history, target = replay.window(index)
    portfolios = {name: cls(history, 100, last_n_draws=25).generate_bets() for name, cls in STRATEGIES.items()}
    portfolios['combined'] = CombinedStrategy(history, 100).combine(chain.from_iterable(portfolios.values()))
    return [dict(strategy=name, **settle(bets, target)) for name, bets in portfolios.items()]


def replay_period(frame, period, workers):
    dates = sorted(frame.date.unique())
    indices = range(25, len(dates), 10) if period == 'historical' else [
        i for i, date in enumerate(dates) if i >= 25 and date > CUTOFF]
    with ProcessPoolExecutor(workers, initializer=init_worker, initargs=(frame,)) as pool:
        return pd.DataFrame(chain.from_iterable(pool.map(score_date, indices, chunksize=5))).assign(period=period)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operator_zip')
    parser.add_argument('output_csv')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    periods = [('historical', load_and_preprocess('data/italian_lotto_results.csv')),
               ('replication', read_operator(args.operator_zip))]
    scores = pd.concat([replay_period(data, period, args.workers) for period, data in periods])
    scores.drop(columns=['wheel']).to_csv(args.output_csv, index=False, float_format='%.9f')


if __name__ == '__main__':
    main()
