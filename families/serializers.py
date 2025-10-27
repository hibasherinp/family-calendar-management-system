from rest_framework import serializers   # type: ignore
from .models import Family, FamilyMembership

class FamilySerializer(serializers.ModelSerializer):
    class Meta:
        model = Family
        fields = ['id', 'name', 'created_by', 'created_at']

class FamilyMembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = FamilyMembership
        fields = ['id', 'family', 'user', 'role_in_family', 'joined_at']
