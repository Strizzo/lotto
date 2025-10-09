from collections import defaultdict
import pandas as pd
from lotto.analysis.base import BaseAnalysis
from lotto.constants import NUMBERS_PER_DRAW

class CyclicalPatternAnalysis(BaseAnalysis):
    """Look for numbers that appear in cyclical patterns."""
    
    def __init__(self, df, wheel=None, cycles=None, last_n_draws=None):
        super().__init__(df, wheel, k=None, last_n_draws=last_n_draws)
        self.cycles = cycles or [7, 10, 30, 90]
    
    def analyze(self):
        """Perform cyclical pattern analysis."""
        # Sort by date (oldest first for cycle detection)
        df_sorted = self.df.sort_values('date')
        
        # For each number, record all dates it appeared
        number_dates = defaultdict(list)
        for _, row in df_sorted.iterrows():
            date = row['date']
            for i in range(1, NUMBERS_PER_DRAW + 1):
                number = row[f'number{i}']
                number_dates[number].append(date)
        
        # Analyze intervals between appearances
        cyclical_numbers = {}
        for number, dates in number_dates.items():
            if len(dates) < 5:  # Need enough data points
                continue
                
            intervals = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]
            
            # Check if intervals cluster around any of our cycle lengths
            for cycle in self.cycles:
                cycle_matches = sum(1 for interval in intervals 
                                  if cycle * 0.8 <= interval <= cycle * 1.2)
                cycle_ratio = cycle_matches / len(intervals) if intervals else 0
                
                if cycle_ratio > 0.3:  # If 30% of appearances follow the cycle
                    if number not in cyclical_numbers:
                        cyclical_numbers[number] = []
                    cyclical_numbers[number].append({
                        'cycle_length': cycle,
                        'match_ratio': cycle_ratio,
                        'last_appearance': dates[-1],
                        'next_predicted': dates[-1] + pd.Timedelta(days=cycle)
                    })
        
        return cyclical_numbers