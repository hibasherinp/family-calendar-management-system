from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from users.models import User
from families.models import FamilyMembership,Family
from calendars.models import Event
from calendars.models import Attendee,Reminder  # Make sure Attendee is imported
from calendars.forms import FamilyEventResponseForm
from django.utils import timezone
from .forms import CustomUserChangeForm 
from .models import Photo
from .forms import PhotoUploadForm
from django.db.models.functions import TruncMonth
from django.db.models import Count





@login_required
def child_dashboard(request):
    """Dashboard for child users"""
    user = request.user

    if user.role != "child":
        messages.error(request, "Only child accounts can access this page.")
        return redirect("home")

    # Get all approved, unblocked family memberships for the child
    memberships = FamilyMembership.objects.filter(
        user=user, is_approved=True, is_blocked=False
    ).select_related("family")

    if not memberships.exists():
        messages.info(request, "You are not linked to any family yet.")
        return redirect("home")

    # Pick the first family for preview purposes
    membership = memberships.first()
    family = membership.family

    # Latest 4 photos for preview
    photos_preview = Photo.objects.filter(family=family).order_by('-uploaded_at')[:4]

    # Fetch parents across these families
    families = [m.family for m in memberships]
    parents = User.objects.filter(
        family_membership__family__in=families, role="member"
    ).distinct()

    # Fetch planners across these families
    planners = User.objects.filter(
        family_membership__family__in=families, role="planner"
    ).distinct()

    # Fetch events created by parents
    events = Event.objects.filter(
        created_by__in=parents
    ).select_related("calendar", "created_by").order_by("starts_at")

    # Attach RSVP status
    for event in events:
        attendee = Attendee.objects.filter(event=event, user=user).first()
        event.rsvp_status = attendee.rsvp_status.capitalize() if attendee else "Pending"

    reminders = Reminder.objects.filter(
        user=user
    ).select_related("event").order_by("event__starts_at")


    events_by_month = events.annotate(month=TruncMonth('starts_at')).values('month').annotate(count=Count('id')).order_by('month')
    events_labels = [e['month'].strftime('%b %Y') for e in events_by_month]
    events_data = [e['count'] for e in events_by_month]

    # Reminders per month
    reminders_by_month = reminders.annotate(month=TruncMonth('event__starts_at')).values('month').annotate(count=Count('id')).order_by('month')
    reminders_labels = [r['month'].strftime('%b %Y') for r in reminders_by_month]
    reminders_data = [r['count'] for r in reminders_by_month]


    context = {
        "families": families,
        "user": user,
        "events": events,
        "planners": planners,
        "parents": parents,
        "reminders": reminders,
        "photos_preview": photos_preview,
        "family": family,  # pass a family for gallery preview
        'events_labels': events_labels,
        'events_data': events_data,
        'reminders_labels': reminders_labels,
        'reminders_data': reminders_data,
    }

    return render(request, "child_dashboard.html", context)



@login_required
def child_respond_event(request, event_id):
    """Allow a child to respond to a parent's event using Attendee model."""
    event = get_object_or_404(Event, id=event_id)
    user = request.user

    if user.role != "child":
        messages.error(request, "Only child accounts can respond.")
        return redirect("home")

    # Prevent responding to own event (just in case)
    if event.created_by == user:
        messages.warning(request, "You cannot respond to your own event.")
        return redirect("child_dashboard")

    # Get or create attendee record
    attendee, created = Attendee.objects.get_or_create(event=event, user=user)

    if request.method == "POST":
        # Get values from form
        rsvp = request.POST.get("response")
        comment = request.POST.get("comment", "")

        if rsvp not in ["yes", "no", "maybe"]:
            messages.error(request, "Please select a valid response.")
            return redirect("respond_event", event_id=event.id)
    

        # Save RSVP
        attendee.rsvp_status = rsvp
        attendee.notified_at = timezone.now()
        attendee.comment = comment  # Make sure Attendee model has `comment` field
        attendee.save()

        messages.success(request, f"Your response ({rsvp.capitalize()}) has been recorded.")
        return redirect("family-dashboard")  # Redirect to family dashboard

    return render(request, "respond_event.html", {"event": event, "attendee": attendee})

