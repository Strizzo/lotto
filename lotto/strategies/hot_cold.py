from itertools import combinations
from lotto.strategies.base import BaseStrategy
from lotto.analysis.hot_cold import HotColdAnalysis
from lotto.strategies.kelly import kelly_criterion, normalize_kelly_fractions, allocate_budget
from lotto.constants import PAYOUTS, BET_TYPES, NUMBERS_PER_DRAW, TOTAL_NUMBERS
from scipy.special import comb as scipy_comb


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
                hot_combinations = list(combinations(sorted(hot_numbers), k))

                # Use frequency analysis approach similar to StandardStrategy
                # Calculate actual observed frequency for hot number combinations
                from lotto.utils.combinatorics import get_draw_combinations
                from collections import Counter

                # Count how often these hot combinations appear
                all_combs = []
                for _, row in wheel_df.iterrows():
                    combs = get_draw_combinations(row, k)
                    all_combs.extend(combs)

                frequencies = Counter(all_combs)
                n_draws = len(wheel_df)

                # Calculate expected value for each hot combination
                for comb in hot_combinations:
                    # Get observed frequency (or 0 if never seen)
                    observed_count = frequencies.get(comb, 0)
                    frequency = observed_count / n_draws if n_draws > 0 else 0

                    # Use frequency as probability estimate (like StandardStrategy)
                    if frequency > 0:
                        prob = frequency
                    else:
                        # If never seen, use small boost over theoretical
                        theoretical_prob = 1 / scipy_comb(TOTAL_NUMBERS, k)
                        prob = theoretical_prob * 2  # 2x boost for hot combinations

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