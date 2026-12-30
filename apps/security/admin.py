from django.contrib import admin

from .models import SecurityEvent


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'kind', 'ip', 'detail')
    list_filter = ('kind',)
    search_fields = ('ip', 'detail')
