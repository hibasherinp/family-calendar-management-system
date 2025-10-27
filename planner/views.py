# planner/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Task, Note,PlannerResponse
from calendars.models import PlannerAssignment,Event
from django.contrib import messages
from .forms import PlannerProfileForm
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone


# ✅ Utility check
def is_planner(user):
    return user.is_authenticated and user.role == "planner"


@login_required
@user_passes_test(is_planner)
def planner_dashboard(request):
    tasks = Task.objects.filter(planner=request.user)
    notes = Note.objects.filter(planner=request.user)
    schedules = PlannerAssignment.objects.filter(planner=request.user)

    # Calculate completed percentage for tasks
    total_tasks = tasks.count()
    completed_tasks = tasks.filter(is_completed=True).count() if total_tasks else 0
    completed_percent = int((completed_tasks / total_tasks) * 100) if total_tasks else 0

    return render(request, "planner_dashboard.html", {
        "tasks": tasks,
        "notes": notes,
        "schedules": schedules,
        "completed_percent": completed_percent,  # pass to template
        "total_tasks": total_tasks,            # optional, for display
        "completed_tasks": completed_tasks,    # optional, for display
    })


# -------- TASKS --------
@login_required
@user_passes_test(is_planner)
def manage_tasks(request):
    tasks = Task.objects.filter(planner=request.user)
    return render(request, "manage_tasks.html", {"tasks": tasks})


@login_required
@user_passes_test(is_planner)
def add_task(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        due_date = request.POST.get("due_date")
        Task.objects.create(
            planner=request.user,
            title=title,
            description=description,
            due_date=due_date
        )
        return redirect("manage_tasks")
    return render(request, "add_task.html")


@login_required
@user_passes_test(is_planner)
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, planner=request.user)
    task.is_completed = True
    task.save()
    return redirect("manage_tasks")


# -------- NOTES --------
@login_required
@user_passes_test(is_planner)
def manage_notes(request):
    notes = Note.objects.filter(planner=request.user)
    return render(request, "manage_notes.html", {"notes": notes})


@login_required
@user_passes_test(is_planner)
def add_note(request):
    if request.method == "POST":
        content = request.POST.get("content")
        Note.objects.create(planner=request.user, content=content)
        return redirect("manage_notes")
    return render(request, "add_note.html")


# -------- SCHEDULES --------
@login_required
@user_passes_test(is_planner)
def manage_schedules(request):
    now = timezone.now()

    # 🗑️ Delete past schedules (where the event already ended)
    PlannerAssignment.objects.filter(event__ends_at__lt=now).delete()

    # 📅 Fetch only upcoming schedules (events that haven't ended yet)
    schedules = (
        PlannerAssignment.objects.filter(planner=request.user, event__ends_at__gte=now)
        .select_related('event')
        .order_by('event__starts_at')
    )

    # 💬 Attach the planner's response to each assignment
    for assignment in schedules:
        assignment.response = (
            PlannerResponse.objects.filter(event=assignment.event, planner=request.user).first()
        )

    return render(request, "manage_schedules.html", {"schedules": schedules})


@login_required
def view_schedule(request, event_id):
    """Show details of a single event with availability buttons"""
    schedule = get_object_or_404(PlannerAssignment, event__id=event_id, planner=request.user)
    event = schedule.event

    context = {"event": event}
    return render(request, "view_schedule.html", context)

@login_required
@user_passes_test(is_planner)
def update_schedule_status(request, assignment_id):
    assignment = get_object_or_404(PlannerAssignment, id=assignment_id, planner=request.user)
    if request.method == "POST":
        is_available = request.POST.get("is_available") == "True"

        # Create or update PlannerResponse
        PlannerResponse.objects.update_or_create(
            event=assignment.event,
            planner=request.user,
            defaults={"is_available": is_available},
        )

    return redirect("manage_schedules")



@login_required
def schedule_quotation(request, event_id):
    """Planner can submit availability/quotation for a schedule"""
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        is_available = request.POST.get("is_available") == "true"
        message = request.POST.get("message", "")
        quotation = request.POST.get("quotation_amount", "")

        # ✅ Save or update planner's response
        response, created = PlannerResponse.objects.update_or_create(
            event=event,
            planner=request.user,
            defaults={
                "is_available": is_available,
                "message": message,
                "quotation_amount": quotation if quotation else None,
            }
        )

        # ✅ Notify ONLY the event creator (family member)
        if event.created_by and event.created_by.email:
            subject = f"Update on Event: {event.title}"
            status = "Available ✅" if is_available else "Not Available ❌"

            body = (
                f"Planner {request.user.get_full_name() or request.user.username} "
                f"has updated their availability for your event '{event.title}'.\n\n"
                f"Status: {status}\n"
                f"Message: {message or 'No message'}\n"
            )
            if quotation:
                body += f"Quotation: ₹{quotation}\n"

            body += "\nLogin to the Family Dashboard to view details."

            send_mail(
                subject,
                body,
                getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"),
                [event.created_by.email],
                fail_silently=True,
            )

        return redirect("manage_schedules")

    context = {"event": event}
    return render(request, "schedule_quotation.html", context)



@login_required
def planner_edit_profile(request):
    user = request.user

    if user.role != "planner":
        messages.error(request, "Only planners can access this page.")
        return redirect("home")  # redirect to safe page

    if request.method == "POST":
        form = PlannerProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("planner_dashboard")
    else:
        form = PlannerProfileForm(instance=user)

    return render(request, "planner_edit_profile.html", {"form": form})
