from django import forms
from .models import Calendar, Event, FamilyEventResponse
from users.models import User


class CalendarForm(forms.ModelForm):
    class Meta:
        model = Calendar
        fields = ["name", "color", "visibility"]
        widgets = {
            "color": forms.TextInput(attrs={"type": "color"}),
        }


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            "calendar",
            "title",
            "description",
            "location",
            "starts_at",
            "ends_at",
            "all_day",
            "recurrence_rule",
        ]
        widgets = {
            "starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "ends_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    # ✅ must be OUTSIDE Meta, properly indented
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)  # safely remove user
        super().__init__(*args, **kwargs)

        if user:
            # Filter only calendars created by this user
            calendars = Calendar.objects.filter(created_by=user)
            self.fields["calendar"].queryset = calendars

            # Auto-select if only one calendar exists
            if calendars.count() == 1:
                self.fields["calendar"].initial = calendars.first()


class FamilyEventResponseForm(forms.ModelForm):
    class Meta:
        model = FamilyEventResponse
        fields = ["is_attending", "message"]
        widgets = {
            "is_attending": forms.Select(
                choices=[(True, "Attending"), (False, "Not Attending")],
                attrs={"class": "form-select"},
            ),
            "message": forms.Textarea(
                attrs={"class": "form-control", "rows": 3, "placeholder": "Optional message"}
            ),
        }
