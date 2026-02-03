"""
Demand forecasting module for inventory management.

This module provides methods to forecast future demand using various
statistical techniques including moving average and linear regression.
"""

from typing import List, Dict
import numpy as np
from collections import deque


def moving_average_forecast(historical_sales: List[float], window_size: int = 7) -> float:
    """
    Calculate demand forecast using moving average method.
    
    Args:
        historical_sales: List of historical daily sales values
        window_size: Number of days to include in the moving average (default: 7)
    
    Returns:
        Forecasted daily sales value
    """
    if not historical_sales:
        return 0.0
    
    if len(historical_sales) < window_size:
        # If not enough historical data, use average of available data
        return sum(historical_sales) / len(historical_sales)
    
    # Calculate moving average of the last 'window_size' days
    recent_sales = historical_sales[-window_size:]
    forecast = sum(recent_sales) / window_size
    
    return round(forecast, 2)


def linear_regression_forecast(historical_sales: List[float], days_ahead: int = 1) -> float:
    """
    Calculate demand forecast using linear regression.
    
    Args:
        historical_sales: List of historical daily sales values
        days_ahead: Number of days ahead to forecast (default: 1)
    
    Returns:
        Forecasted daily sales value
    """
    if not historical_sales:
        return 0.0
    
    if len(historical_sales) < 2:
        # If only one data point, return that value
        return historical_sales[0]
    
    # Create time indices (x-axis)
    x = np.array(range(len(historical_sales)))
    y = np.array(historical_sales)
    
    # Calculate linear regression coefficients
    # y = mx + b
    n = len(x)
    sum_x = np.sum(x)
    sum_y = np.sum(y)
    sum_xy = np.sum(x * y)
    sum_x_squared = np.sum(x ** 2)
    
    # Calculate slope (m) and intercept (b)
    denominator = n * sum_x_squared - sum_x ** 2
    if denominator == 0:
        # If denominator is zero, return average
        return sum_y / n
    
    slope = (n * sum_xy - sum_x * sum_y) / denominator
    intercept = (sum_y - slope * sum_x) / n
    
    # Forecast for future day
    future_x = len(historical_sales) + days_ahead - 1
    forecast = slope * future_x + intercept
    
    # Ensure forecast is non-negative
    return max(0.0, round(forecast, 2))


def weighted_moving_average_forecast(historical_sales: List[float], window_size: int = 7) -> float:
    """
    Calculate demand forecast using weighted moving average.
    More recent data points have higher weights.
    
    Args:
        historical_sales: List of historical daily sales values
        window_size: Number of days to include in the weighted average
    
    Returns:
        Forecasted daily sales value
    """
    if not historical_sales:
        return 0.0
    
    if len(historical_sales) < window_size:
        # If not enough data, use simple average
        return sum(historical_sales) / len(historical_sales)
    
    # Get recent sales data
    recent_sales = historical_sales[-window_size:]
    
    # Create weights (more recent = higher weight)
    weights = list(range(1, window_size + 1))
    total_weight = sum(weights)
    
    # Calculate weighted average
    weighted_sum = sum(sale * weight for sale, weight in zip(recent_sales, weights))
    forecast = weighted_sum / total_weight
    
    return round(forecast, 2)


def forecast_demand(product_data: Dict, method: str = "moving_average", 
                   historical_days: int = 30) -> float:
    """
    Forecast demand for a product using specified method.
    
    Args:
        product_data: Dictionary containing product information including 'daily_sales'
        method: Forecasting method ('moving_average', 'linear_regression', or 'weighted_moving_average')
        historical_days: Number of historical days to simulate (for demonstration)
    
    Returns:
        Forecasted daily sales value
    """
    # For demonstration, generate historical sales data based on current daily_sales
    # In a real scenario, this would come from actual historical records
    base_sales = product_data.get('daily_sales', 0)
    
    # Simulate historical sales with some variation
    np.random.seed(hash(product_data.get('product_id', 0)) % 2**32)
    historical_sales = [
        base_sales * (1 + np.random.normal(0, 0.2)) 
        for _ in range(historical_days)
    ]
    historical_sales = [max(0, s) for s in historical_sales]  # Ensure non-negative
    
    # Apply selected forecasting method
    if method == "moving_average":
        return moving_average_forecast(historical_sales, window_size=7)
    elif method == "linear_regression":
        return linear_regression_forecast(historical_sales, days_ahead=1)
    elif method == "weighted_moving_average":
        return weighted_moving_average_forecast(historical_sales, window_size=7)
    else:
        # Default to moving average
        return moving_average_forecast(historical_sales, window_size=7)


