# converter/admin.py

from django.contrib import admin, messages
from django.db.models import Avg, Count
from converter.models import ExchangeRateCache, ConversionHistory
from utils.rates_fetcher import fetch_and_cache_latest_rates

@admin.register(ExchangeRateCache)
class ExchangeRateCacheAdmin(admin.ModelAdmin):
    list_display = ('base_currency', 'target_currency', 'rate', 'last_updated')
    list_filter = ('base_currency', 'last_updated')
    search_fields = ('target_currency',)
    ordering = ('target_currency',)
    
    actions = ['refresh_exchange_rates']

    @admin.action(description="Manually refresh exchange rates from live API")
    def refresh_exchange_rates(self, request, queryset):
        """
        Custom admin action to trigger rate refresh.
        """
        success = fetch_and_cache_latest_rates()
        if success:
            self.message_user(request, "Exchange rates refreshed successfully from the live API.", messages.SUCCESS)
        else:
            self.message_user(request, "Failed to refresh rates. Please check the API Request Logs for details.", messages.ERROR)

@admin.register(ConversionHistory)
class ConversionHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'from_currency', 'to_currency', 'amount', 'converted_amount', 'rate', 'timestamp')
    list_filter = ('from_currency', 'to_currency', 'timestamp')
    search_fields = ('user__username', 'from_currency', 'to_currency')
    date_hierarchy = 'timestamp'
    readonly_fields = ('timestamp',)
    
    # Custom statistics inside changelist
    def changelist_view(self, request, extra_context=None):
        # Calculate statistics
        stats = ConversionHistory.objects.aggregate(
            total_conversions=Count('id'),
            avg_amount=Avg('amount')
        )
        
        extra_context = extra_context or {}
        extra_context['conversion_stats'] = {
            'total': stats['total_conversions'] or 0,
            'avg_amount': round(stats['avg_amount'] or 0, 2)
        }
        
        return super().changelist_view(request, extra_context=extra_context)
