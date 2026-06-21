from django.db import models
from django.conf import settings


class Draw(models.Model):
    LOGIC_CHOICES = [
        ('random', 'Random'),
        ('algorithmic', 'Algorithmic (weighted by score frequency)'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft / Simulation'),
        ('published', 'Published'),
    ]

    draw_month = models.DateField(help_text="First day of the month, e.g. 2026-04-01")
    logic_type = models.CharField(max_length=20, choices=LOGIC_CHOICES, default='random')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')

    winning_numbers = models.JSONField(default=list)

    total_prize_pool = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    pool_5match = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    pool_4match = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    pool_3match = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    jackpot_rollover_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['draw_month']
        ordering = ['-draw_month']

    def __str__(self):
        return f"Draw {self.draw_month.strftime('%B %Y')} ({self.status})"


class DrawEntry(models.Model):
    draw = models.ForeignKey(Draw, on_delete=models.CASCADE, related_name='entries')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='draw_entries')
    numbers_played = models.JSONField()

    match_count = models.PositiveSmallIntegerField(default=0)
    is_winner = models.BooleanField(default=False)
    prize_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        unique_together = ['draw', 'user']

    def __str__(self):
        return f"{self.user.username} - Draw {self.draw.draw_month}"


class WinnerVerification(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]
    REVIEW_STATUS_CHOICES = [
        ('awaiting_proof', 'Awaiting Proof'),
        ('submitted', 'Submitted - Awaiting Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    draw_entry = models.OneToOneField(DrawEntry, on_delete=models.CASCADE, related_name='verification')
    proof_screenshot = models.ImageField(upload_to='winner_proofs/', blank=True, null=True)
    review_status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES, default='awaiting_proof')
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Verification - {self.draw_entry}"