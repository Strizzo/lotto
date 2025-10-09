from itertools import combinations
from scipy.special import comb as binom
from lotto.strategies.base import BaseStrategy
from lotto.analysis.frequency import FrequencyAnalysis
from lotto.analysis.properties import NumberPropertiesAnalysis
from lotto.strategies.kelly import kelly_criterion, normalize_kelly_fractions, allocate_budget
from lotto.constants import PAYOUTS, BET_TYPES, TOTAL_NUMBERS, PRIME_NUMBERS, FIBONACCI_NUMBERS

class PropertiesStrategy(BaseStrategy):
    """
    Properties betting strategy based on number properties analysis.

    Bets on combinations that match historically biased properties
    (even/odd ratio, primes, fibonacci, ranges, etc.)
    """

    def __init__(self, df, budget, wheel=None, last_n_draws=None, kelly_fraction=0.25):
        super().__init__(df, budget, wheel, last_n_draws)
        self.kelly_fraction = kelly_fraction

    def _has_biased_properties(self, combination, properties_data):
        """Check if a combination has properties matching historical biases."""
        k = len(combination)

        # Quick even/odd check (most common filter)
        even_count = sum(1 for n in combination if n % 2 == 0)
        even_ratio = even_count / k
        hist_even_ratio = properties_data['even_odd']['even']

        # Use generous tolerance for matching
        if abs(even_ratio - hist_even_ratio) < 0.4:
            return True

        # Only check primes and fibonacci if even/odd didn't match
        prime_count = sum(1 for n in combination if n in PRIME_NUMBERS)
        prime_ratio = prime_count / k
        hist_prime_ratio = properties_data['prime']['actual']

        if abs(prime_ratio - hist_prime_ratio) < 0.4:
            return True

        fib_count = sum(1 for n in combination if n in FIBONACCI_NUMBERS)
        fib_ratio = fib_count / k
        hist_fib_ratio = properties_data['fibonacci']['actual']

        return abs(fib_ratio - hist_fib_ratio) < 0.4

    def generate_bets(self):
        """Generate betting recommendations based on number properties."""
        positive_ev_bets = []

        # If wheel is None, analyze each wheel separately
        wheels_to_analyze = [self.wheel] if self.wheel else self.df['wheel'].unique()

        for current_wheel in wheels_to_analyze:
            # Analyze number properties for this wheel
            props_analyzer = NumberPropertiesAnalysis(
                self.df, wheel=current_wheel, last_n_draws=self.last_n_draws
            )
            properties_data = props_analyzer.analyze()

            for bet_type, k in BET_TYPES.items():
                payout = PAYOUTS[bet_type]

                # Perform frequency analysis to get base frequencies
                freq_analyzer = FrequencyAnalysis(
                    self.df, wheel=current_wheel, k=k, last_n_draws=self.last_n_draws
                )
                freq_data = freq_analyzer.analyze()

                # First, collect all positive EV bets
                candidates = []
                for comb, freq in freq_data.items():
                    # Skip if never appeared
                    if freq == 0:
                        continue

                    # Use frequency as probability estimate
                    prob = freq
                    ev = (prob * payout) - 1

                    # If positive expected value, it's a candidate
                    if ev > 0:
                        candidates.append((comb, ev, freq))

                # Sort candidates by EV and only check properties for top ones
                # This dramatically reduces the number of property checks
                candidates.sort(key=lambda x: x[1], reverse=True)
                top_candidates = candidates[:100]  # Only check top 100 per wheel/bet_type

                # Now filter by properties
                for comb, ev, freq in top_candidates:
                    # Check if combination has properties matching historical biases
                    has_bias = self._has_biased_properties(comb, properties_data)

                    # Only add if it has biased properties
                    if has_bias:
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

        # Limit to top bets to avoid over-diversification
        # Keep only bets that would get meaningful allocation
        max_bets = min(len(positive_ev_bets), 500)  # Limit to top 500 bets
        positive_ev_bets = positive_ev_bets[:max_bets]

        # Normalize Kelly fractions and allocate budget
        normalized_bets = normalize_kelly_fractions(positive_ev_bets)
        final_bets = allocate_budget(normalized_bets, self.budget)

        return final_bets
