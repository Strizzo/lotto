def kelly_criterion(edge, odds):
    """
    Calculate the optimal fraction of bankroll to bet using Kelly Criterion.
    
    Parameters:
    - edge: Edge (expected value for €1 bet)
    - odds: Payout odds (how much you win per €1 bet)
    
    Returns:
    - Fraction of bankroll to bet (0 to 1)
    """
    # If negative edge, don't bet
    if edge <= 0 or odds <= 1:
        return 0
    
    # Kelly formula: f* = (bp - q)/b
    # where b = odds-1, p = prob of winning, q = prob of losing
    # Simplifies to: f* = edge/(odds-1)
    
    return min(1.0, edge / (odds - 1))

def normalize_kelly_fractions(bets, max_total=1.0):
    """
    Normalize Kelly fractions if their sum exceeds max_total.
    
    Parameters:
    - bets: List of bet dictionaries
    - max_total: Maximum total for all Kelly fractions
    
    Returns:
    - List of bets with normalized Kelly fractions
    """
    if not bets:
        return []
    
    # Calculate total Kelly fraction
    total_kelly = sum(bet['kelly_fraction'] for bet in bets)
    
    # If total exceeds max_total, normalize
    if total_kelly > max_total:
        normalize_factor = max_total / total_kelly
        for bet in bets:
            bet['kelly_fraction'] = bet['kelly_fraction'] * normalize_factor
    
    return bets

def allocate_budget(bets, budget, min_bet=None):
    """
    Allocate budget to bets based on Kelly fractions.

    Parameters:
    - bets: List of bet dictionaries with kelly_fraction
    - budget: Total budget to allocate
    - min_bet: Minimum bet amount (default: 0.1% of budget, min €0.05)

    Returns:
    - List of bets with allocated amounts
    """
    if not bets:
        return []

    # Set dynamic minimum bet if not provided
    if min_bet is None:
        min_bet = max(0.05, budget * 0.001)  # 0.1% of budget or €0.05, whichever is higher

    # Calculate bet amounts
    for bet in bets:
        bet['amount'] = round(budget * bet['kelly_fraction'], 2)

    # Filter out bets with amounts less than min_bet
    filtered_bets = [bet for bet in bets if bet['amount'] >= min_bet]

    # Cent rounding can push a fully allocated portfolio over budget.
    excess = sum(round(b['amount'] * 100) for b in filtered_bets) - int(round(budget * 100))
    if excess > 0:
        by_rounding = sorted(filtered_bets, key=lambda b: b['amount'] - budget * b['kelly_fraction'], reverse=True)
        for bet in by_rounding[:excess]:
            bet['amount'] = round(bet['amount'] - 0.01, 2)
        filtered_bets = [bet for bet in filtered_bets if bet['amount'] >= min_bet]
    return filtered_bets
