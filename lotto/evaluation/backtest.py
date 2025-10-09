import time
import pandas as pd
from lotto.utils.combinatorics import get_draw_combinations
from lotto.constants import BET_TYPES

class Backtest:
    """Backtest a strategy on historical data."""
    
    def __init__(self, df, strategy_class, budget, wheel=None, last_n_draws=100, kelly_fraction=0.25):
        """Initialize the backtest."""
        self.df = df.copy()
        self.strategy_class = strategy_class
        self.budget = budget
        self.wheel = wheel
        self.last_n_draws = last_n_draws
        self.kelly_fraction = kelly_fraction
        
        # Sort by date (oldest first for proper testing)
        self.df = self.df.sort_values('date')
    
    def run(self, start_index=None, end_index=None, step=1, verbose=True):
        """Run the backtest on historical data."""
        if start_index is None:
            start_index = self.last_n_draws + 10  # Ensure enough data for training
        
        if end_index is None:
            end_index = len(self.df)
        
        # Store results
        results = []
        total_tests = (end_index - start_index) // step

        start_time_overall = time.time()

        if verbose:
            print(f"  Starting backtest with {total_tests} test points...")
            print(f"  Training window: {self.last_n_draws} draws")
            
        # Track large wins for reporting
        big_wins = []
        
        # Run tests
        for i in range(start_index, end_index, step):
            # Show progress every 10% of tests
            if verbose and i % max(((end_index - start_index) // 10), 1) == 0:
                progress = (i - start_index) / (end_index - start_index)
                progress_pct = progress * 100
                
                # If we've done at least 5% of the tests, calculate estimated time remaining
                if progress > 0.05 and i > start_index:
                    elapsed_time = time.time() - start_time_overall
                    estimated_total_time = elapsed_time / progress
                    estimated_remaining = estimated_total_time - elapsed_time
                    
                    # Format time remaining as minutes and seconds
                    minutes, seconds = divmod(int(estimated_remaining), 60)
                    time_str = f"{minutes}m {seconds}s"
                    
                    print(f"  Progress: {progress_pct:.1f}% ({i}/{end_index}) - Est. remaining: {time_str}")
                else:
                    print(f"  Progress: {progress_pct:.1f}% ({i}/{end_index})")
            
            # Training data (previous lookback draws)
            train_df = self.df.iloc[i - self.last_n_draws:i].copy()
            
            # Test data (current draw)
            test_row = self.df.iloc[i]
            
            # Generate strategy using training data
            strategy = self.strategy_class(
                train_df, self.budget, wheel=self.wheel, 
                last_n_draws=self.last_n_draws, kelly_fraction=self.kelly_fraction
            )
            bets = strategy.generate_bets()
            
            # If no bets generated, skip this test
            if not bets:
                continue
            
            # Check if any bet wins
            winnings = 0
            test_date = test_row['date']
            test_wheel = test_row['wheel']
            
            # If testing specific wheel, only evaluate bets for that wheel
            if self.wheel and test_wheel != self.wheel:
                continue
            
            # Extract combinations from test draw
            test_combinations = {}
            for bet_type, k in BET_TYPES.items():
                test_combinations[bet_type] = set(get_draw_combinations(test_row, k))
            
            # Check each bet
            for bet in bets:
                # Only check bets for the current wheel
                if bet['wheel'] != test_wheel:
                    continue

                # Ensure bet combination is sorted tuple for comparison
                bet_combination = tuple(sorted(bet['combination']))

                # Check if combination hits
                if bet_combination in test_combinations[bet['bet_type']]:
                    winnings += bet['amount'] * bet['payout']
            
            # Calculate profit
            total_bet = sum(bet['amount'] for bet in bets if bet['wheel'] == test_wheel)
            
            # Verify that we're not counting wins for bets that weren't actually made
            if total_bet == 0 and winnings > 0:
                # Don't count free wins
                winnings = 0
                
            profit = winnings - total_bet
            
            # After calculating winnings, track big wins
            if winnings > (total_bet * 100):  # Consider wins over €10000 as "big"
                big_wins.append({
                    'date': test_date,
                    'wheel': test_wheel,
                    'winnings': winnings,
                    'total_bet': total_bet,
                    'roi': winnings / total_bet if total_bet > 0 else 0
                })
                print(f"  Big win detected on {test_date.strftime('%Y-%m-%d')} ({test_wheel}): €{winnings:.2f}")
            
            # Store result
            results.append({
                'date': test_date,
                'wheel': test_wheel,
                'total_bet': total_bet,
                'winnings': winnings,
                'profit': profit,
                'roi': profit / total_bet if total_bet > 0 else 0
            })
        
        # Sort big wins by winnings (descending)
        big_wins.sort(key=lambda x: x['winnings'], reverse=True)
        
        # Print summary of big wins
        if verbose and big_wins:
            print("\n  Top 10 largest wins:")
            print("  -----------------------------")
            for i, win in enumerate(big_wins[:10]):
                win_date = win['date'].strftime('%Y-%m-%d')
                print(f"  {i+1}. {win_date} ({win['wheel']}): €{win['winnings']:.2f} (ROI: {win['roi']*100:.2f}%)")
                
        # Calculate overall performance
        total_investment = sum(result['total_bet'] for result in results) if results else 0
        total_winnings = sum(result['winnings'] for result in results) if results else 0
        total_profit = total_winnings - total_investment
        
        # Print summary if verbose
        if verbose and results:
            print(f"  Backtest complete: {len(results)} tests executed")
            print(f"  Total Investment: €{total_investment:.2f}, Winnings: €{total_winnings:.2f}")
            print(f"  Profit: €{total_profit:.2f}, ROI: {(total_profit/total_investment)*100:.2f}% (if investment > 0)")
        
        summary = {
            'total_tests': len(results),
            'total_investment': total_investment,
            'total_winnings': total_winnings,
            'total_profit': total_profit,
            'overall_roi': total_profit / total_investment if total_investment > 0 else 0,
            'win_rate': sum(1 for r in results if r['profit'] > 0) / len(results) if results else 0,
            'detailed_results': results
        }
        
        # Add sanity checks for results
        if summary['total_investment'] > 0:
            # Cap ROI at a reasonable maximum (1000% or 10x investment)
            if summary['overall_roi'] > 10.0:
                print(f"  Warning: Unusually high ROI detected ({summary['overall_roi']*100:.2f}%). This may indicate a bug or an extremely lucky hit.")
                
            # Check if we had very few tests with wins
            if summary['total_tests'] < 10 and summary['win_rate'] > 0:
                print(f"  Warning: Small sample size ({summary['total_tests']} tests) with wins. Results may not be statistically significant.")
        
        return summary