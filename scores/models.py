from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class GolfScore(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='golf_scores')
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(45)])
    date_played = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'date_played'], name='unique_score_per_user_per_date')
        ]
        ordering = ['-date_played']

    def __str__(self):
        return f"{self.user.username} - {self.score} on {self.date_played}"