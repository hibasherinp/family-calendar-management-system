from rest_framework import serializers
from .models import Calendar, Event, Attendee, PlannerAssignment, Reminder

class CalendarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calendar
        fields = "__all__"

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = "__all__"

class AttendeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendee
        fields = "__all__"

class PlannerAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlannerAssignment
        fields = "__all__"

class ReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reminder
        fields = "__all__"


class PlannerEventSerializer(serializers.ModelSerializer):
    calendar_name = serializers.CharField(source="calendar.name", read_only=True)
    planner = serializers.SerializerMethodField()
    attendees = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "start_time",
            "end_time",
            "calendar",
            "calendar_name",
            "planner",
            "attendees",
            "created_by",
        ]

    def get_planner(self, obj):
        # get the assigned planner(s)
        assignments = PlannerAssignment.objects.filter(event=obj)
        return [assignment.planner.username for assignment in assignments]

    def get_attendees(self, obj):
        attendees = Attendee.objects.filter(event=obj)
        return [attendee.user.username for attendee in attendees]



