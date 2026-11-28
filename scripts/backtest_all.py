import argparse
import sys
import os
import time
import pandas as pd
from tabulate import tabulate
from datetime import datetime
from multiprocessing import Pool, cpu_count

# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True) if hasattr(sys.stdout, 'reconfigure') else None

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

def run_single_strategy_backtest(args):
    """Worker function to run a single strategy backtest (for parallel execution)."""
    name, strategy_class, df, budget, wheel, past_draws, kelly_fraction, start_index, end_index, step = args

    print(f"\n[STARTED] Backtesting {name.upper()} strategy...")
    sys.stdout.flush()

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

    print(f"  [COMPLETED] {name} strategy in {execution_time:.1f} seconds ({time_per_test:.3f}s per test)")
    print(f"  ROI: {results['overall_roi']*100:.2f}%, Win Rate: {results['win_rate']*100:.2f}%")
    sys.stdout.flush()

    if results['overall_roi'] > 10.0:
        print(f"  WARNING: Unusually high ROI detected in {name} strategy. Verify results.")
        print(f"    Tests: {results['total_tests']}, Investment: €{results['total_investment']:.2f}, Winnings: €{results['total_winnings']:.2f}")
        sys.stdout.flush()

    return name, results, evaluation

def run_all_backtests(df, budget, wheel=None, past_draws=100, kelly_fraction=0.25,
                      start_index=None, end_index=None, step=1, parallel=True):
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

    if parallel:
        # Parallel execution
        num_cores = min(cpu_count(), len(strategies))
        print(f"\nUsing {num_cores} CPU cores for parallel backtesting...")
        sys.stdout.flush()

        # Prepare arguments for each worker
        worker_args = [
            (name, strategy_class, df, budget, wheel, past_draws, kelly_fraction, start_index, end_index, step)
            for name, strategy_class in strategies.items()
        ]

        # Run in parallel
        with Pool(processes=num_cores) as pool:
            results_list = pool.map(run_single_strategy_backtest, worker_args)

        # Collect results
        for name, results, evaluation in results_list:
            all_results[name] = results
            all_evaluations[name] = evaluation
    else:
        # Sequential execution (original behavior)
        total_strategies = len(strategies)
        current_strategy = 0

        for name, strategy_class in strategies.items():
            current_strategy += 1
            print(f"\n[{current_strategy}/{total_strategies}] Backtesting {name.upper()} strategy...")
            sys.stdout.flush()

            _, results, evaluation = run_single_strategy_backtest(
                (name, strategy_class, df, budget, wheel, past_draws, kelly_fraction, start_index, end_index, step)
            )

            all_results[name] = results
            all_evaluations[name] = evaluation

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
        'ROI', 'Profitable active dates', 'Mean/SD per active date', 'Prefunded drawdown',
        'Avg. ticket stake', 'Tickets'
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
        report += f"- Ticket hits: {results['hits']} (chance expectation {results['expected_hits']:.2f})\n"
        report += f"- Expected gross winnings on identical stakes: €{results['expected_winnings']:.2f}\n"
        report += f"- Scored dates: {results['total_tests']}\n"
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
                        help='Number of complete prior draw dates (default: 100)')
    parser.add_argument('--kelly_fraction', type=float, default=0.25, 
                        help='Fraction of Kelly criterion to use (default: 0.25)')
    parser.add_argument('--start_index', type=int, help='First date index to score (default: past_draws)')
    parser.add_argument('--end_index', type=int, help='Exclusive ending date index (default: all dates)')
    parser.add_argument('--step', type=int, default=1, help='Step size in draw dates (default: 1)')
    parser.add_argument('--save_report', type=str, help='Path to save detailed report (markdown format)')
    parser.add_argument('--save_plot', type=str, help='Path to save performance plot')
    parser.add_argument('--parallel', action='store_true', default=True, help='Run strategies in parallel (default: True)')
    parser.add_argument('--no-parallel', dest='parallel', action='store_false', help='Disable parallel processing')

    args = parser.parse_args()

    # Load and preprocess data
    print(f"[1/4] Loading data from {args.data_path}...")
    sys.stdout.flush()
    start_time = time.time()
    df = load_and_preprocess(args.data_path)
    load_time = time.time() - start_time
    print(f"Data loaded: {len(df)} records ({load_time:.1f}s)")
    sys.stdout.flush()

    # Run all backtests
    print(f"\n[2/4] Running backtests for all strategies...")
    print(f"Test configuration: budget=€{args.budget}, past_draws={args.past_draws}, kelly={args.kelly_fraction}, step={args.step}")
    if args.wheel:
        print(f"Focusing on wheel: {args.wheel}")
    print(f"Parallel processing: {'Enabled' if args.parallel else 'Disabled'}")
    sys.stdout.flush()
    backtest_start = time.time()
    all_results, all_evaluations = run_all_backtests(
        df, args.budget, wheel=args.wheel,
        past_draws=args.past_draws, kelly_fraction=args.kelly_fraction,
        start_index=args.start_index, end_index=args.end_index, step=args.step,
        parallel=args.parallel
    )
    backtest_time = time.time() - backtest_start
    print(f"\nAll backtests completed in {backtest_time:.1f} seconds")
    sys.stdout.flush()

    # Create comparison table
    print(f"\n[3/4] Generating comparison reports...")
    sys.stdout.flush()
    comparison_df = create_comparison_table(all_evaluations)

    # Display table
    print("\n===== STRATEGY COMPARISON =====")
    print(tabulate(comparison_df, headers='keys', tablefmt='grid'))
    sys.stdout.flush()

    # Aggregate returns can be dominated by a single rare payout.
    for name, result in all_results.items():
        print(f"{name}: {result['active_dates']}/{result['total_tests']} active dates, "
              f"{result['hits']} winning tickets vs {result['expected_hits']:.2f} expected, "
              f"€{result['total_winnings']:.2f} gross vs €{result['expected_winnings']:.2f} expected")

    # Create and save plot if requested
    if any(result['total_tests'] > 0 for result in all_results.values()):
        if args.save_plot:
            print(f"\nSaving performance plot to {args.save_plot}...")
            sys.stdout.flush()
            plot_performance_comparison(all_results, args.save_plot)
    
    # Create and save detailed report if requested
    if args.save_report:
        print(f"\nSaving detailed report to {args.save_report}...")
        sys.stdout.flush()
        create_detailed_report(all_results, all_evaluations, args.save_report)
        print(f"Report saved successfully!")
        sys.stdout.flush()

    print("\n[4/4] Backtesting complete!")
    sys.stdout.flush()

if __name__ == '__main__':
    main()