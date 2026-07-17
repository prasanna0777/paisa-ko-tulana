# accounts/admin.py

from django.contrib import admin
from accounts.models import FavoritePair

@admin.register(FavoritePair)
class FavoritePairAdmin(admin.ModelAdmin):
    list_display = ('user', 'from_currency', 'to_currency', 'created_at')
    list_filter = ('from_currency', 'to_currency', 'created_at')
    search_fields = ('user__username', 'from_currency', 'to_currency')
    ordering = ('-created_at',)
