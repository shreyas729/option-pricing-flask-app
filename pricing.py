"""
Core pricing logic: Black-Scholes and Monte Carlo.
"""

import numpy as np
from scipy.stats import norm


def black_scholes_call(S0, K, T, r, sigma):
    """Exact price of a European call option using the Black-Scholes formula."""
    d1 = (np.log(S0 / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    call_price = S0 * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return call_price


def monte_carlo_call(S0, K, T, r, sigma, n_simulations, seed=42):
    """Estimate the European call option price using Monte Carlo simulation."""
    rng = np.random.default_rng(seed)

    Z = rng.standard_normal(n_simulations)
    S_T = S0 * np.exp((r - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * Z)

    payoffs = np.maximum(S_T - K, 0)
    price = np.exp(-r * T) * np.mean(payoffs)

    return price, S_T, payoffs