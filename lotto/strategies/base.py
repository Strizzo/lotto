from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    """Base class for all betting strategies."""
    
    def __init__(self, df, budget, wheel=None, last_n_draws=None):
        """Initialize the strategy."""
        if wheel is not None:
            df = df[df.wheel == wheel]
        if last_n_draws is not None and df.date.nunique() > last_n_draws:
            dates = df.date.drop_duplicates().nlargest(last_n_draws)
            df = df[df.date.isin(dates)]
        self.df = df.copy()
        self.budget = budget
        self.wheel = wheel
        self.last_n_draws = last_n_draws
    
    @abstractmethod
    def generate_bets(self):
        """
        Generate betting recommendations based on the strategy.
        
        Returns:
            list: A list of dictionaries, each representing a bet with the following keys:
                - wheel: The wheel to bet on
                - bet_type: The type of bet (ambo, terno, quaterna)
                - combination: The numbers to bet on
                - expected_value: The expected value of the bet
                - kelly_fraction: The fraction of bankroll to bet (Kelly criterion)
                - payout: The payout for the bet
                - amount: The amount to bet in euros
        """
        pass