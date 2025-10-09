from scipy.special import comb as binom
from lotto.strategies.base import BaseStrategy
from lotto.analysis.frequency import FrequencyAnalysis
from lotto.analysis.gap import GapAnalysis
from lotto.strategies.kelly import kelly_criterion, normalize_kelly_fractions, allocate_budget
from lotto.constants import PAYOUTS, BET_TYPES, TOTAL_NUMBERS

class CyclesStrategy(BaseStrategy):
    """
    Cycles betting strategy based on gap analysis.

    Focuses on combinations that are "overdue" - where the current gap
    since last appearance is significantly larger than the average gap.
    """

    def __init__(self, df, budget, wheel=None, last_n_draws=None, kelly_fraction=0.25):
        super().__init__(df, budget, wheel, last_n_draws)
        self.kelly_fraction = kelly_fraction
        self.overdue_threshold = 1.5  # Consider "overdue" if gap > 1.5x average
    
    def calculate_expected_value(self, frequency, payout, k):
        """
        Calculate the expected value for a bet on a specific combination.
        
        Parameters:
        - frequency: Historical frequency of the combination
        - payout: Payout for the bet type
        - k: Size of the combination
        
        Returns:
        - Expected value for €1 bet
        """
        # Theoretical probability for a purely random draw
        theoretical_prob = 1 / binom(TOTAL_NUMBERS, k)
        
        # If we have historical data showing a frequency different from theoretical,
        # we assume this indicates non-randomness (as per the premise)
        if frequency > 0:
            # Use historical frequency as our probability estimate
            prob = frequency
        else:
            # If we've never seen this combination, use theoretical probability
            prob = theoretical_prob
        
        # Expected value = (probability * payout) - 1
        return (prob * payout) - 1
    
    def generate_bets(self):
        """Generate betting recommendations based on overdue combinations (gap analysis)."""
        # Stores all bets with positive expected value
        positive_ev_bets = []

        # If wheel is None, analyze each wheel separately
        wheels_to_analyze = [self.wheel] if self.wheel else self.df['wheel'].unique()

        for current_wheel in wheels_to_analyze:
            for bet_type, k in BET_TYPES.items():
                payout = PAYOUTS[bet_type]

                # Perform frequency analysis
                freq_analyzer = FrequencyAnalysis(self.df, wheel=current_wheel, k=k, last_n_draws=self.last_n_draws)
                freq_data = freq_analyzer.analyze()

                # Perform gap analysis
                gap_analyzer = GapAnalysis(self.df, wheel=current_wheel, k=k)
                gap_data = gap_analyzer.analyze()

                # Only bet on combinations that are "overdue"
                for comb, freq in freq_data.items():
                    gap_info = gap_data.get(comb, None)

                    # Skip if no gap data or combination never appeared
                    if not gap_info or freq == 0:
                        continue

                    # Calculate gap ratio (current gap / average gap)
                    gap_ratio = gap_info['current_gap'] / gap_info['avg_gap'] if gap_info['avg_gap'] > 0 else 0

                    # Only consider combinations that are overdue
                    if gap_ratio < self.overdue_threshold:
                        continue

                    # Boost frequency based on how overdue it is (up to 3x)
                    overdue_multiplier = min(gap_ratio, 3.0)
                    adjusted_freq = freq * overdue_multiplier

                    # Calculate expected value
                    ev = self.calculate_expected_value(adjusted_freq, payout, k)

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
                            'payout': payout,
                            'gap_ratio': gap_ratio  # Track for analysis
                        })

        # Sort bets by gap ratio (most overdue first), then by EV
        positive_ev_bets.sort(key=lambda x: (x['gap_ratio'], x['expected_value']), reverse=True)

        # Normalize Kelly fractions and allocate budget
        normalized_bets = normalize_kelly_fractions(positive_ev_bets)
        final_bets = allocate_budget(normalized_bets, self.budget)

        return final_bets