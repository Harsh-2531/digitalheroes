from django.contrib import admin
from .models import Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'charity', 'charity_contribution_percent', 'renewal_date')
    list_filter = ('plan', 'status')
    search_fields = ('user__username', 'user__email')
    autocomplete_fields = ['user', 'charity']