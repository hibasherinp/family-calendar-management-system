from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter
from .views import FamilyViewSet, FamilyMembershipViewSet
from . import admin_views


router = DefaultRouter()
router.register(r'families', FamilyViewSet, basename='family')
router.register(r'family-memberships', FamilyMembershipViewSet, basename='familymembership')

urlpatterns = [
    path("families-page/", views.families_page, name="families-page"),
    path("memberships-page/", views.memberships_page, name="memberships-page"),
    path('families/create/', views.families_page, name="family_create"),
    path("family-dashboard/", views.family_dashboard, name="family-dashboard"),
    path('family/add-child/', views.add_child, name='add_child'),
    path("family/<int:family_id>/remove-child/<int:child_id>/", views.remove_child, name="remove_child"),
    path("manage_families/", views.manage_families, name="manage_families"),
    path('approve-member/<int:member_id>/', views.approve_member, name='approve_member'),
    path('delete-member/<int:member_id>/', views.delete_member, name='delete_member'),
    path("family-dashboard/assign-schedule/", views.assign_schedule, name="assign_schedule"),
    path("family-dashboard/assign/<int:event_id>/", views.assign_to_planner, name="assign_to_planner"),
    path("family/<int:family_id>/add-member/", views.add_member, name="add_member"),
    path("family-dashboard/edit-profile/", views.member_edit_profile, name="member_edit_profile"),
    path("family/<int:family_id>/approve-child/<int:child_id>/", views.approve_child, name="approve_child"),
    path("family/<int:family_id>/block-child/<int:child_id>/", views.block_child, name="block_child"),
    path("family/<int:family_id>/remove-child/<int:child_id>/", views.remove_child, name="remove_child"),
    path("family/manage-child/", views.manage_children, name="manage_children"),
    path('event/<int:event_id>/attendees/', views.see_attendees, name='see_attendees'),


    
]

urlpatterns += router.urls

