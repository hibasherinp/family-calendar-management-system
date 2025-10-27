from django.contrib import admin
from .models import (
    Calendar,
    Event,
    Attendee,
    PlannerAssignment,
    Reminder,
    FamilyEventResponse,
)


@admin.register(Calendar)
class CalendarAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'family', 'created_by', 'visibility', 'color')
    list_filter = ('visibility', 'family')
    search_fields = ('name', 'family__name', 'created_by__username')
    ordering = ('name',)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'calendar',
        'starts_at',
        'ends_at',
        'created_by',
        'assigned_member',
    )
    list_filter = ('calendar', 'starts_at', 'ends_at')
    search_fields = ('title', 'calendar__name', 'created_by__username')
    ordering = ('-starts_at',)


@admin.register(Attendee)
class AttendeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'event', 'user', 'rsvp_status', 'notified_at')
    list_filter = ('rsvp_status',)
    search_fields = ('event__title', 'user__username')
    ordering = ('event',)


@admin.register(PlannerAssignment)
class PlannerAssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'planner', 'event', 'assigned_at')
    search_fields = ('planner__username', 'event__title')
    ordering = ('-assigned_at',)


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('id', 'event', 'user', 'minutes_before', 'sent_at')
    search_fields = ('event__title', 'user__username')
    ordering = ('-sent_at',)


@admin.register(FamilyEventResponse)
class FamilyEventResponseAdmin(admin.ModelAdmin):
    list_display = ('id', 'event', 'user', 'is_attending', 'message', 'responded_at')
    list_filter = ('is_attending',)
    search_fields = ('event__title', 'user__username', 'message')
    ordering = ('-responded_at',)

