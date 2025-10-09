import argparse
import sys
import os
import time
import pandas as pd
from tabulate import tabulate
from datetime import datetime

# Try to import matplotlib, but continue if it fails
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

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

def run_all_backtests(df, budget, wheel=None, past_draws=100, kelly_fraction=0.25, 
                      start_index=None, end_index=None, step=1):
    """Run backtests for all strategies and return a comparison of results."""
    
    # All strategies to test
    strategies = {
        'standard': StandardStrategy,
        'hot_cold': HotColdStrategy,
        'cycles': CyclesStrategy,
        'properties': PropertiesStrategy,
        'combined': CombinedStrategy
    }
    
    # Store results for each strategy
    all_results = {}
    all_evaluations = {}
    
    # Total number of strategies
    total_strategies = len(strategies)
    current_strategy = 0
    
    # Run backtest for each strategy
    for name, strategy_class in strategies.items():
        current_strategy += 1
        print(f"\n[{current_strategy}/{total_strategies}] Backtesting {name.upper()} strategy...")
        
        backtest = Backtest(
            df, strategy_class, budget, wheel=wheel,
            last_n_draws=past_draws, kelly_fraction=kelly_fraction
        )
        
        # Time the execution
        start_time = time.time()
        
        results = backtest.run(
            start_index=start_index,
            end_index=end_index,
            step=step,
            verbose=True
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Calculate time per test
        time_per_test = execution_time / results['total_tests'] if results['total_tests'] > 0 else 0
        
        evaluation = evaluate_strategy(results)
        
        all_results[name] = results
        all_evaluations[name] = evaluation
        
        print(f"  Completed {name} strategy in {execution_time:.1f} seconds ({time_per_test:.2f}s per test)")
        print(f"  ROI: {results['overall_roi']*100:.2f}%, Win Rate: {results['win_rate']*100:.2f}%")
        
        if results['overall_roi'] > 10.0:
            print(f"  WARNING: Unusually high ROI detected in {name} strategy. Verify results.")
            print(f"    Tests: {results['total_tests']}, Investment: €{results['total_investment']:.2f}, Winnings: €{results['total_winnings']:.2f}")
    
    return all_results, all_evaluations

def create_comparison_table(all_evaluations):
    """Create a comparison table of all strategy evaluations."""
    
    # Create dataframe from evaluations
    df = pd.DataFrame(all_evaluations).T
    
    # Format columns for display
    df['roi'] = df['roi'].apply(lambda x: f"{x*100:.2f}%")
    df['win_rate'] = df['win_rate'].apply(lambda x: f"{x*100:.2f}%")
    df['max_drawdown'] = df['max_drawdown'].apply(lambda x: f"{x*100:.2f}%")
    df['sharpe_ratio'] = df['sharpe_ratio'].apply(lambda x: f"{x:.4f}")
    df['avg_bet_size'] = df['avg_bet_size'].apply(lambda x: f"€{x:.2f}")
    df['total_bets'] = df['total_bets'].apply(lambda x: int(x))
    
    # Rename columns for clarity
    df.columns = [
        'ROI', 'Win Rate', 'Sharpe Ratio', 'Max Drawdown', 
        'Avg. Bet Size', 'Total Bets'
    ]
    
    # Rename index for display
    df.index = [s.capitalize() for s in df.index]
    
    return df

def plot_performance_comparison(all_results, save_path=None):
    """Create plots comparing the performance of different strategies."""
    
    # Extract cumulative returns for each strategy
    strategy_returns = {}
    strategy_dates = {}
    
    for strategy_name, results in all_results.items():
        detailed = results.get('detailed_results', [])
        if not detailed:
            continue
            
        # Sort by date
        detailed = sorted(detailed, key=lambda x: x['date'])
        
        # Calculate cumulative returns
        cumulative_return = 0
        returns = []
        dates = []
        
        for result in detailed:
            cumulative_return += result['profit']
            returns.append(cumulative_return)
            dates.append(result['date'])

        strategy_returns[strategy_name] = returns
        strategy_dates[strategy_name] = dates

    # Create plot (only if matplotlib is available)
    if HAS_MATPLOTLIB:
        plt.figure(figsize=(12, 8))

        for strategy_name, returns in strategy_returns.items():
            dates = strategy_dates[strategy_name]
            plt.plot(dates, returns, label=strategy_name.capitalize())

        plt.axhline(y=0, color='r', linestyle='-', alpha=0.3)
        plt.xlabel('Date')
        plt.ylabel('Cumulative Profit (€)')
        plt.title('Strategy Performance Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Format x-axis dates
        plt.gcf().autofmt_xdate()

        # Save or show
        if save_path:
            plt.savefig(save_path, bbox_inches='tight')
        else:
            plt.show()
    else:
        print("Matplotlib not available, skipping plot generation")

def create_detailed_report(all_results, all_evaluations, save_path=None):
    """Create a detailed report of the backtest results."""
    
    # Create timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create report string
    report = f"# Italian Lotto Strategy Backtest Report\n\n"
    report += f"Generated: {timestamp}\n\n"
    
    # Add summary table
    comparison_df = create_comparison_table(all_evaluations)
    report += "## Strategy Comparison\n\n"
    report += tabulate(comparison_df, headers='keys', tablefmt='pipe') + "\n\n"
    
    # Add detailed statistics for each strategy
    report += "## Detailed Statistics\n\n"
    
    for strategy_name, results in all_results.items():
        report += f"### {strategy_name.capitalize()} Strategy\n\n"
        report += f"- Total Tests: {results['total_tests']}\n"
        report += f"- Total Investment: €{results['total_investment']:.2f}\n"
        report += f"- Total Winnings: €{results['total_winnings']:.2f}\n"
        report += f"- Total Profit: €{results['total_profit']:.2f}\n"
        report += f"- Overall ROI: {results['overall_roi']*100:.2f}%\n"
        report += f"- Win Rate: {results['win_rate']*100:.2f}%\n\n"
    
    # Save or return report
    if save_path:
        with open(save_path, 'w') as f:
            f.write(report)
        return f"Report saved to {save_path}"
    else:
        return report

def main():
    """Main function to backtest all strategies and compare results."""
    parser = argparse.ArgumentParser(description='Backtest all Italian Lotto betting strategies.')
    parser.add_argument('data_path', type=str, help='Path to CSV file with historical data')
    parser.add_argument('budget', type=float, help='Budget for betting in euros')
    parser.add_argument('--wheel', type=str, help='Specific wheel to focus on (default: all wheels)')
    parser.add_argument('--past_draws', type=int, default=100, 
                        help='Number of past draws to consider for each test (default: 100)')
    parser.add_argument('--kelly_fraction', type=float, default=0.25, 
                        help='Fraction of Kelly criterion to use (default: 0.25)')
    parser.add_argument('--start_index', type=int, help='Starting index for backtest (default: past_draws + 10)')
    parser.add_argument('--end_index', type=int, help='Ending index for backtest (default: all available data)')
    parser.add_argument('--step', type=int, default=1, help='Step size for backtest iterations (default: 1)')
    parser.add_argument('--save_report', type=str, help='Path to save detailed report (markdown format)')
    parser.add_argument('--save_plot', type=str, help='Path to save performance plot')
    
    args = parser.parse_args()
    
    # Load and preprocess data
    print(f"[1/4] Loading data from {args.data_path}...")
    start_time = time.time()
    df = load_and_preprocess(args.data_path)
    load_time = time.time() - start_time
    print(f"Data loaded: {len(df)} records ({load_time:.1f}s)")
    
    # Run all backtests
    print(f"\n[2/4] Running backtests for all strategies...")
    print(f"Test configuration: budget=€{args.budget}, past_draws={args.past_draws}, kelly={args.kelly_fraction}")
    if args.wheel:
        print(f"Focusing on wheel: {args.wheel}")
    backtest_start = time.time()
    all_results, all_evaluations = run_all_backtests(
        df, args.budget, wheel=args.wheel,
        past_draws=args.past_draws, kelly_fraction=args.kelly_fraction,
        start_index=args.start_index, end_index=args.end_index, step=args.step
    )
    backtest_time = time.time() - backtest_start
    print(f"\nAll backtests completed in {backtest_time:.1f} seconds")
    
    # Create comparison table
    print(f"\n[3/4] Generating comparison reports...")
    comparison_df = create_comparison_table(all_evaluations)
    
    # Display table
    print("\n===== STRATEGY COMPARISON =====")
    print(tabulate(comparison_df, headers='keys', tablefmt='grid'))
    
    # Find best strategy for each metric
    raw_df = pd.DataFrame(all_evaluations).T
    best_roi = raw_df['roi'].idxmax()
    best_win_rate = raw_df['win_rate'].idxmax()
    best_sharpe = raw_df['sharpe_ratio'].idxmax()
    least_drawdown = raw_df['max_drawdown'].idxmin()
    
    print("\n===== BEST PERFORMING STRATEGIES =====")
    print(f"Best ROI: {best_roi.capitalize()} ({raw_df.loc[best_roi, 'roi']*100:.2f}%)")
    print(f"Best Win Rate: {best_win_rate.capitalize()} ({raw_df.loc[best_win_rate, 'win_rate']*100:.2f}%)")
    print(f"Best Risk-Adjusted Return (Sharpe): {best_sharpe.capitalize()} ({raw_df.loc[best_sharpe, 'sharpe_ratio']:.4f})")
    print(f"Lowest Drawdown: {least_drawdown.capitalize()} ({raw_df.loc[least_drawdown, 'max_drawdown']*100:.2f}%)")
    
    # Create and save plot if requested
    if any(result['total_tests'] > 0 for result in all_results.values()):
        if args.save_plot:
            print(f"\nSaving performance plot to {args.save_plot}...")
            plot_performance_comparison(all_results, args.save_plot)
        else:
            print("\nPlot the performance comparison? (y/n)")
            if input().lower() == 'y':
                plot_performance_comparison(all_results)
    
    # Create and save detailed report if requested
    if args.save_report:
        print(f"\nSaving detailed report to {args.save_report}...")
        create_detailed_report(all_results, all_evaluations, args.save_report)
    
    print("\nBacktesting complete!")

if __name__ == '__main__':
    main()