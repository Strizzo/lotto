from collections import Counter
import pandas as pd
from lotto.analysis.base import BaseAnalysis
from lotto.utils.combinatorics import get_draw_combinations
from lotto.constants import WHEEL_NAMES

class WheelCorrelationAnalysis(BaseAnalysis):
    """Analyze if numbers appearing on one wheel predict appearances on other wheels."""
    
    def __init__(self, df, days_ahead=7, last_n_draws=None):
        super().__init__(df, wheel=None, k=None, last_n_draws=last_n_draws)
        self.days_ahead = days_ahead
    
    def analyze(self):
        """Analyze correlations between wheels."""
        correlations = []
        
        # Sort by date (oldest first)
        df_sorted = self.df.sort_values('date')
        
        for wheel1 in WHEEL_NAMES:
            for wheel2 in WHEEL_NAMES:
                if wheel1 == wheel2:
                    continue
                    
                # Get draws for each wheel
                wheel1_data = df_sorted[df_sorted['wheel'] == wheel1]
                wheel2_data = df_sorted[df_sorted['wheel'] == wheel2]
                
                # For each draw on wheel1, check if numbers appear soon after on wheel2
                for _, row1 in wheel1_data.iterrows():
                    date1 = row1['date']
                    numbers1 = [row1[f'number{i}'] for i in range(1, 6)]
                    
                    # Look at draws on wheel2 within days_ahead of date1
                    future_draws = wheel2_data[(wheel2_data['date'] > date1) & 
                                              (wheel2_data['date'] <= date1 + pd.Timedelta(days=self.days_ahead))]
                    
                    for _, row2 in future_draws.iterrows():
                        date2 = row2['date']
                        days_between = (date2 - date1).days
                        numbers2 = [row2[f'number{i}'] for i in range(1, 6)]
                        
                        # Check for matching numbers
                        matches = set(numbers1).intersection(set(numbers2))
                        if len(matches) >= 2:
                            correlations.append({
                                'from_wheel': wheel1,
                                'to_wheel': wheel2,
                                'days_between': days_between,
                                'matching_numbers': sorted(list(matches)),
                                'from_date': date1,
                                'to_date': date2
                            })
        
        # Find the most consistent patterns
        pattern_counts = Counter()
        for corr in correlations:
            key = (corr['from_wheel'], corr['to_wheel'], 
                   tuple(corr['matching_numbers']), corr['days_between'])
            pattern_counts[key] += 1
        
        significant_patterns = [
            {'wheels': f"{k[0]} → {k[1]}", 
             'numbers': k[2], 
             'days': k[3], 
             'occurrences': v}
            for k, v in pattern_counts.items() 
            if v >= 3  # Pattern has occurred at least 3 times
        ]
        
        return sorted(significant_patterns, key=lambda x: x['occurrences'], reverse=True)