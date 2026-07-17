# api/urls.py

from django.urls import path
from api import views

urlpatterns = [
    path('currencies/', views.list_currencies, name='api_list_currencies'),
    path('convert/', views.convert_currency, name='api_convert_currency'),
    path('rates/popular/', views.popular_rates, name='api_popular_rates'),
    path('rates/history/', views.rate_history, name='api_rate_history'),
    path('favorites/', views.manage_favorites, name='api_manage_favorites'),
    path('favorites/remove/', views.remove_favorite, name='api_remove_favorite'),
    path('stats/', views.admin_stats, name='api_admin_stats'),
    path('admin/refresh/', views.trigger_rate_refresh, name='api_trigger_rate_refresh'),
]
