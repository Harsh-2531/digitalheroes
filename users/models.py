from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model. Extends Django's built-in user to keep
    username/email/password/auth behavior, and adds PRD-specific fields.
    """
    is_admin_user = models.BooleanField(
        default=False,
        help_text="True for platform Administrators (PRD: Administrator role)"
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username