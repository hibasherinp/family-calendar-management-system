from django.contrib import admin
from .models import Task, Note, PlannerResponse


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'planner', 'due_date', 'is_completed', 'created_at')
    list_filter = ('is_completed', 'due_date', 'created_at')
    search_fields = ('title', 'planner__username')
    ordering = ('-created_at',)


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'planner', 'created_at')
    search_fields = ('planner__username', 'content')
    ordering = ('-created_at',)


@admin.register(PlannerResponse)
class PlannerResponseAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'event',
        'planner',
        'is_available',
        'quotation_amount',
        'created_at',
        'updated_at',
    )
    list_filter = ('is_available', 'created_at')
    search_fields = ('event__title', 'planner__username', 'message')
    ordering = ('-created_at',)

