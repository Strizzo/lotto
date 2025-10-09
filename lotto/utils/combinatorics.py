from itertools import combinations
from lotto.constants import NUMBERS_PER_DRAW

def get_combinations(numbers, k):
    """Generate all possible combinations of size k from the set of numbers."""
    return list(combinations(sorted(numbers), k))

def get_draw_combinations(draw_row, k):
    """Get all combinations of size k from a draw row."""
    numbers = [draw_row[f'number{i}'] for i in range(1, NUMBERS_PER_DRAW + 1)]
    return get_combinations(numbers, k)

def generate_all_possible_combinations(k):
    """Generate all possible combinations of k numbers from 1-90."""
    return list(combinations(range(1, 91), k))