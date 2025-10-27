from rest_framework import viewsets, permissions
from .models import Family, FamilyMembership
from .serializers import FamilySerializer, FamilyMembershipSerializer
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import user_passes_test ,login_required
from users.models import User
from calendars.models import Calendar, Event ,PlannerAssignment,Attendee
from django.contrib import messages
from django.contrib.auth import get_user_model
from families.models import FamilyMembership
from .forms import PlannerAssignmentForm
from planner.models import PlannerResponse
from .forms import MemberProfileForm
from child.models import Photo

from django.db.models import Q




class FamilyViewSet(viewsets.ModelViewSet):
    queryset = Family.objects.all()
    serializer_class = FamilySerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # Automatically set the creator as the logged-in user
        serializer.save(created_by=self.request.user)


class FamilyMembershipViewSet(viewsets.ModelViewSet):
    queryset = FamilyMembership.objects.all()
    serializer_class = FamilyMembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Allow users to see only their family memberships
        return FamilyMembership.objects.filter(user=self.request.user)




def families_page(request):
    return render(request, "families_list.html")

def memberships_page(request):
    return render(request, "memberships.html")

def is_admin(user):
    return user.is_authenticated and user.role == "admin"
@property
def role_in_family(self):
    return self.role
from django.core.paginator import Paginator

def manage_families(request):
    # Fetch search query if any
    search_query = request.GET.get("q", "")

    # Fetch all memberships excluding planners
    memberships_list = (
        FamilyMembership.objects
        .select_related('user', 'family')
        .exclude(role='planner')
        .order_by('id')
    )

    # Apply search filter if query exists
    if search_query:
        memberships_list = memberships_list.filter(
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query)
        )

    # Apply pagination (10 per page)
    paginator = Paginator(memberships_list, 10)
    page_number = request.GET.get('page')
    memberships = paginator.get_page(page_number)

    # Send to template
    return render(request, "families.html", {
        "memberships": memberships,
        "search_query": search_query  # pass the search term to template
    })



User = get_user_model()

@login_required
def family_dashboard(request):
    # Get the current user's family membership
    if request.user.role == "child":
        return redirect("child_dashboard")
    membership = FamilyMembership.objects.filter(user=request.user).select_related("family").first()
    if not membership:
        return redirect("create_or_join_family")

    family = membership.family

    # Fetch calendars and events for this family
    calendars = Calendar.objects.filter(family=family)
    events = (
        Event.objects.filter(calendar__family=family)
        .select_related("calendar", "created_by")
        .order_by("-starts_at") 
    )

    # ✅ Fetch planners by user role, not by role_in_family
    planners_memberships = (
        FamilyMembership.objects.filter(family=family, user__role="planner")
        .select_related("user")
    )
    planners = [m.user for m in planners_memberships]
    photos_preview = Photo.objects.filter(family=family).order_by('-uploaded_at')[:4]

    # ✅ Fetch children by user.role = "child"
    approved_children = (
        FamilyMembership.objects.filter(
            family=family,
            user__role="child",
            is_approved=True,
            is_blocked=False
        )
        .select_related("user")
    )

    pending_children = (
        FamilyMembership.objects.filter(
            family=family,
            user__role="child",
            is_approved=False,
            is_blocked=False
        )
        .select_related("user")
    )

    blocked_children = (
        FamilyMembership.objects.filter(
            family=family,
            user__role="child",
            is_blocked=True
        )
        .select_related("user")
    )

    # Attach planner responses to events (if any)
    for event in events:
        event.planner_responses = PlannerResponse.objects.filter(event=event)

    
    # ✅ Build context
    context = {
        "family": family,
        "user_role": request.user.role,  # use User.role instead of membership.role
        "calendars": calendars,
        "events": events,
        "approved_children": approved_children,
        "pending_children": pending_children,
        "blocked_children": blocked_children,
        "planners": planners,
        'photos_preview': photos_preview,
       
    }

    return render(request, "family_dashboard.html", context)

@login_required
def add_member(request, family_id):
    family = get_object_or_404(Family, id=family_id)

    if request.method == "POST":
        username = request.POST.get("username")
        role = request.POST.get("role")  # 👈 parent / child / planner

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, f"User '{username}' does not exist.")
            return redirect("family-dashboard")

        # Prevent duplicate membership
        membership, created = FamilyMembership.objects.get_or_create(
            user=user,
            family=family,
            defaults={"role": role}
        )

        if not created:
            messages.warning(request, f"{user.username} is already in this family.")
        else:
            messages.success(request, f"{user.username} added as {role}!")

    return redirect("family-dashboard")



# ✅ APPROVE CHILD
@login_required
def approve_child(request, family_id, child_id):
    family = get_object_or_404(Family, id=family_id)

    # Only a parent (family creator or member) can approve
    parent_membership = FamilyMembership.objects.filter(family=family, user=request.user).first()
    if not parent_membership:
        messages.error(request, "You are not authorized to approve members in this family.")
        return redirect("family-dashboard")

    # Get child membership record
    membership = FamilyMembership.objects.filter(family=family, user_id=child_id).first()

    if not membership:
        messages.error(request, "Child not found in this family.")
        return redirect("family-dashboard")

    if request.method == 'POST':
        membership.is_approved = True
        membership.is_blocked = False
        membership.save()
        messages.success(request, "Child approved successfully.")
        return redirect("family-dashboard")

    return render(request, "confirm_approve.html", {"child": membership.user, "family": family})


# ✅ BLOCK CHILD
@login_required
def block_child(request, family_id, child_id):
    family = get_object_or_404(Family, id=family_id, created_by=request.user)

    membership = get_object_or_404(FamilyMembership, family=family, user_id=child_id)

    membership.is_blocked = True
    membership.is_approved = False
    membership.save()

    messages.warning(request, "Child has been blocked.")
    return redirect("family-dashboard")


