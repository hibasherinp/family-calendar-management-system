from django.contrib.auth.models import AbstractUser
from django.db import models

from django.contrib.auth.models import AbstractUser
from django.db import models
from families.models import Family

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('member', 'Member'),
        ('planner', 'Planner'),
        ('child', 'Child'),  # ✅ Added child role
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    full_name = models.CharField(max_length=200, blank=True, null=True)
    familys = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='user_set', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Force new planners to be inactive until approved
        if not self.pk and self.role in ["planner", "admin"]:
            self.is_active = False
        super().save(*args, **kwargs)
