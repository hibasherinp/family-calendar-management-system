from django.contrib import admin
from .models import Family, FamilyMembership


@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_by', 'approved', 'created_at')
    list_filter = ('approved', 'created_at')
    search_fields = ('name', 'created_by__username')
    ordering = ('-created_at',)


@admin.register(FamilyMembership)
class FamilyMembershipAdmin(admin.ModelAdmin):
    list_display = ('id', 'family', 'user', 'role_in_family', 'joined_at')
    list_filter = ('role', 'joined_at')  # must use actual fields
    search_fields = ('user__username', 'family__name')
    ordering = ('-joined_at',)

