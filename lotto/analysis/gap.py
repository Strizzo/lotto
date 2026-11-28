from collections import defaultdict
from itertools import combinations
from lotto.data.loader import NUMBER_COLUMNS
from lotto.analysis.base import BaseAnalysis

class GapAnalysis(BaseAnalysis):
    """
    Perform gap analysis for combinations of k numbers.
    
    Parameters:
    - df: DataFrame with historical data
    - wheel: Specific wheel to analyze (None for all wheels)
    - k: Size of combinations (2 for pairs, 3 for triplets, 4 for quadruplets)
    
    Returns:
    - Dictionary mapping combinations to their current gap and average gap
    """
    
    def analyze(self):
        """Perform gap analysis."""
        # Sort by date (oldest first)
        df_sorted = self.df.sort_values('date')
        
        # Initialize dictionaries to track gaps
        last_appearance = {}
        all_gaps = defaultdict(list)
        
        # Process draws from oldest to newest
        for date, *numbers in df_sorted[['date', *NUMBER_COLUMNS]].itertuples(index=False, name=None):
            combs = combinations(sorted(numbers), self.k)
            
            # For each combination drawn in this draw
            for comb in combs:
                # If seen before, calculate gap
                if comb in last_appearance:
                    gap_days = (date - last_appearance[comb]).days
                    all_gaps[comb].append(gap_days)
                
                # Update last seen date
                last_appearance[comb] = date
        
        # Calculate current gap and average gap
        latest_date = df_sorted['date'].max()
        result = {}
        
        for comb, last_date in last_appearance.items():
            # Calculate current gap
            current_gap = (latest_date - last_date).days
            
            # Calculate average gap
            if all_gaps[comb]:
                avg_gap = sum(all_gaps[comb]) / len(all_gaps[comb])
            else:
                # Seen only once, use a default value
                avg_gap = 365
            
            result[comb] = {'current_gap': current_gap, 'avg_gap': avg_gap}
        
        return result