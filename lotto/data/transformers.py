import pandas as pd
import numpy as np
from lotto.constants import NUMBERS_PER_DRAW

def wide_to_long(df):
    """
    Convert draw data from wide format to long format.
    
    Wide format: date, wheel, number1, number2, number3, number4, number5
    Long format: date, wheel, position, number
    """
    long_data = []
    
    for _, row in df.iterrows():
        date = row['date']
        wheel = row['wheel']
        
        for i in range(1, NUMBERS_PER_DRAW + 1):
            number = row[f'number{i}']
            long_data.append({
                'date': date,
                'wheel': wheel,
                'position': i,
                'number': number
            })
    
    return pd.DataFrame(long_data)

def add_time_features(df):
    """Add time-based features to the DataFrame."""
    df = df.copy()
    
    # Extract date components
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['dayofweek'] = df['date'].dt.dayofweek  # 0=Monday, 6=Sunday
    df['quarter'] = df['date'].dt.quarter
    
    return df

def add_draw_statistics(df):
    """Add statistical features about each draw."""
    df = df.copy()
    
    # For each draw, calculate stats on the numbers
    for _, group in df.groupby(['date', 'wheel']):
        numbers = [group[f'number{i}'].iloc[0] for i in range(1, NUMBERS_PER_DRAW + 1)]
        
        # Calculate statistics
        sum_numbers = sum(numbers)
        mean = np.mean(numbers)
        std = np.std(numbers)
        
        # Count even, odd, low, medium, high numbers
        even_count = sum(1 for n in numbers if n % 2 == 0)
        odd_count = NUMBERS_PER_DRAW - even_count
        
        low_count = sum(1 for n in numbers if n <= 30)
        medium_count = sum(1 for n in numbers if 30 < n <= 60)
        high_count = sum(1 for n in numbers if n > 60)
        
        # Add to dataframe
        row_idx = group.index
        df.loc[row_idx, 'sum'] = sum_numbers
        df.loc[row_idx, 'mean'] = mean
        df.loc[row_idx, 'std'] = std
        df.loc[row_idx, 'even_count'] = even_count
        df.loc[row_idx, 'odd_count'] = odd_count
        df.loc[row_idx, 'low_count'] = low_count
        df.loc[row_idx, 'medium_count'] = medium_count
        df.loc[row_idx, 'high_count'] = high_count
    
    return df

def add_lag_features(df, lags=[1, 2, 3], wheels=None):
    """
    Add lagged features for each wheel.
    
    Parameters:
    - df: DataFrame with historical data
    - lags: List of lag periods
    - wheels: List of wheels to create lags for (None for all)
    
    Returns:
    - DataFrame with lagged features
    """
    df = df.copy()
    
    # If wheels not specified, use all wheels
    if wheels is None:
        wheels = df['wheel'].unique()
    
    # For each wheel, create lagged features
    for wheel in wheels:
        wheel_data = df[df['wheel'] == wheel].sort_values('date')
        
        for lag in lags:
            for i in range(1, NUMBERS_PER_DRAW + 1):
                col_name = f'number{i}'
                lag_col_name = f'{wheel}_lag{lag}_{col_name}'
                
                # Create lagged column
                wheel_data[lag_col_name] = wheel_data[col_name].shift(lag)
            
            # Add lag date for reference
            wheel_data[f'{wheel}_lag{lag}_date'] = wheel_data['date'].shift(lag)
        
        # Update original dataframe
        df.update(wheel_data)
    
    return df