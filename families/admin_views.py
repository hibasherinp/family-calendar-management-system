from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from .models import Family
from .serializers import FamilySerializer
from django.contrib.auth.decorators import login_required
from families.models import FamilyMembership
from django.contrib import messages
from django.shortcuts import render,redirect
from calendars.models import Calendar,Event
from planner.models import PlannerResponse


User = get_user_model()

class AdminFamilyViewSet(viewsets.ModelViewSet):
    queryset = Family.objects.all()
    serializer_class = FamilySerializer

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        family = self.get_object()
        if not hasattr(family, "approved"):
            # If you haven’t added approved field yet, add it in Family model
            return Response({"error": "Family model needs 'approved' field"}, status=400)

        family.approved = True
        family.save()
        return Response({"status": "Family approved"})

    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):
        family = self.get_object()
        new_owner_id = request.data.get("new_owner")
        new_owner = get_object_or_404(User, id=new_owner_id)
        family.created_by = new_owner
        family.save()
        return Response({"status": f"Ownership transferred to {new_owner.username}"})


@login_required
def family_dashboard(request):
    """Dashboard showing shared events, calendars, and members of the same family."""

    # ✅ Step 1: Find the family this user belongs to
    membership = FamilyMembership.objects.filter(user=request.user).select_related("family").first()

    if membership:
        family = membership.family
        role = membership.role_in_family
    else:
        # Fallback — if this user is the creator and not explicitly added in membership
        family = Family.objects.filter(created_by=request.user).first()
        role = "member"

    # ✅ Step 2: Handle if user is not in any family
    if not family:
        messages.error(request, "You are not part of any family yet.")
        return redirect("home")  # adjust this to your homepage

    # ✅ Step 3: Fetch shared family data
    calendars = Calendar.objects.filter(family=family)
    events = Event.objects.filter(calendar__family=family).select_related("calendar", "created_by")
    planners = User.objects.filter(
        familymembership__family=family,
        familymembership__role_in_family="planner"
    )
    children = FamilyMembership.objects.filter(
        family=family,
        role_in_family="child"
    ).select_related("user")

    # ✅ Step 4: Attach responses to each event
    for event in events:
        event.planner_responses = PlannerResponse.objects.filter(event=event)


    # ✅ Step 5: Send to template
    context = {
        "family": family,
        "role": role,
        "calendars": calendars,
        "events": events,
        "children": children,
        "planners": planners,
    }

    return render(request, "family_dashboard.html", context)
