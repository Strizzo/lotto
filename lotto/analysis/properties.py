from collections import defaultdict
from lotto.analysis.base import BaseAnalysis
from lotto.constants import NUMBERS_PER_DRAW, PRIME_NUMBERS, FIBONACCI_NUMBERS

class NumberPropertiesAnalysis(BaseAnalysis):
    """Analyze if certain number properties appear more frequently than expected."""
    
    def analyze(self):
        """Perform number properties analysis."""
        # Track various properties
        properties = {
            'even': 0,
            'odd': 0,
            'prime': 0,
            'fibonacci': 0,
            'low': 0,     # 1-30
            'medium': 0,  # 31-60
            'high': 0,    # 61-90
            'digital_root': defaultdict(int)
        }
        
        total_numbers = 0
        for _, row in self.df.iterrows():
            for i in range(1, NUMBERS_PER_DRAW + 1):
                num = row[f'number{i}']
                total_numbers += 1
                
                # Check properties
                if num % 2 == 0:
                    properties['even'] += 1
                else:
                    properties['odd'] += 1
                    
                if num in PRIME_NUMBERS:
                    properties['prime'] += 1
                    
                if num in FIBONACCI_NUMBERS:
                    properties['fibonacci'] += 1
                    
                if num <= 30:
                    properties['low'] += 1
                elif num <= 60:
                    properties['medium'] += 1
                else:
                    properties['high'] += 1
                    
                # Calculate digital root (sum of digits until single digit)
                digital_root = num
                while digital_root >= 10:
                    digital_root = sum(int(digit) for digit in str(digital_root))
                properties['digital_root'][digital_root] += 1
        
        # Calculate expected vs actual frequencies
        results = {}
        
        # Even/odd (expected 50/50)
        results['even_odd'] = {
            'even': properties['even'] / total_numbers,
            'odd': properties['odd'] / total_numbers,
            'expected': 0.5,
            'bias': abs(0.5 - properties['even'] / total_numbers)
        }
        
        # Prime (expected ~25%)
        expected_prime = len(PRIME_NUMBERS) / 90
        results['prime'] = {
            'actual': properties['prime'] / total_numbers,
            'expected': expected_prime,
            'bias': abs(expected_prime - properties['prime'] / total_numbers)
        }
        
        # Fibonacci (expected ~11%)
        expected_fib = len(FIBONACCI_NUMBERS) / 90
        results['fibonacci'] = {
            'actual': properties['fibonacci'] / total_numbers,
            'expected': expected_fib,
            'bias': abs(expected_fib - properties['fibonacci'] / total_numbers)
        }
        
        # Range distribution (expected ~33% each)
        results['ranges'] = {
            'low': properties['low'] / total_numbers,
            'medium': properties['medium'] / total_numbers,
            'high': properties['high'] / total_numbers,
            'expected': 1/3,
            'max_bias': max(abs(1/3 - properties['low'] / total_numbers),
                            abs(1/3 - properties['medium'] / total_numbers),
                            abs(1/3 - properties['high'] / total_numbers))
        }
        
        # Digital root (expected ~11% each)
        digital_root_freq = {dr: count / total_numbers 
                             for dr, count in properties['digital_root'].items()}
        results['digital_root'] = {
            'frequencies': digital_root_freq,
            'expected': 1/9,
            'max_bias': max(abs(1/9 - freq) for freq in digital_root_freq.values())
        }
        
        return results