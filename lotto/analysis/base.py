from abc import ABC, abstractmethod

class BaseAnalysis(ABC):
    """Base class for all analysis methods."""
    
    def __init__(self, df, wheel=None, k=2, last_n_draws=None):
        """Initialize the analysis."""
        self.df = df.copy()
        self.wheel = wheel
        self.k = k
        self.last_n_draws = last_n_draws
        
        # Filter data based on parameters
        if wheel is not None:
            self.df = self.df[self.df['wheel'] == wheel]
        
        if last_n_draws is not None:
            self.df = self.df.sort_values('date', ascending=False, kind='stable').head(last_n_draws)
    
    @abstractmethod
    def analyze(self):
        """
        Perform the analysis.
        Returns: Analysis results
        """
        pass