# converter/views.py

from django.shortcuts import render
from utils.currency_data import get_currency_info, CURRENCY_MAP
from converter.models import ExchangeRateCache, ConversionHistory
from accounts.models import FavoritePair
from utils.rates_fetcher import fetch_and_cache_latest_rates

def home_view(request):
    """
    Renders the main dashboard home page with currency data,
    user conversion history, and user favorite pairs.
    """
    # Verify rate cache is loaded, if not, try to fetch
    if not ExchangeRateCache.objects.exists():
        try:
            fetch_and_cache_latest_rates()
        except Exception:
            pass

    # Retrieve all supported currencies from database cache
    cached_codes = list(ExchangeRateCache.objects.filter(base_currency='USD').values_list('target_currency', flat=True))
    if not cached_codes:
        cached_codes = list(CURRENCY_MAP.keys())
        
    currencies = []
    for code in sorted(cached_codes):
        currencies.append(get_currency_info(code))
        
    # Get user-specific data
    user_favorites = []
    recent_conversions = []
    
    if request.user.is_authenticated:
        # Load user's favorite pairs
        favorites_queryset = FavoritePair.objects.filter(user=request.user)
        for fav in favorites_queryset:
            user_favorites.append({
                'id': fav.id,
                'from_currency': fav.from_currency,
                'to_currency': fav.to_currency,
                'from_info': get_currency_info(fav.from_currency),
                'to_info': get_currency_info(fav.to_currency)
            })
            
        # Load user's recent 10 conversions
        conversions_queryset = ConversionHistory.objects.filter(user=request.user)[:10]
        for hist in conversions_queryset:
            recent_conversions.append({
                'id': hist.id,
                'from_currency': hist.from_currency,
                'to_currency': hist.to_currency,
                'amount': hist.amount,
                'converted_amount': hist.converted_amount,
                'rate': hist.rate,
                'timestamp': hist.timestamp,
                'from_info': get_currency_info(hist.from_currency),
                'to_info': get_currency_info(hist.to_currency)
            })
            
    context = {
        'currencies': currencies,
        'favorites': user_favorites,
        'recent_conversions': recent_conversions,
    }
    
    return render(request, 'home.html', context)
