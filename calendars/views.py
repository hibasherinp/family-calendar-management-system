from rest_framework import viewsets, permissions
from .models import Event, PlannerAssignment,Calendar,Attendee,Reminder,Event,PlannerAssignment
from .serializers import CalendarSerializer,AttendeeSerializer
from .serializers import PlannerAssignmentSerializer, PlannerEventSerializer,ReminderSerializer
from django.contrib.auth.decorators import user_passes_test,login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Calendar,FamilyEventResponse
from .forms import CalendarForm, FamilyEventResponseForm
from families.models import FamilyMembership
from django.contrib import messages
from families.forms import  ReminderForm
from .forms import  EventForm
from django.core.paginator import Paginator
from django.db.models import Q




class PlannerAssignmentViewSet(viewsets.ModelViewSet):
    queryset = PlannerAssignment.objects.all()
    serializer_class = PlannerAssignmentSerializer

class IsPlannerAssigned(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role != 'planner':
            return False
        return PlannerAssignment.objects.filter(event=obj, planner=request.user).exists()

class PlannerEventViewSet(viewsets.ModelViewSet):
    serializer_class = PlannerEventSerializer
    permission_classes = [permissions.IsAuthenticated, IsPlannerAssigned]

    def get_queryset(self):
        if self.request.user.role == 'planner':
            return Event.objects.filter(plannerassignment__planner=self.request.user)
        return Event.objects.none()

    def perform_create(self, serializer):
        if self.request.user.role == 'planner':
            serializer.save(created_by=self.request.user)

class CalendarViewSet(viewsets.ModelViewSet):
    queryset = Calendar.objects.all()
    serializer_class = CalendarSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: limit calendars to the user's families
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Calendar.objects.all()
        elif user.role in ['member', 'planner','child']:
            return Calendar.objects.filter(family__familymembership__user=user).distinct()
        return Calendar.objects.none()
    
class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = PlannerEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: limit events to user's families
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Event.objects.all()
        elif user.role in ['member', 'planner','child']:
            return Event.objects.filter(calendar__family__familymembership__user=user).distinct()
        return Event.objects.none()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class AttendeeViewSet(viewsets.ModelViewSet):
    queryset = Attendee.objects.all()
    serializer_class = AttendeeSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: filter attendees by events user has access to
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Attendee.objects.all()
        elif user.role in ['member', 'planner','child']:
            return Attendee.objects.filter(event__calendar__family__familymembership__user=user)
        return Attendee.objects.none()



class ReminderViewSet(viewsets.ModelViewSet):
    queryset = Reminder.objects.all()
    serializer_class = ReminderSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: only show reminders for events the user can access
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Reminder.objects.all()
        elif user.role in ['member', 'planner','child']:
            return Reminder.objects.filter(event__calendar__family__familymembership__user=user)
        return Reminder.objects.none()


def home(request):
    return render(request, 'home.html')

def calendars_list(request):
    calendars = Calendar.objects.all()
    return render(request, 'calendars.html', {'calendars': calendars})

 # add at the top if not already imported

def events_list(request):
    user = request.user
    query = request.GET.get('q')  # get search term

    if user.role == "admin":
        # Admin sees all events
        events = Event.objects.all().order_by('-starts_at')
    else:
        # Other users see only events they created
        events = Event.objects.filter(created_by=user).order_by('-starts_at')

    # Apply search filter if query exists
    if query:
        events = events.filter(
            Q(title__icontains=query) |
            Q(calendar__name__icontains=query) |
            Q(created_by__username__icontains=query)
        )

    return render(request, 'family_events.html', {'events': events})




@login_required
def admin_event_list(request):
    query = request.GET.get('q', '')

    events_list = Event.objects.select_related('calendar', 'created_by').order_by('-id')

    if query:
        events_list = events_list.filter(
            Q(title__icontains=query) |
            Q(calendar__name__icontains=query) |
            Q(created_by__username__icontains=query)
        )

    paginator = Paginator(events_list, 5)
    page_number = request.GET.get('page')
    events = paginator.get_page(page_number)

    return render(request, 'events.html', {'events': events, 'query': query})




def planner_assignments_list(request):
    assignments = PlannerAssignment.objects.all()
    return render(request, 'planner_assignments.html', {'assignments': assignments})

def attendees_list(request):
    attendees = Attendee.objects.all()
    return render(request, 'attendees.html', {'attendees': attendees})

def reminders_list(request):
    reminders = Reminder.objects.all()
    return render(request, 'reminders.html', {'reminders': reminders})

def is_admin(user):
    return user.is_authenticated and user.role == "admin"

@login_required
@user_passes_test(is_admin)
#def manage_calendars(request):
    
   # return render(request, "manage_calender.html")

def is_admin(user):
    return user.role == "admin"

@login_required

@login_required
def manage_calendars(request):
    query = request.GET.get('q', '')

    calendars_list = Calendar.objects.select_related('family', 'created_by').order_by('id')

    if query:
        calendars_list = calendars_list.filter(
            Q(name__icontains=query) | Q(family__name__icontains=query)
        )

    paginator = Paginator(calendars_list, 5)
    page_number = request.GET.get('page')
    calendars = paginator.get_page(page_number)

    return render(request, "manage_calender.html", {"calendars": calendars})


@login_required

def delete_calendar(request, calendar_id):
    calendar = get_object_or_404(Calendar, id=calendar_id)
    calendar.delete()
    return redirect("manage_calendars")

@login_required

def edit_calendar(request, calendar_id):
    calendar = get_object_or_404(Calendar, id=calendar_id)
    if request.method == "POST":
        form = CalendarForm(request.POST, instance=calendar)
        if form.is_valid():
            form.save()
            return redirect("manage_calendars")
    else:
        form = CalendarForm(instance=calendar)
    return render(request, "edit_calendar.html", {"form": form})

@login_required

def manage_events(request):
    return render(request, "family_events.html")
def manage_events_admin(request):
    return redirect("admin_event_list")
    

@login_required
def create_calendar(request):
    membership = FamilyMembership.objects.filter(user=request.user).first()
    if not membership:
        return redirect("family-dashboard")

    family = membership.family

    if request.method == "POST":
        form = CalendarForm(request.POST)
        if form.is_valid():
            calendar = form.save(commit=False)
            calendar.family = family
            calendar.created_by = request.user
            calendar.save()
            messages.success(request, "🎉 Calendar created successfully!")
            return redirect("family-dashboard")
    else:
        form = CalendarForm()

    return render(request, "create_calendar.html", {"form": form})

from django.db.models import Q

def family_calendar_view(request):
    user = request.user
    calendars = Calendar.objects.none()
    family = None

    # Get user's family membership
    membership = user.family_membership.filter(is_active=True, is_approved=True).first()
    if membership:
        family = membership.family

    if user.role == 'child':
        if family:
            # Get parent IDs in the family
            parent_ids = family.membership.filter(
                is_active=True,
                is_approved=True,
                user__role__in=['member', 'planner', 'admin']
            ).values_list('user_id', flat=True)

            # Calendars created by parents OR public calendars
            calendars = Calendar.objects.filter(
                Q(created_by__id__in=parent_ids) | Q(visibility='public')
            )
        else:
            calendars = Calendar.objects.filter(visibility='public')

    elif user.role in ['member', 'planner']:
        calendars = Calendar.objects.filter(
            Q(created_by=user) | Q(visibility='public')
        )

    elif user.role == 'admin':
        calendars = Calendar.objects.all()

    calendars = calendars.distinct()
    return render(request, "calendar_view.html", {"calendars": calendars, "family": family})

@login_required
def create_event(request):
    if request.method == "POST":
        form = EventForm(request.POST, user=request.user)  # 👈 pass user to form
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user  # assign current user
            event.save()
            return redirect("event_list")  # redirect to event list page
    else:
        form = EventForm(user=request.user)  # 👈 pass user to form on GET request too

    return render(request, "create_event.html", {"form": form})

@login_required
def delete_event(request, event_id):
    """Delete a family event"""
    event = get_object_or_404(Event, id=event_id)

    # ✅ Ensure user belongs to the same family before deleting
    membership = FamilyMembership.objects.filter(user=request.user, family=event.calendar.family).first()
    if not membership:
        messages.error(request, "You are not authorized to delete this event.")
        return redirect("family-dashboard")

    if request.method == "POST":
        event.delete()
        messages.success(request, "Event deleted successfully!")
        return redirect("family-dashboard")

    return redirect("family-dashboard")


# views.py




@login_required
def respond_event(request, event_id):
    """Allow a family member to respond to another member's event."""
    event = get_object_or_404(Event, id=event_id)

    # Prevent responding to your own event
    if event.created_by == request.user:
        messages.warning(request, "You cannot respond to your own event.")
        return redirect("family-dashboard")

    # Get or create existing response
    existing_response = FamilyEventResponse.objects.filter(event=event, user=request.user).first()

    if request.method == "POST":
        form = FamilyEventResponseForm(request.POST, instance=existing_response)
        if form.is_valid():
            response = form.save(commit=False)
            response.event = event
            response.user = request.user
            response.save()
            messages.success(request, "Your response has been recorded.")
            return redirect("family-dashboard")
    else:
        form = FamilyEventResponseForm(instance=existing_response)

    return render(request, "respond_event.html", {"form": form, "event": event})

@login_required
def set_reminder(request, event_id):
    """Allow users to set a reminder for an event."""
    event = get_object_or_404(Event, id=event_id)

    # Prevent setting reminder for own event if desired
    if event.created_by == request.user:
        messages.warning(request, "You cannot set a reminder for your own event.")
        return redirect("family-dashboard")

    # If user already has a reminder for this event, edit it instead of duplicate
    existing_reminder = Reminder.objects.filter(event=event, user=request.user).first()

    if request.method == "POST":
        form = ReminderForm(request.POST, instance=existing_reminder)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.event = event
            reminder.user = request.user
            reminder.save()
            messages.success(request, "Reminder has been set successfully.")
            return redirect("family-dashboard")
    else:
        form = ReminderForm(instance=existing_reminder)

    return render(request, "set_reminder.html", {"form": form, "event": event})

@login_required
def view_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Security: allow only family members
    membership = FamilyMembership.objects.filter(user=request.user, family=event.calendar.family).first()
    if not membership:
        return redirect("family-dashboard")

    return render(request, "view_event.html", {"event": event})


@login_required
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Only the creator can edit
    if event.created_by != request.user:
        messages.error(request, "You are not allowed to edit this event.")
        return redirect("view_event", event_id=event.id)

    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully!")
            return redirect("view_event", event_id=event.id)
    else:
        form = EventForm(instance=event)

    return render(request, "edit_event.html", {"form": form, "event": event})

