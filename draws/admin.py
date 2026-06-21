from django.contrib import admin
from .models import Draw, DrawEntry, WinnerVerification
from .services import run_draw


class DrawEntryInline(admin.TabularInline):
    model = DrawEntry
    extra = 0
    readonly_fields = ('user', 'numbers_played', 'match_count', 'is_winner', 'prize_amount')
    can_delete = False


@admin.register(Draw)
class DrawAdmin(admin.ModelAdmin):
    list_display = ('draw_month', 'logic_type', 'status', 'total_prize_pool', 'jackpot_rollover_amount')
    list_filter = ('status', 'logic_type')
    search_fields = ('draw_month',)
    inlines = [DrawEntryInline]
    actions = ['run_simulation_random', 'run_simulation_algorithmic', 'publish_draw']

    @admin.action(description='Run SIMULATION (random logic)')
    def run_simulation_random(self, request, queryset):
        for draw in queryset:
            run_draw(draw.draw_month, logic_type='random', publish=False)
        self.message_user(request, f"Simulated {queryset.count()} draw(s) with random logic.")

    @admin.action(description='Run SIMULATION (algorithmic logic)')
    def run_simulation_algorithmic(self, request, queryset):
        for draw in queryset:
            run_draw(draw.draw_month, logic_type='algorithmic', publish=False)
        self.message_user(request, f"Simulated {queryset.count()} draw(s) with algorithmic logic.")

    @admin.action(description='PUBLISH selected draw(s) (uses current logic_type)')
    def publish_draw(self, request, queryset):
        for draw in queryset:
            run_draw(draw.draw_month, logic_type=draw.logic_type, publish=True)
        self.message_user(request, f"Published {queryset.count()} draw(s).")


@admin.register(DrawEntry)
class DrawEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'draw', 'match_count', 'is_winner', 'prize_amount')
    list_filter = ('is_winner', 'draw')
    search_fields = ('user__username',)
    autocomplete_fields = ['user', 'draw']


@admin.register(WinnerVerification)
class WinnerVerificationAdmin(admin.ModelAdmin):
    list_display = ('draw_entry', 'review_status', 'payment_status', 'reviewed_at', 'paid_at')
    list_filter = ('review_status', 'payment_status')
    autocomplete_fields = ['draw_entry']
    actions = ['approve_winners', 'reject_winners', 'mark_as_paid']

    @admin.action(description='Approve selected winner verification(s)')
    def approve_winners(self, request, queryset):
        from django.utils import timezone
        queryset.update(review_status='approved', reviewed_at=timezone.now())
        self.message_user(request, f"Approved {queryset.count()} verification(s).")

    @admin.action(description='Reject selected winner verification(s)')
    def reject_winners(self, request, queryset):
        from django.utils import timezone
        queryset.update(review_status='rejected', reviewed_at=timezone.now())
        self.message_user(request, f"Rejected {queryset.count()} verification(s).")

    @admin.action(description='Mark selected as PAID')
    def mark_as_paid(self, request, queryset):
        from django.utils import timezone
        approved_only = queryset.filter(review_status='approved')
        approved_only.update(payment_status='paid', paid_at=timezone.now())
        skipped = queryset.count() - approved_only.count()
        msg = f"Marked {approved_only.count()} as paid."
        if skipped:
            msg += f" Skipped {skipped} not yet approved."
        self.message_user(request, msg)