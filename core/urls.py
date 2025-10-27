"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from calendars.views import (
    CalendarViewSet, EventViewSet, AttendeeViewSet,
    PlannerAssignmentViewSet, PlannerEventViewSet, ReminderViewSet
)
from users.views import UserViewSet
from families.views import FamilyViewSet, FamilyMembershipViewSet
#from family_calender.users.admin_views import AdminUserViewSet

from calendars.admin_view import AdminCalendarViewSet, AdminEventViewSet
from users import views as user_views
from families import views as family_views
from users.admin_views import admin_dashboard
from families.admin_views import AdminFamilyViewSet
from django.conf.urls.static import static
from django.conf import settings





# DRF router for API endpoints
router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'families', FamilyViewSet)
router.register(r'family-memberships', FamilyMembershipViewSet)
router.register(r'calendars', CalendarViewSet)
router.register(r'events', EventViewSet)
router.register(r'attendees', AttendeeViewSet)
router.register(r'planner-assignments', PlannerAssignmentViewSet)
router.register(r'reminders', ReminderViewSet)
#router.register(r'admin/users', AdminUserViewSet, basename="admin-users")
router.register(r'admin/families', AdminFamilyViewSet, basename="admin-families")
router.register(r'admin/calendars', AdminCalendarViewSet, basename="admin-calendars")
router.register(r'admin/events', AdminEventViewSet, basename="admin-events")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),  # All API endpoints under /api/
    path('calendars/', include('calendars.urls')),  # Template views
    path('', include('users.urls')),
    path('admin-dashboard/',admin_dashboard, name='admin_dashboard'),
    path('',include('families.urls')),
    path("planner/", include("planner.urls")),
    path('child/', include('child.urls')),
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

