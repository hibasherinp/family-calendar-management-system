from django.urls import path
from . import views

urlpatterns = [
    path("child/child-dashboard/", views.child_dashboard, name="child_dashboard"),
    path("event/<int:event_id>/respond/", views.child_respond_event, name="child_respond_event"),
    path('event/<int:event_id>/view/', views.child_view_event, name='child_view_event'),
    path('event/<int:event_id>/set-reminder/', views.set_reminder, name='set_reminder'),
    path("edit-child/<int:child_id>/", views.edit_child, name="edit_child"),
    path('family-gallery/<int:family_id>/', views.family_gallery, name='family_gallery'),
    path('family-gallery/delete/<int:photo_id>/', views.delete_photo, name='delete_photo'),


]
