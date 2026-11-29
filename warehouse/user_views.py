from django.contrib.auth.models import User
from rest_framework import status, viewsets
from rest_framework.response import Response
from .permissions import IsAdminRole
from .user_serializers import UserManagementSerializer


class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserManagementSerializer
    permission_classes = [IsAdminRole]

    def destroy(self, request, *args, **kwargs):
        target = self.get_object()
        if target.id == request.user.id:
            return Response(
                {"detail": "You cannot delete your own currently logged-in account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)
