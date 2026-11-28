from lotto.strategies.base import BaseStrategy
from lotto.strategies.standard import StandardStrategy
from lotto.strategies.hot_cold import HotColdStrategy
from lotto.strategies.cycles import CyclesStrategy
from lotto.strategies.properties import PropertiesStrategy
from lotto.strategies.kelly import normalize_kelly_fractions, allocate_budget

class CombinedStrategy(BaseStrategy):
    """Combined strategy using multiple analysis techniques."""
    
    def __init__(self, df, budget, wheel=None, last_n_draws=100, kelly_fraction=0.25):
        super().__init__(df, budget, wheel, last_n_draws)
        self.kelly_fraction = kelly_fraction
    
    def generate_bets(self):
        """Generate betting recommendations using multiple strategies."""
        # Initialize all strategies
        strategies = [
            StandardStrategy(self.df, self.budget, self.wheel, self.last_n_draws, self.kelly_fraction),
            HotColdStrategy(self.df, self.budget, self.wheel, self.last_n_draws, self.kelly_fraction),
            CyclesStrategy(self.df, self.budget, self.wheel, self.last_n_draws, self.kelly_fraction),
            PropertiesStrategy(self.df, self.budget, self.wheel, self.last_n_draws, self.kelly_fraction)
        ]
        
        # Collect all positive EV bets from all strategies
        all_bets = []
        for strategy in strategies:
            bets = strategy.generate_bets()
            if bets:
                all_bets.extend(bets)
        
        return self.combine(all_bets)

    def combine(self, all_bets):
        """Merge already generated component portfolios for the same date."""
        # If no positive EV bets found, return empty list
        if not all_bets:
            return []
        
        # Remove duplicates based on wheel, bet_type, and combination
        unique_bets = {}
        for bet in all_bets:
            key = (bet['wheel'], bet['bet_type'], bet['combination'])
            
            # If this bet has a higher EV than a previous duplicate, or is new
            if key not in unique_bets or bet['expected_value'] > unique_bets[key]['expected_value']:
                unique_bets[key] = bet.copy()
        
        # Convert back to list and sort by expected value
        unique_bets = list(unique_bets.values())
        unique_bets.sort(key=lambda x: x['expected_value'], reverse=True)
        
        # Normalize Kelly fractions and allocate budget
        normalized_bets = normalize_kelly_fractions(unique_bets)
        final_bets = allocate_budget(normalized_bets, self.budget)
        
        return final_bets