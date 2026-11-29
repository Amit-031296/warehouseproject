# warehouse/urls.py
from rest_framework.routers import DefaultRouter
from .views import WarehouseViewSet
from .user_views import AdminUserViewSet

router = DefaultRouter()
router.register(r"", WarehouseViewSet, basename="warehouse")
router.register(r"users", AdminUserViewSet, basename="admin-users")

urlpatterns = router.urls
