from django import forms
from calendars.models import PlannerAssignment, Event
from users.models import User
from .models import FamilyMembership
from django import forms
from calendars.models import  Reminder
from planner.models import PlannerResponse


class PlannerAssignmentForm(forms.ModelForm):
    class Meta:
        model = PlannerAssignment
        fields = ["planner", "event"]

    def __init__(self, *args, **kwargs):
        family = kwargs.pop("family", None)
        super().__init__(*args, **kwargs)

        if family:
            # Show only planners from this family
            self.fields["planner"].queryset = User.objects.filter(
                familymembership__family=family,
                role="planner",
            )
            # Show only events from this family's calendars
            self.fields["event"].queryset = Event.objects.filter(
                calendar__family=family
            )


class MemberProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "full_name", "email"]  # editable fields







class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["minutes_before"]
        widgets = {
            "minutes_before": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }
