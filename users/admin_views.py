# users/admin_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth import get_user_model
from core.permissions import IsAdminUserRole
from .serializers import UserSerializer
from django.contrib.auth.decorators import user_passes_test,login_required
from django.shortcuts import render,get_object_or_404,redirect
from django.contrib import messages
from .views import CustomUserCreationForm
from calendars.models import Calendar
from django.db.models import Q
from users.models import User

User = get_user_model()

class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUserRole]

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response({"status": f"{user.username} deactivated"})

    @action(detail=True, methods=["post"])
    def assign_role(self, request, pk=None):
        user = self.get_object()
        role = request.data.get("role")
        if role not in ["admin", "member", "planner","child"]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        user.role = role
        user.save()
        return Response({"status": f"Role updated to {role}"})


def is_admin(user):
    return user.is_authenticated and user.role == "admin"

@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, "dashboard.html")


@login_required
def manage_planner(request):
    search_query = request.GET.get("q", "")  # get search term
    planners = User.objects.filter(role="planner")

    if search_query:
        planners = planners.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)  |
            Q(full_name__icontains=search_query)
        )

    return render(request, "manage_planners.html", {"planners": planners, "search_query": search_query})


@user_passes_test(is_admin)
def approve_planner(request, planner_id):
    planner = get_object_or_404(User, id=planner_id, role="planner")
    if request.method == "POST":
        planner.is_active = True   # ✅ Approve planner
        planner.save()
        messages.success(request, f"Planner {planner.username} approved successfully.")
        return redirect("manage_planner")
    return render(request, "approve_planner.html", {"planner": planner})

@user_passes_test(is_admin)
def delete_planner(request, planner_id):
    planner = get_object_or_404(User, id=planner_id, role="planner")
    if request.method == "POST":
        planner.delete()
        messages.success(request, f"Planner {planner.username} deleted successfully.")
        return redirect("manage_planner")
    return render(request, "delete_planner.html", {"planner": planner})

 
@login_required
@user_passes_test(is_admin)
def manage_events(request):
    return render(request, "events.html")

def deactivate_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_active:
        user.is_active = False
        messages.success(request, f'{user.username} has been deactivated.')
    else:
        user.is_active = True
        messages.success(request, f'{user.username} has been reactivated.')
    user.save()
    return redirect('manage_users')

# Assign role to a user
def assign_role(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        role = request.POST.get('role')
        # assuming you have a custom 'role' field in user model
        user.role = role
        user.save()
        messages.success(request, f'{user.username} role updated to {role}.')
        return redirect('manage_users')
    return render(request, 'assign_role.html', {'user': user})