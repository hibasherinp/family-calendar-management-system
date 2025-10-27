from django.db import models
from django.conf import settings
from families.models import Family

class Calendar(models.Model):
    VISIBILITY_CHOICES = [
        ('private', 'Private'),
        ('family', 'Family'),
        ('public', 'Public'),
    ]
    family = models.ForeignKey(Family, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=150)
    color = models.CharField(max_length=10, default="#000000")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES)

    def __str__(self):
        # Shows readable name in admin and dropdowns
        return f"{self.name} ({self.visibility.capitalize()})"


class Event(models.Model):
    calendar = models.ForeignKey(Calendar, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    all_day = models.BooleanField(default=False)
    recurrence_rule = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    assigned_member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_events"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        
        return f"{self.title} ({self.starts_at:%b %d, %Y})"


class Attendee(models.Model):
    RSVP_CHOICES = [
        ('yes', 'Yes'),
        ('no', 'No'),
        ('maybe', 'Maybe'),
        ('pending', 'Pending'),
    ]
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rsvp_status = models.CharField(max_length=10, choices=RSVP_CHOICES, default='pending')
    notified_at = models.DateTimeField(blank=True, null=True)
    comment = models.TextField(blank=True, null=True)

class PlannerAssignment(models.Model):
    planner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'planner'})
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)

class Reminder(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    minutes_before = models.IntegerField(default=10)
    sent_at = models.DateTimeField(blank=True, null=True)

class FamilyEventResponse(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="family_responses")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_attending = models.BooleanField(default=True)
    message = models.TextField(blank=True, null=True)
    responded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")

    def __str__(self):
        return f"{self.user.username} - {'Attending' if self.is_attending else 'Not attending'}"
