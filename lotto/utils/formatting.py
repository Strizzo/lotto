from collections import defaultdict

def format_betting_strategy(strategy):
    """Format the betting strategy into a readable format."""
    if not strategy:
        return "No positive expected value bets found."
    
    # Calculate total investment
    total_investment = sum(bet['amount'] for bet in strategy)
    
    output = "BETTING STRATEGY:\n"
    output += "=" * 80 + "\n"
    output += f"Total Investment: €{total_investment:.2f}\n"
    output += "=" * 80 + "\n\n"
    
    # Group by wheel and bet type
    by_wheel = defaultdict(lambda: defaultdict(list))
    
    for bet in strategy:
        wheel = bet['wheel']
        bet_type = bet['bet_type']
        by_wheel[wheel][bet_type].append(bet)
    
    # Format output
    for wheel, bet_types in by_wheel.items():
        output += f"WHEEL: {wheel}\n"
        output += "-" * 80 + "\n"
        
        for bet_type, bets in bet_types.items():
            output += f"  BET TYPE: {bet_type.upper()} (Matching {len(bets[0]['combination'])} numbers)\n"
            
            for bet in bets:
                comb_str = ', '.join(map(str, bet['combination']))
                output += f"    Numbers: {comb_str}\n"
                output += f"    Amount: €{bet['amount']:.2f}\n"
                output += f"    Expected Value: {bet['expected_value']:.4f}\n"
                output += f"    Potential Win: €{bet['amount'] * bet['payout']:.2f}\n"
                output += "\n"
        
        output += "\n"
    
    return output

def format_backtest_results(results):
    """Format backtest results into a readable format."""
    if not results or 'total_tests' not in results:
        return "No backtest results available."
    
    output = "BACKTEST RESULTS:\n"
    output += "=" * 80 + "\n"
    output += f"Total Tests: {results['total_tests']}\n"
    output += f"Total Investment: €{results['total_investment']:.2f}\n"
    output += f"Total Winnings: €{results['total_winnings']:.2f}\n"
    output += f"Total Profit: €{results['total_profit']:.2f}\n"
    output += f"Overall ROI: {results['overall_roi']*100:.2f}%\n"
    output += f"Win Rate: {results['win_rate']*100:.2f}%\n"
    output += "=" * 80 + "\n\n"
    
    # Show details of each test if requested
    if results.get('detailed_results') and len(results['detailed_results']) > 0:
        output += "DETAILED RESULTS:\n"
        output += "-" * 80 + "\n"
        
        for i, result in enumerate(results['detailed_results']):
            output += f"Test {i+1} - Date: {result['date'].strftime('%Y-%m-%d')}, Wheel: {result['wheel']}\n"
            output += f"  Bet: €{result['total_bet']:.2f}, Winnings: €{result['winnings']:.2f}, "
            output += f"Profit: €{result['profit']:.2f}, ROI: {result['roi']*100:.2f}%\n"
        
        output += "-" * 80 + "\n"
    
    return output