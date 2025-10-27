# planner/models.py
from django.db import models
from django.conf import settings
from calendars.models import Event
from users.models import User

class Task(models.Model):
    planner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'planner'}
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    due_date = models.DateTimeField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Note(models.Model):
    planner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'planner'}
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


# Create your models here.
class PlannerResponse(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="responses")
    planner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=False)
    message = models.TextField(blank=True, null=True)
    quotation_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        unique_together = ("event", "planner")

    def __str__(self):
        return f"{self.planner} → {self.event} ({'Available' if self.is_available else 'Not Available'})"