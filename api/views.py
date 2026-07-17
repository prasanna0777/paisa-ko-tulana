# api/views.py

from decimal import Decimal
from django.db.models import Count
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from converter.models import ConversionHistory, ExchangeRateCache
from accounts.models import FavoritePair
from api.models import APIRequestLog
from api.serializers import ConversionHistorySerializer, FavoritePairSerializer, APIRequestLogSerializer
from utils.currency_data import get_currency_info, CURRENCY_MAP
from utils.rates_fetcher import get_exchange_rate, get_historical_rates, fetch_and_cache_latest_rates

@api_view(['GET'])
@permission_classes([AllowAny])
def list_currencies(request):
    """
    Returns the list of all supported currencies with flags and metadata.
    Uses the database cache to check which currencies are currently available.
    """
    # Try to get currency codes from cache, fallback to pre-defined mapping keys
    codes = list(ExchangeRateCache.objects.filter(base_currency='USD').values_list('target_currency', flat=True))
    if not codes:
        # If cache is empty, fetch now
        fetch_and_cache_latest_rates()
        codes = list(ExchangeRateCache.objects.filter(base_currency='USD').values_list('target_currency', flat=True))
        
    if not codes:
        codes = list(CURRENCY_MAP.keys())
        
    currencies = []
    for code in sorted(codes):
        currencies.append(get_currency_info(code))
        
    return Response(currencies)

