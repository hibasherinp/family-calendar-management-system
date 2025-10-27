from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('calendars/', views.calendars_list, name='calendars_list'),
    path('events/', views.events_list, name='events_list'),
    path('assignments/', views.planner_assignments_list, name='assignments_list'),
    path('attendees/', views.attendees_list, name='attendees_list'),
    path('reminders/', views.reminders_list, name='reminders_list'),
    path("manage-calendars/", views.manage_calendars, name="manage_calendars"),
    path("manage-events/", views.manage_events, name="manage_events"),
    path("manage-events-admin/", views.manage_events_admin, name="manage_events_admin"),
    path("admin_event_list", views.admin_event_list, name="admin_event_list"),
    path("create_calendar/", views.create_calendar, name="create_calendar"),
    path("family/calendars/", views.family_calendar_view, name="view-family-calendars"),
    path("delete-calendar/<int:calendar_id>/", views.delete_calendar, name="delete_calendar"),
    path("edit-calendar/<int:calendar_id>/", views.edit_calendar, name="edit_calendar"),
    path('create/', views.create_event, name='create_event'),
    path('event-list', views.events_list, name='event_list'), 
    path("events/<int:event_id>/delete/", views.delete_event, name="delete_event"),
    #path("event/<int:event_id>/reminder/", views.set_reminder, name="set_reminder"),
    path("event/<int:event_id>/", views.view_event, name="view_event"),
    path("event/<int:event_id>/edit/", views.edit_event, name="edit_event"),
    path("event/<int:event_id>/delete/", views.delete_event, name="delete_event"),
    path("event/<int:event_id>/respond/", views.respond_event, name="respond_event"),
    


]

 