@login_required
def child_view_event(request, event_id):
    """Show details of a single event to a child"""
    event = get_object_or_404(Event, id=event_id)

    # Only children of the event's family can view
    if request.user.role != "child":
        messages.error(request, "Access denied.")
        return redirect("home")

    membership = FamilyMembership.objects.filter(user=request.user, family=event.calendar.family, is_approved=True, is_blocked=False).first()
    if not membership:
        messages.error(request, "You are not linked to this family.")
        return redirect("home")

    # Fetch user's attendee status
    attendee = Attendee.objects.filter(event=event, user=request.user).first()

    context = {
        "event": event,
        "attendee": attendee,
    }
    return render(request, "child_view_event.html", context)



@login_required
def set_reminder(request, event_id):
    """Allow a child to create or edit a reminder for an event."""
    event = get_object_or_404(Event, id=event_id)

    # Restrict access to children only
    if request.user.role != "child":
        messages.error(request, "Only children can set reminders.")
        return redirect("child_dashboard")

    # Get or create reminder
    reminder, created = Reminder.objects.get_or_create(
        event=event,
        user=request.user,
        defaults={"minutes_before": 10}
    )

    if request.method == "POST":
        minutes_before = request.POST.get("minutes_before")
        if minutes_before:
            reminder.minutes_before = int(minutes_before)
            reminder.save()
            messages.success(
                request, f"Reminder updated to {minutes_before} minutes before '{event.title}'."
            )
            return redirect("child_dashboard")

    context = {
        "event": event,
        "reminder": reminder,
        "created": created,
    }
    return render(request, "set_reminder.html", context)

 # You can use Django's built-in UserChangeForm too


@login_required
def edit_child(request, child_id):
    # Load child user and ensure role is 'child'
    child = get_object_or_404(User, id=child_id, role='child')

    # Allow if current user is the child themself OR parent of the child OR admin
    is_self = (request.user.id == child.id)
    is_admin = request.user.role == 'admin'
    is_parent_of_child = False

    # Check parent membership if not self/admin
    if not (is_self or is_admin):
        parent_membership = FamilyMembership.objects.filter(user=request.user, role="parent").first()
        if parent_membership:
            # child must be in same family
            is_parent_of_child = FamilyMembership.objects.filter(
                family=parent_membership.family,
                user=child
            ).exists()

    if not (is_self or is_admin or is_parent_of_child):
        messages.error(request, "You don’t have permission to edit this child.")
        return redirect("home")

    if request.method == "POST":
        form = CustomUserChangeForm(request.POST, instance=child)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            # If the child edited their own profile, stay on dashboard
            return redirect("child_dashboard") if is_self else redirect("family_dashboard")
    else:
        form = CustomUserChangeForm(instance=child)

    return render(request, "edit_child.html", {"form": form, "child": child})

# in views.py


@login_required
def family_gallery(request, family_id):
    family = get_object_or_404(Family, id=family_id)

    # Fetch all photos for this family
    photos = Photo.objects.filter(family=family).order_by('-uploaded_at')

    # Handle upload form
    if request.method == 'POST':
        form = PhotoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.family = family        # Assign family
            photo.uploader = request.user
            photo.save()
            messages.success(request, "Photo uploaded successfully!")
            return redirect('family_gallery', family_id=family_id)
        else:
            messages.error(request, "Something went wrong while uploading.")
    else:
        form = PhotoUploadForm()

    return render(request, 'family_gallery.html', {
        'family': family,
        'form': form,
        'photos': photos,
    })



@login_required
def delete_photo(request, photo_id):
    photo = get_object_or_404(Photo, id=photo_id)
    
    # Only uploader can delete
    if photo.uploader != request.user:
        messages.error(request, "You cannot delete this photo.")
        return redirect('family_gallery')
    family_id = photo.uploader.family.id 
    photo.delete()
    messages.success(request, "Photo deleted successfully!")
    return redirect('family_gallery', family_id=family_id)