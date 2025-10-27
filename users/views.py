from rest_framework import viewsets    # type: ignore
from families.models import Family, FamilyMembership 
from .serializers import UserSerializer
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test,login_required
User = get_user_model()
from .forms import AdminProfileForm
from child.models import Photo



class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2", "role")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data["role"]  # ✅ Save role
        if commit:
            user.save()
        return user



from datetime import datetime

def home(request):
    return render(request, "home.html", {"year": datetime.now().year})



def register_user(request, role):
    parents = User.objects.filter(role='member') 

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        member_type = request.POST.get("member_type")
        parent_id = request.POST.get("parent_id")

        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True  
            user.role = role
            user.save()
            messages.success(request, "✅ Registered Successfully!")

            # Member logic
            if role == "member":
                user.is_active = False 
                user.save() # require admin approval
                if member_type == "parent":
                  
                    family = Family.objects.create(
                        name=f"{user.username}'s Family",
                        created_by=user
                    )
                    FamilyMembership.objects.create(
                        family=family,
                        user=user,
                        role="parent"
                    )

                elif role == "child":
   
                  parent = User.objects.filter(id=parent_id, role="member").first()
                  if parent:
                    family = Family.objects.filter(created_by=parent).first()
                    if family is None:
                        messages.error(request, "Selected parent has no family yet.")
                        return redirect("register_member")  
                    FamilyMembership.objects.create(
                    family=family,
                    user=user,
                    role="child",
                    is_approved=False  
                    )
                else:
                  messages.error(request, "Selected parent not found.")
                  return redirect("register_member")


            login(request, user)
            return redirect("home")

    else:
        form = CustomUserCreationForm()

    role_title = {
        "member": "Family Parent",
        "planner": "Event Planner",
        "admin": "Admin",
        "child":"child"
    }.get(role, "User")

    return render(
        request,
        "register_user.html",
        {"form": form, "role_title": role_title, "role": role, "parents": parents}
    )

def login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:  # ✅ Check if the account is active
                login(request, user)

                # Redirect based on role
                if user.role == "admin":
                    return redirect("admin_dashboard")
                elif user.role == "planner":
                    return redirect("planner_dashboard")
                elif user.role == "member":
                    return redirect("family-dashboard")
                elif user.role == "child":
                    return redirect("child_dashboard")
                else:
                    return redirect("home")  # fallback
            else:
                error = "Your account is not active yet. Please wait for admin approval."
        else:
            error = "Invalid username or password."

    return render(request, "login.html", {"error": error})



def logout_view(request):
    logout(request)
    return redirect("home")



def is_admin(user):
    return user.is_authenticated and user.role == "admin"

@user_passes_test(is_admin)
@login_required
def admin_dashboard(request):
    if request.user.role != "admin":
        return redirect("home")  # prevent non-admins from accessing

    family = Family.objects.first()  # get family record

    # Fetch pending (inactive) admins
    pending_admins = User.objects.filter(role="admin", is_active=False)
    photos = Photo.objects.filter(family=family).select_related("uploader").order_by("-uploaded_at")

    # ✅ include family in the context
    context = {
        "pending_admins": pending_admins,
        "family": family,
        "photos":photos,
    }

    return render(request, "dashboard.html", context)
    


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

# users/views.py

@login_required
def admin_edit_profile(request):
    user = request.user

    if user.role != "admin":
        messages.error(request, "Only admins can access this page.")
        return redirect("home")  # redirect to safe page

    if request.method == "POST":
        form = AdminProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("admin_dashboard")
    else:
        form = AdminProfileForm(instance=user)

    return render(request, "admin_edit_profile.html", {"form": form})

def pending_admins(request):
    if request.user.role != "admin":
        return redirect('home')  # Only allow current admins

    pending_admin_list = User.objects.filter(role="admin", is_active=False)
    context = {
        "pending_admins": pending_admin_list
    }
    return render(request, "pending_admins.html", context)

@login_required
def approve_admin(request, user_id):
    if request.user.role != "admin":
        return redirect('home')

    user_to_approve = get_object_or_404(User, pk=user_id, role="admin", is_active=False)
    user_to_approve.is_active = True
    user_to_approve.save()
    return redirect('pending_admins')

@login_required
def delete_admin(request, user_id):
    if request.user.role != "admin":
        return redirect('home')

    admin_user = get_object_or_404(User, pk=user_id, role="admin")
    admin_user.delete()
    messages.success(request, f"{admin_user.username} has been deleted.")
    return redirect('pending_admins')

@login_required
def block_admin(request, user_id):
    if request.user.role != "admin":
        return redirect('home')

    admin_user = get_object_or_404(User, pk=user_id, role="admin")
    admin_user.is_active = False
    admin_user.save()
    messages.success(request, f"{admin_user.username} has been blocked.")
    return redirect('pending_admins')



def families_overview(request):
    """Display all families with their members (parents + children)"""
    families = Family.objects.all().prefetch_related('user_set')
    return render(request, 'families_overview.html', {'families': families})
