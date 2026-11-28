from math import fsum

import numpy as np

from lotto.data.loader import NUMBER_COLUMNS
from lotto.utils.combinatorics import ticket_probability


class Backtest:
    """Generate one portfolio per date and settle it on the active wheels."""

    def __init__(self, df, strategy_class, budget, wheel=None, last_n_draws=100, kelly_fraction=0.25):
        if last_n_draws < 1 or budget <= 0 or not 0 <= kelly_fraction <= 1:
            raise ValueError("Expected a positive window and budget and a Kelly fraction in [0, 1]")
        self.df = df if wheel is None else df[df.wheel == wheel]
        self.df = self.df.sort_values(['date', 'wheel']).reset_index(drop=True)
        self.dates, self.offsets = np.unique(self.df.date, return_index=True)
        self.offsets = np.append(self.offsets, len(self.df))
        self.strategy_class = strategy_class
        self.budget = budget
        self.wheel = wheel
        self.last_n_draws = last_n_draws
        self.kelly_fraction = kelly_fraction

    def window(self, index):
        left, right = self.offsets[index - self.last_n_draws], self.offsets[index]
        return self.df.iloc[left:right], self.df.iloc[right:self.offsets[index + 1]]

    def run(self, start_index=None, end_index=None, step=1, verbose=True):
        start = self.last_n_draws if start_index is None else start_index
        stop = len(self.dates) if end_index is None else end_index
        if start < self.last_n_draws or stop > len(self.dates) or step < 1:
            raise ValueError("Date indexes must allow a full training window and a positive step")
        results = []
        for i in range(start, stop, step):
            history, target = self.window(i)
            strategy = self.strategy_class(history, self.budget, wheel=self.wheel,
                                           last_n_draws=self.last_n_draws, kelly_fraction=self.kelly_fraction)
            results.append(settle(strategy.generate_bets(), target))
        summary = summarize(results)
        if verbose:
            print(f"Scored {len(results)} dates and {summary['tickets']} tickets")
        return summary


def settle(bets, target):
    """Tickets on absent wheels are void. Keep dates with zero exposure."""
    outcomes = {row[0]: set(row[1:]) for row in target[['wheel', *NUMBER_COLUMNS]].itertuples(index=False, name=None)}
    tickets = [b for b in bets if b['wheel'] in outcomes and b['amount'] > 0]
    hits = [b for b in tickets if outcomes[b['wheel']].issuperset(b['combination'])]
    stake = round(fsum(b['amount'] for b in tickets), 2)
    winnings = round(fsum(b['amount'] * b['payout'] for b in hits), 2)
    return dict(date=target.date.iloc[0], wheel=', '.join(outcomes), tickets=len(tickets), hits=len(hits),
                expected_hits=fsum(ticket_probability(len(b['combination'])) for b in tickets),
                expected_winnings=fsum(b['amount'] * b['payout'] * ticket_probability(len(b['combination']))
                                        for b in tickets), total_bet=stake, winnings=winnings,
                profit=winnings-stake, roi=(winnings-stake)/stake if stake else 0)


def summarize(results):
    totals = {key: sum(r[key] for r in results) for key in
              ('tickets', 'hits', 'expected_hits', 'expected_winnings', 'total_bet', 'winnings')}
    invested = totals.pop('total_bet')
    won = totals.pop('winnings')
    active = sum(r['tickets'] > 0 for r in results)
    return dict(**totals, total_tests=len(results), active_dates=active, total_investment=invested,
                total_winnings=won, total_profit=won-invested, overall_roi=(won-invested)/invested if invested else float('nan'),
                win_rate=sum(r['profit'] > 0 for r in results)/active if active else float('nan'), detailed_results=results)
