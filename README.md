# Italian Lotto Analysis

A comprehensive toolkit for analyzing Italian Lotto draws and generating betting strategies based on statistical patterns.

## Disclaimer

This project is for educational and research purposes only. And for fun especially. Lotteries have negative expected value by design, and no strategy can guarantee profits. Always gamble responsibly and be aware of the risks involved, or better yet do not gamble at all.

## Overview

This project implements various analysis techniques to identify potential patterns in Italian Lotto draws. While lotteries are designed to be random, this project explores the hypothesis that there might be exploitable non-randomness in the draws.

## Features

- **Multiple Analysis Techniques**:
  - Frequency Analysis: Analyzes how often certain combinations appear
  - Gap Analysis: Studies the time between appearances of combinations
  - Hot/Cold Analysis: Identifies numbers that appear more/less frequently than expected
  - Cyclical Pattern Analysis: Looks for numbers that appear in regular cycles
  - Number Properties Analysis: Examines biases toward certain number properties

- **Strategy Generation**:
  - Standard Strategy: Based on frequency and gap analysis
  - Hot/Cold Strategy: Bets on combinations of hot numbers
  - Cycles Strategy: Bets on numbers predicted to appear soon based on cycles
  - Properties Strategy: Bets on number combinations with biased properties
  - Combined Strategy: Integrates results from all strategies

- **Backtesting Framework**:
  - Test strategies on historical data
  - Comprehensive performance metrics
  - Customizable test parameters

## Installation

```bash
# Clone the repository
git clone https://github.com/Strizzo/lotto.git
cd lotto

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

## Usage

### Generate Betting Recommendations

```bash
python scripts/propose_bet.py data/italian_lotto_results.csv 100 --strategy combined
```

### Backtest a Strategy

```bash
python scripts/backtest.py data/italian_lotto_results.csv 100 --strategy hot_cold --past_draws 200
```

## Data Format

The system expects a CSV file with the following columns:
- `date`: Date of the draw (YYYY-MM-DD format)
- `wheel`: Name of the wheel (Bari, Cagliari, etc.)
- `number1` through `number5`: The five numbers drawn
