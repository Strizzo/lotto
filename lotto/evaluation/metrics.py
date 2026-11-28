import numpy as np

def calculate_roi(investment, profit):
    """Calculate Return on Investment."""
    return profit / investment if investment > 0 else 0

def calculate_win_rate(results):
    """Calculate win rate from list of results."""
    if not results:
        return 0
    return sum(1 for r in results if r['profit'] > 0) / len(results)

def calculate_sharpe_ratio(returns, risk_free_rate=0.01, periods_per_year=252):
    """
    Calculate Sharpe Ratio for a series of returns.
    Higher is better, generally >1 is good.
    
    Parameters:
    - returns: List of percentage returns
    - risk_free_rate: Annual risk-free rate (default 1%)
    
    Returns:
    - Sharpe Ratio
    """
    if not returns:
        return 0
    
    # Convert to numpy array
    returns = np.array(returns)
    
    # Calculate excess returns
    excess_returns = returns - (risk_free_rate / periods_per_year)  # Daily risk-free rate
    
    # Calculate Sharpe Ratio
    if np.std(excess_returns) == 0:
        return 0
    
    sharpe = np.mean(excess_returns) / np.std(excess_returns)
    
    # Annualize (assuming daily returns)
    sharpe_annualized = sharpe * np.sqrt(periods_per_year)
    
    return sharpe_annualized

def calculate_max_drawdown(cumulative_returns):
    """
    Calculate Maximum Drawdown.
    Lower is better (less risk).
    
    Parameters:
    - cumulative_returns: List of cumulative returns
    
    Returns:
    - Maximum drawdown as a percentage
    """
    if not cumulative_returns:
        return 0
    
    # Calculate running maximum
    running_max = np.maximum.accumulate(cumulative_returns)
    
    # Calculate drawdown
    drawdown = (running_max - cumulative_returns) / running_max
    
    # Maximum drawdown
    max_drawdown = np.max(drawdown)
    
    return max_drawdown

def evaluate_strategy(backtest_results):
    """
    Comprehensive evaluation of a strategy.
    
    Parameters:
    - backtest_results: Results from a backtest
    
    Returns:
    - Dictionary with evaluation metrics
    """
    if not backtest_results or not backtest_results.get('tickets'):
        return {
            'roi': np.nan,
            'win_rate': np.nan,
            'sharpe_ratio': np.nan,
            'max_drawdown': np.nan,
            'avg_bet_size': np.nan,
            'total_bets': 0
        }
    
    # Extract returns from detailed results
    detailed = backtest_results['detailed_results']
    
    # Calculate returns
    returns = [r['profit'] / r['total_bet'] for r in detailed if r['total_bet'] > 0]
    
    # Calculate cumulative returns
    initial_capital = backtest_results['total_investment']
    if initial_capital > 0:
        cumulative_capital = [initial_capital]
        
        for r in detailed:
            new_capital = cumulative_capital[-1] + r['profit']
            cumulative_capital.append(new_capital)
        
        cumulative_returns = [c / initial_capital for c in cumulative_capital]
    else:
        cumulative_returns = []
    
    # Calculate metrics
    evaluation = {
        'roi': backtest_results['overall_roi'],
        'win_rate': backtest_results['win_rate'],
        'sharpe_ratio': calculate_sharpe_ratio(returns, risk_free_rate=0, periods_per_year=1) if returns else 0,
        'max_drawdown': calculate_max_drawdown(cumulative_returns) if cumulative_returns else 0,
        'avg_bet_size': backtest_results['total_investment'] / backtest_results['tickets'] if backtest_results['tickets'] else 0,
        'total_bets': backtest_results['tickets']
    }
    
    return evaluation