# ✅ ADD CHILD (by username)

@login_required
def add_child(request):
    """Parent adds existing child user to their family."""
    # Get the logged-in user's family membership
    membership = FamilyMembership.objects.filter(user=request.user).first()
    if not membership:
        messages.error(request, "You do not have a family yet.")
        return redirect("family-dashboard")

    family = membership.family

    if request.method == "POST":
        username = request.POST.get("username")
        child_user = User.objects.filter(username=username, role='child').first()

        if not child_user:
            messages.error(request, "No child user found with that username.")
            return redirect("family-dashboard")

        if child_user == request.user:
            messages.error(request, "You cannot add yourself as a child.")
            return redirect("family-dashboard")

        membership, created = FamilyMembership.objects.get_or_create(
            family=family,
            user=child_user,
        )

        if not created:
            messages.info(request, f"{child_user.username} is already part of this family.")
        else:
            messages.success(request, f"{child_user.username} added as a child (pending approval).")

        return redirect("family-dashboard")

    return render(request, "add_child.html", {"family": family})

# ✅ REMOVE CHILD
@login_required
def remove_child(request, family_id, child_id):
    """Remove a child from the family."""
    family = get_object_or_404(Family, id=family_id, created_by=request.user)

    membership = get_object_or_404(FamilyMembership, family=family, user_id=child_id)
    membership.delete()

    messages.success(request, "Child removed from the family.")
    return redirect("family-dashboard")




def approve_member(request, member_id):
    member = get_object_or_404(User, id=member_id, role='member')
    if request.method == "POST":
        member.is_active = True
        member.save()
        messages.success(request, f"Member {member.username} approved successfully.")
        return redirect('manage_families')
    return render(request, "approve_member.html", {"member": member})

# Delete family member
def delete_member(request, member_id):

    member = get_object_or_404(User, id=member_id, role__in=['member', 'parent', 'child'])
    if request.method == "POST":
        member.delete()
        messages.success(request, f"Member {member.username} deleted successfully.")
        return redirect('manage_families')
    return render(request, "delete_member.html", {"member": member})




@login_required
def assign_schedule(request):
    # Find user's family
    membership = FamilyMembership.objects.filter(user=request.user).first()
    if not membership or not membership.family:
        return redirect("family-dashboard")  # Not in a family

    family = membership.family

    if request.method == "POST":
        form = PlannerAssignmentForm(request.POST, family=family)
        if form.is_valid():
            form.save()
            return redirect("family-dashboard")
    else:
        form = PlannerAssignmentForm(family=family)

    assignments = PlannerAssignment.objects.filter(event__calendar__family=family)

    return render(request, "assign_schedule.html", {
        "form": form,
        "assignments": assignments,
    })



@login_required
def assign_to_planner(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Make sure the user is part of the family
    membership = FamilyMembership.objects.filter(user=request.user).first()
    if not membership or event.calendar.family != membership.family:
        return redirect("family-dashboard")  # security check

    if request.method == "POST":
        planner_id = request.POST.get("planner")

        print("Planner ID from form:", planner_id)
        print("Available planners:", list(User.objects.filter(
          family_membership__family=membership.family,
          family_membership__role="planner"
           ).values("id","username")))

        # Make sure the selected planner is actually in this family
        planner = get_object_or_404(
            User,
            id=planner_id,
            family_membership__family=membership.family,
              # ✅belongs to same family
            family_membership__role="planner",  # ✅ role check
        )

        # Avoid duplicate assignments
        PlannerAssignment.objects.get_or_create(planner=planner, event=event)

    return redirect("family-dashboard")


# users/views.py


@login_required
def member_edit_profile(request):
    user = request.user

    if user.role != "member":
        messages.error(request, "Only family members can access this page.")
        return redirect("home")  # or another safe page

    if request.method == "POST":
        form = MemberProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("family-dashboard")
    else:
        form = MemberProfileForm(instance=user)

    return render(request, "family_edit_profile.html", {"form": form})

@login_required
def manage_children(request):

    membership = FamilyMembership.objects.filter(user=request.user).first()

    if not membership:
        # No family found for this user
        return redirect('some_error_page')  # Or render a template with a message

    # Now we have the family object
    family = membership.family
    

    #family = get_object_or_404(Family, id=family_id, created_by=request.user)
    children = FamilyMembership.objects.filter(family=family, user__role='child').select_related("user")

    return render(request, "manage_child.html", {
        "family": family,
        "children": children
    })

@login_required
def see_attendees(request, event_id):
    """View RSVP status of children for a given event"""
    event = get_object_or_404(Event, id=event_id)
    
    # Only parents or planners should access this page
    if request.user.role not in ["member", "planner"]:
        messages.error(request, "Access denied.")
        return redirect("home")

    # Fetch all children in the event's family
    children = User.objects.filter(
        family_membership__family=event.calendar.family,
        role="child"
    ).distinct()

    # Fetch RSVP/Attendee info for each child
    attendees = Attendee.objects.filter(event=event, user__in=children)

    # Create a dictionary for fast lookup
    attendee_dict = {a.user.id: a for a in attendees}

    # ✅ Added code: attach RSVP info to each child (without changing existing logic)
    for child in children:
        attendee = attendee_dict.get(child.id)
        child.rsvp_status = attendee.rsvp_status if attendee else "pending"
        child.comment = getattr(attendee, "comment", None)

    context = {
        "event": event,
        "children": children,
        "attendee_dict": attendee_dict,  # keep your existing dict
    }
    return render(request, "attendees.html", context)
