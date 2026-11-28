from collections import Counter
from lotto.analysis.base import BaseAnalysis
from lotto.constants import NUMBERS_PER_DRAW, TOTAL_NUMBERS

class HotColdAnalysis(BaseAnalysis):
    """Identify hot (frequently drawn) and cold (rarely drawn) numbers."""
    
    def __init__(self, df, wheel=None, window_sizes=None, last_n_draws=None):
        super().__init__(df, wheel, k=None, last_n_draws=last_n_draws)
        self.window_sizes = window_sizes or [10, 20, 50]
    
    def analyze(self):
        """Perform hot-cold analysis."""
        # Sort by date (most recent first)
        df_sorted = self.df.sort_values('date', ascending=False)
        
        # Analyze patterns for different window sizes
        results = {}
        for size in self.window_sizes:
            # Limit to window size
            recent_draws = df_sorted.head(size)
            
            # Count recent appearances
            num_counts = Counter()
            for _, row in recent_draws.iterrows():
                for i in range(1, NUMBERS_PER_DRAW + 1):
                    num_counts[row[f'number{i}']] += 1
            
            # Calculate expected appearances in window
            expected = len(recent_draws) * NUMBERS_PER_DRAW / TOTAL_NUMBERS
            
            # Find hot and cold numbers
            hot_numbers = [num for num, count in num_counts.items() if count > expected * 1.5]
            cold_numbers = [num for num in range(1, TOTAL_NUMBERS+1) 
                            if num_counts[num] < expected * 0.5]
            
            results[size] = {
                'hot': sorted(hot_numbers),
                'cold': sorted(cold_numbers),
                'expected_frequency': NUMBERS_PER_DRAW / TOTAL_NUMBERS
            }
        
        return results