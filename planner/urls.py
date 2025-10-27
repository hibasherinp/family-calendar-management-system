
from django.urls import path
from . import views

urlpatterns = [
    path("planner-dashboard/", views.planner_dashboard, name="planner_dashboard"),
    path("tasks/", views.manage_tasks, name="manage_tasks"),
    path("tasks/add/", views.add_task, name="add_task"),
    path("tasks/<int:task_id>/complete/", views.complete_task, name="complete_task"),
    path("notes/", views.manage_notes, name="manage_notes"),
    path("notes/add/", views.add_note, name="add_note"),
    path("schedules/", views.manage_schedules, name="manage_schedules"),
    path("planner/schedules/<int:event_id>/view/", views.view_schedule, name="view_schedule"),
    path("planner/schedules/<int:event_id>/quotation/", views.schedule_quotation, name="schedule_quotation"),
    path("planner-dashboard/edit-profile/", views.planner_edit_profile, name="planner_edit_profile"),
    path('schedules/<int:assignment_id>/update/', views.update_schedule_status, name='update_schedule_status'),
    
]


