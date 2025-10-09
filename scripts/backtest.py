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
from lotto.evaluation.backtest import Backtest
from lotto.evaluation.metrics import evaluate_strategy
from lotto.utils.formatting import format_backtest_results

def main():
    """Main function to backtest betting strategies."""
    parser = argparse.ArgumentParser(description='Backtest Italian Lotto betting strategies.')
    parser.add_argument('data_path', type=str, help='Path to CSV file with historical data')
    parser.add_argument('budget', type=float, help='Budget for betting in euros')
    parser.add_argument('--wheel', type=str, help='Specific wheel to focus on (default: all wheels)')
    parser.add_argument('--past_draws', type=int, default=100, 
                        help='Number of past draws to consider for each test (default: 100)')
    parser.add_argument('--kelly_fraction', type=float, default=0.25, 
                        help='Fraction of Kelly criterion to use (default: 0.25)')
    parser.add_argument('--strategy', type=str, default='combined',
                        choices=['standard', 'hot_cold', 'cycles', 'properties', 'combined'],
                        help='Strategy to backtest (default: combined)')
    parser.add_argument('--start_index', type=int, help='Starting index for backtest (default: past_draws + 10)')
    parser.add_argument('--end_index', type=int, help='Ending index for backtest (default: all available data)')
    parser.add_argument('--step', type=int, default=1, help='Step size for backtest iterations (default: 1)')
    
    args = parser.parse_args()
    
    # Load and preprocess data
    df = load_and_preprocess(args.data_path)
    
    # Select strategy class
    strategy_classes = {
        'standard': StandardStrategy,
        'hot_cold': HotColdStrategy,
        'cycles': CyclesStrategy,
        'properties': PropertiesStrategy,
        'combined': CombinedStrategy
    }
    
    strategy_class = strategy_classes[args.strategy]
    
    # Initialize backtest
    backtest = Backtest(
        df, strategy_class, args.budget, wheel=args.wheel,
        last_n_draws=args.past_draws, kelly_fraction=args.kelly_fraction
    )
    
    # Run backtest
    results = backtest.run(
        start_index=args.start_index,
        end_index=args.end_index,
        step=args.step
    )
    
    # Evaluate and print results
    evaluation = evaluate_strategy(results)
    
    print(f"===== BACKTEST RESULTS: {args.strategy.upper()} STRATEGY =====")
    print(f"Total Tests: {results['total_tests']}")
    print(f"Total Investment: €{results['total_investment']:.2f}")
    print(f"Total Winnings: €{results['total_winnings']:.2f}")
    print(f"Total Profit: €{results['total_profit']:.2f}")
    print(f"Overall ROI: {results['overall_roi']*100:.2f}%")
    print(f"Win Rate: {results['win_rate']*100:.2f}%")
    print("")
    print("===== ADVANCED METRICS =====")
    print(f"Sharpe Ratio: {evaluation['sharpe_ratio']:.4f}")
    print(f"Max Drawdown: {evaluation['max_drawdown']*100:.2f}%")
    print(f"Average Bet Size: €{evaluation['avg_bet_size']:.2f}")
    
    # Output detailed results if requested
    if args.step == 1:  # Only show detailed results if not skipping tests
        print("")
        print("Would you like to see detailed results for each test? (y/n)")
        show_details = input().lower() == 'y'
        
        if show_details:
            formatted_results = format_backtest_results(results)
            print("\n" + formatted_results)

if __name__ == '__main__':
    main()