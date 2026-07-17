# api/admin.py

from django.contrib import admin
from api.models import APIRequestLog

@admin.register(APIRequestLog)
class APIRequestLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'endpoint', 'status_code', 'response_time', 'success')
    list_filter = ('success', 'status_code', 'timestamp')
    search_fields = ('endpoint', 'error_message')
    readonly_fields = ('endpoint', 'status_code', 'response_time', 'timestamp', 'success', 'error_message')
    ordering = ('-timestamp',)

    def has_add_permission(self, request):
        return False  # Logs are read-only in the admin panel

    def has_change_permission(self, request, obj=None):
        return False  # Logs are read-only in the admin panel
