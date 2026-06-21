from django.contrib import admin
from .models import GolfScore


@admin.register(GolfScore)
class GolfScoreAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'date_played', 'created_at')
    list_filter = ('date_played',)
    search_fields = ('user__username',)
    autocomplete_fields = ['user']
    ordering = ('-date_played',)