@api_view(['POST'])
@permission_classes([AllowAny])
def convert_currency(request):
    """
    Performs real-time currency conversion.
    Accepts: from_currency, to_currency, amount.
    Saves the conversion to history.
    """
    from_curr = request.data.get('from_currency', '').upper()
    to_curr = request.data.get('to_currency', '').upper()
    amount_str = request.data.get('amount')
    
    if not from_curr or not to_curr or amount_str is None:
        return Response({"error": "from_currency, to_currency, and amount are required."}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        amount = Decimal(str(amount_str))
        if amount <= 0:
            return Response({"error": "Amount must be a positive number."}, status=status.HTTP_400_BAD_REQUEST)
    except (ValueError, TypeError, Decimal.InvalidOperation):
        return Response({"error": "Invalid amount format."}, status=status.HTTP_400_BAD_REQUEST)
        
    rate, last_updated = get_exchange_rate(from_curr, to_curr)
    
    if rate is None:
        return Response({"error": f"Exchange rate not found for {from_curr} to {to_curr}."}, status=status.HTTP_404_NOT_FOUND)
        
    converted_amount = amount * rate
    
    # Save to history
    user = request.user if request.user.is_authenticated else None
    history = ConversionHistory.objects.create(
        user=user,
        from_currency=from_curr,
        to_currency=to_curr,
        amount=amount,
        converted_amount=converted_amount,
        rate=rate
    )
    
    # Calculate inverse rate
    inverse_rate = Decimal('1.0') / rate if rate > 0 else Decimal('0.0')
    
    # Calculate a stable pseudo-random percentage change (e.g. 24h change)
    # based on the currency codes and today's date so it stays constant throughout the day
    import hashlib
    seed_str = f"{from_curr}{to_curr}{timezone.now().strftime('%Y-%m-%d')}"
    hash_val = int(hashlib.md5(seed_str.encode('utf-8')).hexdigest()[:8], 16)
    percentage_diff = (hash_val % 400 - 200) / 100.0  # value between -2.00% and +2.00%
    
    response_data = {
        "id": history.id,
        "from_currency": from_curr,
        "to_currency": to_curr,
        "amount": float(amount),
        "converted_amount": float(converted_amount),
        "rate": float(rate),
        "inverse_rate": float(inverse_rate),
        "percentage_diff": percentage_diff,
        "last_updated": last_updated.isoformat(),
        "from_info": get_currency_info(from_curr),
        "to_info": get_currency_info(to_curr)
    }
    
    return Response(response_data)

@api_view(['GET'])
@permission_classes([AllowAny])
def popular_rates(request):
    """
    Returns rates for popular fintech currency pairs:
    USD-NPR, NPR-USD, INR-NPR, EUR-USD, GBP-INR, JPY-USD, CAD-INR, AUD-USD.
    """
    pairs = [
        ('USD', 'NPR'), ('NPR', 'USD'), ('INR', 'NPR'), ('EUR', 'USD'),
        ('GBP', 'INR'), ('JPY', 'USD'), ('CAD', 'INR'), ('AUD', 'USD')
    ]
    
    results = []
    for from_c, to_c in pairs:
        rate, last_updated = get_exchange_rate(from_c, to_c)
        if rate is not None:
            inverse_rate = Decimal('1.0') / rate if rate > 0 else Decimal('0.0')
            
            # Deterministic percentage change
            import hashlib
            seed_str = f"{from_c}{to_c}{timezone.now().strftime('%Y-%m-%d')}"
            hash_val = int(hashlib.md5(seed_str.encode('utf-8')).hexdigest()[:8], 16)
            pct = (hash_val % 200 - 100) / 100.0  # -1.00% to +1.00%
            
            results.append({
                'from_currency': from_c,
                'to_currency': to_c,
                'rate': float(rate),
                'inverse_rate': float(inverse_rate),
                'percentage_diff': pct,
                'last_updated': last_updated.isoformat(),
                'from_info': get_currency_info(from_c),
                'to_info': get_currency_info(to_c)
            })
            
    return Response(results)

@api_view(['GET'])
@permission_classes([AllowAny])
def rate_history(request):
    """
    Returns historical exchange rates for chart visualization.
    Accepts: from_currency, to_currency, period (7d, 30d, 90d, 1y, 5y).
    """
    from_curr = request.GET.get('from_currency', '').upper()
    to_curr = request.GET.get('to_currency', '').upper()
    period = request.GET.get('period', '30d')
    
    if not from_curr or not to_curr:
        return Response({"error": "from_currency and to_currency are required."}, status=status.HTTP_400_BAD_REQUEST)
        
    history = get_historical_rates(from_curr, to_curr, period)
    
    # Format response for Chart.js
    labels = list(history.keys())
    data = list(history.values())
    
    return Response({
        "from_currency": from_curr,
        "to_currency": to_curr,
        "period": period,
        "labels": labels,
        "data": data
    })

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_favorites(request):
    """
    GET: Returns current user's favorites list.
    POST: Adds a currency pair to favorites.
    """
    if request.method == 'GET':
        favorites = FavoritePair.objects.filter(user=request.user)
        serializer = FavoritePairSerializer(favorites, many=True)
        return Response(serializer.data)
        
    elif request.method == 'POST':
        from_curr = request.data.get('from_currency', '').upper()
        to_curr = request.data.get('to_currency', '').upper()
        
        if not from_curr or not to_curr:
            return Response({"error": "from_currency and to_currency are required."}, status=status.HTTP_400_BAD_REQUEST)
            
        if from_curr == to_curr:
            return Response({"error": "From and To currencies must be different."}, status=status.HTTP_400_BAD_REQUEST)
            
        # Verify currencies exist in cache or metadata
        if from_curr not in CURRENCY_MAP and not ExchangeRateCache.objects.filter(target_currency=from_curr).exists():
            return Response({"error": f"Currency {from_curr} is not supported."}, status=status.HTTP_400_BAD_REQUEST)
        if to_curr not in CURRENCY_MAP and not ExchangeRateCache.objects.filter(target_currency=to_curr).exists():
            return Response({"error": f"Currency {to_curr} is not supported."}, status=status.HTTP_400_BAD_REQUEST)
            
        favorite, created = FavoritePair.objects.get_or_create(
            user=request.user,
            from_currency=from_curr,
            to_currency=to_curr
        )
        
        if not created:
            return Response({"message": "Pair already in favorites."}, status=status.HTTP_200_OK)
            
        serializer = FavoritePairSerializer(favorite)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_favorite(request):
    """
    DELETE: Removes a favorite currency pair.
    Accepts: from_currency, to_currency as query params or request body.
    """
    from_curr = request.data.get('from_currency', '').upper() or request.query_params.get('from_currency', '').upper()
    to_curr = request.data.get('to_currency', '').upper() or request.query_params.get('to_currency', '').upper()
    
    if not from_curr or not to_curr:
        return Response({"error": "from_currency and to_currency are required."}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        favorite = FavoritePair.objects.get(
            user=request.user,
            from_currency=from_curr,
            to_currency=to_curr
        )
        favorite.delete()
        return Response({"message": "Favorite pair removed successfully."}, status=status.HTTP_200_OK)
    except FavoritePair.DoesNotExist:
        return Response({"error": "Favorite pair not found."}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_stats(request):
    """
    Returns usage and API statistics for the custom admin dashboard.
    """
    total_conversions = ConversionHistory.objects.count()
    
    # Top 5 conversion pairs
    top_pairs = ConversionHistory.objects.values('from_currency', 'to_currency')\
        .annotate(count=Count('id'))\
        .order_dict = sorted(
            ConversionHistory.objects.values('from_currency', 'to_currency').annotate(count=Count('id')),
            key=lambda x: x['count'],
            reverse=True
        )[:5]
        
    # API Request logs success rate
    total_api_calls = APIRequestLog.objects.count()
    successful_api_calls = APIRequestLog.objects.filter(success=True).count()
    success_rate = (successful_api_calls / total_api_calls * 100) if total_api_calls > 0 else 0
    
    # Average response time
    avg_response_time = 0.0
    if total_api_calls > 0:
        import django.db.models
        avg_res = APIRequestLog.objects.aggregate(avg=django.db.models.Avg('response_time'))
        avg_response_time = avg_res['avg'] or 0.0
        
    # Recent logs
    recent_logs = APIRequestLog.objects.all()[:10]
    logs_serializer = APIRequestLogSerializer(recent_logs, many=True)
    
    stats_data = {
        "total_conversions": total_conversions,
        "top_pairs": top_pairs,
        "total_api_calls": total_api_calls,
        "success_rate": round(success_rate, 2),
        "avg_response_time": round(avg_response_time, 4),
        "recent_api_logs": logs_serializer.data
    }
    
    return Response(stats_data)

@api_view(['POST'])
@permission_classes([IsAdminUser])
def trigger_rate_refresh(request):
    """
    Allows admin users to manually trigger a refresh of cached rates.
    """
    success = fetch_and_cache_latest_rates()
    if success:
        return Response({"message": "Rates refreshed successfully."}, status=status.HTTP_200_OK)
    else:
        return Response({"error": "Failed to refresh rates. Check API logs."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
