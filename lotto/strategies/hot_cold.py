from itertools import combinations
from lotto.strategies.base import BaseStrategy
from lotto.analysis.hot_cold import HotColdAnalysis
from lotto.strategies.kelly import kelly_criterion, normalize_kelly_fractions, allocate_budget
from lotto.constants import PAYOUTS, BET_TYPES
from lotto.utils.combinatorics import ticket_probability
from lotto.analysis.frequency import FrequencyAnalysis


class HotColdStrategy(BaseStrategy):
    """
    Betting strategy based on hot and cold numbers analysis.
    
    This strategy bets on combinations of hot numbers, which have appeared
    more frequently than expected in recent draws.
    """
    
    def __init__(self, df, budget, wheel=None, last_n_draws=None, kelly_fraction=0.25):
        super().__init__(df, budget, wheel, last_n_draws)
        self.kelly_fraction = kelly_fraction
        self.window_sizes = [10, 30, 50]
    
    def generate_bets(self):
        """Generate betting recommendations based on hot/cold numbers."""
        # Stores all bets with positive expected value
        positive_ev_bets = []

        # If wheel is None, analyze each wheel separately
        wheels_to_analyze = [self.wheel] if self.wheel else self.df['wheel'].unique()

        for current_wheel in wheels_to_analyze:
            # Filter data for current wheel
            wheel_df = self.df[self.df['wheel'] == current_wheel] if current_wheel else self.df

            # Analyze hot/cold patterns
            analyzer = HotColdAnalysis(
                self.df, wheel=current_wheel,
                window_sizes=self.window_sizes,
                last_n_draws=self.last_n_draws
            )
            hot_cold_data = analyzer.analyze()

            # For each bet type, generate combinations of hot numbers
            for bet_type, k in BET_TYPES.items():
                payout = PAYOUTS[bet_type]

                # Get hot numbers from smallest (most recent) window for highest signal
                primary_window = min(self.window_sizes)
                hot_numbers = set(hot_cold_data[primary_window]['hot'])

                # Need at least k hot numbers to form a combination
                if len(hot_numbers) < k:
                    continue

                # Generate combinations of hot numbers
                frequencies = FrequencyAnalysis(wheel_df, k=k, last_n_draws=self.last_n_draws).analyze()
                unseen_prob = 2 * ticket_probability(k)
                if unseen_prob * payout > 1:
                    candidates = combinations(sorted(hot_numbers), k)
                else:
                    candidates = sorted(c for c in frequencies if hot_numbers.issuperset(c))
                for comb in candidates:
                    prob = frequencies.get(comb, unseen_prob)

                    # Calculate expected value
                    ev = (prob * payout) - 1

                    # If positive expected value, add to our list
                    if ev > 0:
                        kelly = kelly_criterion(ev, payout)
                        fractional_kelly_bet = kelly * self.kelly_fraction

                        positive_ev_bets.append({
                            'wheel': current_wheel,
                            'bet_type': bet_type,
                            'combination': comb,
                            'expected_value': ev,
                            'kelly_fraction': fractional_kelly_bet,
                            'payout': payout
                        })
        
        # Sort bets by expected value (descending)
        positive_ev_bets.sort(key=lambda x: x['expected_value'], reverse=True)
        
        # Normalize Kelly fractions and allocate budget
        normalized_bets = normalize_kelly_fractions(positive_ev_bets)
        final_bets = allocate_budget(normalized_bets, self.budget)
        
        return final_bets