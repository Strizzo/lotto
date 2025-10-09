# Constants for the Italian Lotto
WHEEL_NAMES = ['Bari', 'Cagliari', 'Firenze', 'Genova', 'Milano', 
               'Napoli', 'Palermo', 'Roma', 'Torino', 'Venezia', 'Nazionale']
NUMBERS_PER_DRAW = 5
TOTAL_NUMBERS = 90
PAYOUTS = {
    'ambo': 250.0,       # €250 for matching a pair
    'terno': 4500.0,     # €4,500 for matching a triplet
    'quaterna': 120000.0 # €120,000 for matching a quadruplet
}

# Mapping bet types to their k values
BET_TYPES = {
    'ambo': 2,
    'terno': 3,
    'quaterna': 4
}

# Define prime numbers up to 90
PRIME_NUMBERS = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 
                 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}

# Define Fibonacci numbers up to 90
FIBONACCI_NUMBERS = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89}