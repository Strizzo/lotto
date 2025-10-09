import argparse
import sys
import os

# Add the root directory to the path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lotto.data.loader import load_and_preprocess
from lotto.strategies.standard import StandardStrategy
from lotto.strategies.hot_cold import HotColdStrategy
from lotto.strategies.cycles import CyclesStrategy
from lotto.strategies.properties import PropertiesStrategy
from lotto.strategies.combined import CombinedStrategy
from lotto.utils.formatting import format_betting_strategy

def main():
    """Main function to generate betting strategy."""
    parser = argparse.ArgumentParser(description='Generate Italian Lotto betting strategy.')
    parser.add_argument('data_path', type=str, help='Path to CSV file with historical data')
    parser.add_argument('budget', type=float, help='Budget for betting in euros')
    parser.add_argument('--wheel', type=str, help='Specific wheel to focus on (default: all wheels)')
    parser.add_argument('--past_draws', type=int, default=100, 
                        help='Number of past draws to consider (default: 100)')
    parser.add_argument('--kelly_fraction', type=float, default=0.25, 
                        help='Fraction of Kelly criterion to use (default: 0.25)')
    parser.add_argument('--strategy', type=str, default='combined',
                        choices=['standard', 'hot_cold', 'cycles', 'properties', 'combined'],
                        help='Strategy to use (default: combined)')
    
    args = parser.parse_args()
    
    # Load and preprocess data
    df = load_and_preprocess(args.data_path)
    
    # Select strategy
    strategy_classes = {
        'standard': StandardStrategy,
        'hot_cold': HotColdStrategy,
        'cycles': CyclesStrategy,
        'properties': PropertiesStrategy,
        'combined': CombinedStrategy
    }
    
    selected_strategy = strategy_classes[args.strategy](
        df, args.budget, wheel=args.wheel,
        last_n_draws=args.past_draws, kelly_fraction=args.kelly_fraction
    )
    
    # Generate bets
    bets = selected_strategy.generate_bets()
    
    # Format and print
    result = format_betting_strategy(bets)
    print(result)

if __name__ == '__main__':
    main()