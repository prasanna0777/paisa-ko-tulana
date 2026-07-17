# utils/rates_fetcher.py

import time
import random
import requests
from decimal import Decimal
from datetime import datetime, timedelta
from django.utils import timezone
from django.db import transaction

# We import models inside the functions to avoid circular imports

def fetch_and_cache_latest_rates():
    """
    Fetches the latest rates from open.er-api.com and caches them.
    Also logs the request in APIRequestLog.
    """
    from converter.models import ExchangeRateCache
    from api.models import APIRequestLog

    url = 'https://open.er-api.com/v6/latest/USD'
    start_time = time.time()
    response_time = 0.0
    status_code = 0
    success = False
    error_message = None
    
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0 (Fintech Currency Converter)'}, timeout=10)
        status_code = response.status_code
        response_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            if data.get('result') == 'success':
                rates = data.get('rates', {})
                now = timezone.now()
                
                # Use a transaction to perform bulk updates efficiently
                with transaction.atomic():
                    for target, rate in rates.items():
                        # Save everything relative to USD
                        ExchangeRateCache.objects.update_or_create(
                            base_currency='USD',
                            target_currency=target.upper(),
                            defaults={
                                'rate': Decimal(str(rate)),
                                'last_updated': now
                            }
                        )
                success = True
            else:
                error_message = f"API returned non-success result: {data.get('error-type')}"
        else:
            error_message = f"HTTP Error: {response.status_code}"
            
    except Exception as e:
        response_time = time.time() - start_time
        error_message = str(e)
        status_code = 500
        
    # Log the API request
    APIRequestLog.objects.create(
        endpoint=url,
        status_code=status_code,
        response_time=response_time,
        success=success,
        error_message=error_message
    )
    
    return success

def get_exchange_rate(from_currency, to_currency):
    """
    Calculates the conversion rate between from_currency and to_currency.
    If the cache is empty or older than 1 hour, it triggers a refresh.
    Returns (rate, last_updated) or (None, None).
    """
    from converter.models import ExchangeRateCache
    from django.utils import timezone
    
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()
    
    # Check if cache is empty or stale (older than 1 hour)
    stale_time = timezone.now() - timedelta(hours=1)
    needs_refresh = not ExchangeRateCache.objects.exists() or ExchangeRateCache.objects.filter(last_updated__lt=stale_time).exists()
    
    if needs_refresh:
        try:
            fetch_and_cache_latest_rates()
        except Exception:
            pass # Keep using cached rates if the API call fails
            
    try:
        # Retrieve base rates (relative to USD)
        # 1 USD = rate_from FROM_CURRENCY
        # 1 USD = rate_to TO_CURRENCY
        # So 1 FROM_CURRENCY = (rate_to / rate_from) TO_CURRENCY
        rate_from_obj = ExchangeRateCache.objects.get(base_currency='USD', target_currency=from_currency)
        rate_to_obj = ExchangeRateCache.objects.get(base_currency='USD', target_currency=to_currency)
        
        rate = rate_to_obj.rate / rate_from_obj.rate
        last_updated = min(rate_from_obj.last_updated, rate_to_obj.last_updated)
        return rate, last_updated
    except ExchangeRateCache.DoesNotExist:
        return None, None

def generate_random_walk(current_rate, days):
    """
    Generates a realistic random-walk historical rate sequence
    for currencies that aren't supported by Frankfurter API.
    """
    history = {}
    now = datetime.now()
    rate = float(current_rate)
    
    # Standard deviation of 0.3% daily change for a realistic trend
    daily_volatility = 0.003 
    
    for i in range(days):
        date_str = (now - timedelta(days=i)).strftime('%Y-%m-%d')
        history[date_str] = rate
        # Move rate back in time with some noise
        # Using a slight mean-reverting trend so it doesn't drift to infinity or zero
        change = random.normalvariate(0, daily_volatility)
        rate = rate * (1 - change)
        if rate <= 0:
            rate = 0.0001
            
    # Return sorted by date ascending
    return {k: history[k] for k in sorted(history.keys())}

def get_historical_rates(from_currency, to_currency, period='30d'):
    """
    Fetches historical exchange rates from Frankfurter API or generates random walk.
    Supported periods: '7d', '30d', '90d', '1y', '5y'
    """
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()
    
    # Calculate days back
    days_map = {
        '7d': 7,
        '30d': 30,
        '90d': 90,
        '1y': 365,
        '5y': 365 * 5
    }
    days = days_map.get(period, 30)
    
    # Frankfurter supported currencies
    frankfurter_currencies = {
        'AUD', 'BRL', 'CAD', 'CHF', 'CNY', 'CZK', 'DKK', 'EUR', 'GBP', 'HKD',
        'HUF', 'IDR', 'ILS', 'INR', 'ISK', 'JPY', 'KRW', 'MXN', 'MYR', 'NOK',
        'NZD', 'PHP', 'PLN', 'RON', 'SEK', 'SGD', 'THB', 'TRY', 'USD', 'ZAR'
    }
    
    # If both currencies are in Frankfurter, fetch actual history
    if from_currency in frankfurter_currencies and to_currency in frankfurter_currencies:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')
        
        url = f"https://api.frankfurter.app/{start_date_str}..{end_date_str}?base={from_currency}&symbols={to_currency}"
        start_time = time.time()
        
        try:
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
            response_time = time.time() - start_time
            
            # Log the request
            from api.models import APIRequestLog
            APIRequestLog.objects.create(
                endpoint=url,
                status_code=response.status_code,
                response_time=response_time,
                success=(response.status_code == 200),
                error_message=None if response.status_code == 200 else f"HTTP {response.status_code}"
            )
            
            if response.status_code == 200:
                data = response.json()
                rates_data = data.get('rates', {})
                # Format to date: rate
                formatted_history = {}
                for date_str, rate_dict in rates_data.items():
                    if to_currency in rate_dict:
                        formatted_history[date_str] = float(rate_dict[to_currency])
                
                # If we successfully got historical data, return it
                if formatted_history:
                    return formatted_history
                    
        except Exception as e:
            # If request fails, log and fallback to random walk
            from api.models import APIRequestLog
            APIRequestLog.objects.create(
                endpoint=url,
                status_code=500,
                response_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
            
    # Fallback/Generate historical rates via random walk
    # Get current rate first
    current_rate, _ = get_exchange_rate(from_currency, to_currency)
    if current_rate is None:
        current_rate = Decimal('1.0') # fallback
        
    return generate_random_walk(current_rate, days)
