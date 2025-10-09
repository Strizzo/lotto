from collections import Counter
from lotto.analysis.base import BaseAnalysis
from lotto.utils.combinatorics import get_draw_combinations

class FrequencyAnalysis(BaseAnalysis):
    """
    Perform frequency analysis for combinations of k numbers.
    
    Parameters:
    - df: DataFrame with historical data
    - wheel: Specific wheel to analyze (None for all wheels)
    - k: Size of combinations (2 for pairs, 3 for triplets, 4 for quadruplets)
    - last_n_draws: Limit analysis to last n draws (None for all)
    
    Returns:
    - Dictionary mapping combinations to their frequencies
    """
    
    def analyze(self):
        """Perform frequency analysis."""
        # Generate all combinations for each draw
        all_combs = []
        for _, row in self.df.iterrows():
            combs = get_draw_combinations(row, self.k)
            all_combs.extend(combs)
        
        # Count frequencies
        frequencies = Counter(all_combs)
        
        # Calculate total number of draws
        n_draws = len(self.df)
        
        # Convert to dictionary with normalized frequencies
        result = {comb: count / n_draws for comb, count in frequencies.items()}
        
        return result