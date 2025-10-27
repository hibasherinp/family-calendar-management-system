from rest_framework import serializers
from .models import Family, FamilyMembership

class FamilySerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)  # shows username

    class Meta:
        model = Family
        fields = ['id', 'name', 'created_by', 'created_at']


class FamilyMembershipSerializer(serializers.ModelSerializer):
    family = serializers.StringRelatedField(read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = FamilyMembership
        fields = ['id', 'family', 'user', 'role_in_family', 'joined_at']
