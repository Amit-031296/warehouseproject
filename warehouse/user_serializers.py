from django.contrib.auth.models import Group, User
from rest_framework import serializers
from .permissions import get_user_role

VALID_ROLES = ("admin", "technician", "auditor")


class UserManagementSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=VALID_ROLES)
    password = serializers.CharField(write_only=True, required=False, min_length=4)

    class Meta:
        model = User
        fields = ["id", "username", "password", "role", "is_active","is_staff"]

    def to_representation(self, instance):
        return {
            "id": instance.id,
            "username": instance.username,
            "role": get_user_role(instance),
            "is_active": instance.is_active,
            "is_staff": instance.is_staff,
        }

    def validate(self, attrs):
        # Require password when creating a new user
        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "Password is required for new users."})
        return attrs

    def _apply_role(self, user: User, role: str):
        for r in VALID_ROLES:
            Group.objects.get_or_create(name=r)
        group = Group.objects.get(name=role)
        user.groups.set([group])
        # user.is_staff = role == "admin"
        user.is_superuser = role == "admin"
        user.save()

    def create(self, validated_data):
        role = validated_data.pop("role")
        password = validated_data.pop("password")
        user = User.objects.create_user(
            username=validated_data["username"].strip(),
            password=password,
            is_active=validated_data.get("is_active", True),
            is_staff=validated_data.get("is_staff", True),
        )
        self._apply_role(user, role)
        return user

    def update(self, instance, validated_data):
        role = validated_data.pop("role", None)
        password = validated_data.pop("password", None)

        if "username" in validated_data:
            instance.username = validated_data["username"].strip()
        if "is_active" in validated_data:
            instance.is_active = validated_data["is_active"]
        if "is_staff" in validated_data:
            instance.is_staff = validated_data["is_staff"]
        if password:
            instance.set_password(password)
        instance.save()

        if role:
            self._apply_role(instance, role)
        return instance
