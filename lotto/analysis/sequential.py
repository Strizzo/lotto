from collections import defaultdict, Counter
from lotto.analysis.base import BaseAnalysis
from lotto.constants import NUMBERS_PER_DRAW

class SequentialDependencyAnalysis(BaseAnalysis):
    """Analyze if numbers in one draw influence the next draw."""
    
    def __init__(self, df, wheel=None, lag=1, last_n_draws=None):
        super().__init__(df, wheel, k=None, last_n_draws=last_n_draws)
        self.lag = lag
    
    def analyze(self):
        """Analyze sequential dependencies."""
        # Sort by date (oldest first for sequential analysis)
        df_sorted = self.df.sort_values('date')
        
        # Create dictionaries to track transitions
        transitions = defaultdict(lambda: defaultdict(int))
        total_appearances = defaultdict(int)
        
        # Analyze each wheel separately
        wheels_to_analyze = [self.wheel] if self.wheel else df_sorted['wheel'].unique()
        
        for wheel_name in wheels_to_analyze:
            wheel_data = df_sorted[df_sorted['wheel'] == wheel_name].copy()
            
            # Get all draws as lists of numbers
            draws = []
            for _, row in wheel_data.iterrows():
                numbers = [row[f'number{i}'] for i in range(1, NUMBERS_PER_DRAW + 1)]
                draws.append((row['date'], sorted(numbers)))
            
            # Track transitions between draws
            for i in range(len(draws) - self.lag):
                current_date, current_draw = draws[i]
                future_date, future_draw = draws[i + self.lag]
                
                for num in current_draw:
                    total_appearances[num] += 1
                    for future_num in future_draw:
                        transitions[num][future_num] += 1
        
        # Calculate conditional probabilities
        patterns = {}
        from lotto.constants import TOTAL_NUMBERS, NUMBERS_PER_DRAW
        
        for num, future_nums in transitions.items():
            for future_num, count in future_nums.items():
                conditional_prob = count / total_appearances[num]
                expected_prob = NUMBERS_PER_DRAW / TOTAL_NUMBERS  # Expected probability
                
                # If conditional probability significantly differs from expected
                if conditional_prob > expected_prob * 1.5:
                    patterns[(num, future_num)] = {
                        'conditional_prob': conditional_prob,
                        'expected_prob': expected_prob,
                        'ratio': conditional_prob / expected_prob
                    }
        
        return sorted(patterns.items(), key=lambda x: x[1]['ratio'], reverse=True)