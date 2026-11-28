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
                        help='Number of complete prior draw dates (default: 100)')
    parser.add_argument('--kelly_fraction', type=float, default=0.25, 
                        help='Fraction of Kelly criterion to use (default: 0.25)')
    parser.add_argument('--strategy', type=str, default='combined',
                        choices=['standard', 'hot_cold', 'cycles', 'properties', 'combined'],
                        help='Strategy to backtest (default: combined)')
    parser.add_argument('--start_index', type=int, help='First date index to score (default: past_draws)')
    parser.add_argument('--end_index', type=int, help='Exclusive ending date index (default: all dates)')
    parser.add_argument('--step', type=int, default=1, help='Step size in draw dates (default: 1)')
    
    parser.add_argument('--details', action='store_true', help='Print results for every scored date')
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
    print(f"Profitable share of active dates: {results['win_rate']*100:.2f}%")
    print(f"Tickets hit: {results['hits']} of {results['tickets']} (chance expectation {results['expected_hits']:.2f})")
    print(f"Chance gross winnings for identical stakes: €{results['expected_winnings']:.2f}")
    print("")
    print("===== ADVANCED METRICS =====")
    print(f"Mean / SD of active-date returns: {evaluation['sharpe_ratio']:.4f}")
    print(f"Max drawdown on prefunded stakes: {evaluation['max_drawdown']*100:.2f}%")
    print(f"Average ticket stake: €{evaluation['avg_bet_size']:.2f}")
    
    if args.details:
        print(format_backtest_results(results))

if __name__ == '__main__':
    main()