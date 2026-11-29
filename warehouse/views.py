from django.shortcuts import render

# Create your views here.
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import StorageSlot
from .serializers import (
    LoadPalletSerializer,
    StorageSlotSerializer,
    UnloadPalletSerializer,
    validate_storage_location,
)
from .services import seed_synthetic_data
from .permissions import IsAdminRole, IsTechnicianOrAdmin, IsAuditorOrAbove


class WarehouseViewSet(ViewSet):
    """
    API for the 5x5 warehouse grid with transient A1 transfer point.
    """
        # 1. Specify how credentials are checked
    authentication_classes = [BasicAuthentication, SessionAuthentication]
    # 2. Require valid authentication to access the endpoints
    permission_classes = [IsAuthenticated]
    def get_permissions(self):
        if self.action in ("load", "unload"):
            return [IsTechnicianOrAdmin()]
        if self.action == "reset":
            return [IsAdminRole()]
        return [IsAuditorOrAbove()]
    # permission_classes = [AllowAny]
    def list(self, request, *args, **kwargs):
        """GET /api/warehouse/ - Full floor status and occupancy summary."""
        slots = StorageSlot.objects.all()
        print("request ->",request.data, args, kwargs)
        occupied_count = sum(1 for s in slots if s.is_occupied)
        return Response({
            "transfer_point": {"location": "A1", "status": "TRANSIENT_READY"},
            "occupancy": {"occupied": occupied_count, "total": 24},
            "slots": StorageSlotSerializer(slots, many=True).data,
        })

    @action(detail=False, methods=["get"], url_path=r"slots/(?P<location>[A-Za-z0-9]+)")
    def slot_detail(self, request, location=None):
        """GET /api/warehouse/slots/<location>/ - Inspect a specific storage location."""
        try:
            loc = validate_storage_location(location)
        except Exception as exc:
            return Response({"detail": str(exc.detail[0])}, status=status.HTTP_400_BAD_REQUEST)

        slot = StorageSlot.objects.get(location=loc)
        return Response(StorageSlotSerializer(slot).data)

    @action(detail=False, methods=["post"])
    def load(self, request):
        """POST /api/warehouse/load/ - Transfer pallet from A1 into a storage slot."""
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            target_loc = data.get("target_location")

            if target_loc:
                slot = StorageSlot.objects.select_for_update().get(location=target_loc)
                if slot.is_occupied:
                    return Response(
                        {"detail": f"Location {target_loc} is already occupied by {slot.pallet_id}."},
                        status=status.HTTP_409_CONFLICT,
                    )
            else:
                empty_slots = list(
                    StorageSlot.objects.select_for_update().filter(pallet_id__isnull=True)
                )
                if not empty_slots:
                    return Response(
                        {"detail": "Warehouse is at full capacity (24/24 slots occupied)."},
                        status=status.HTTP_409_CONFLICT,
                    )
                slot = min(empty_slots, key=lambda s: (s.distance_from_a1, s.location))

            slot.pallet_id = data["pallet_id"]
            slot.sku = data["sku"]
            slot.description = data["description"]
            slot.units = data["units"]
            slot.save()

        return Response(
            {
                "operation": "LOAD",
                "route": f"A1 -> {slot.location}",
                "slot": StorageSlotSerializer(slot).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"])
    def unload(self, request):
        """POST /api/warehouse/unload/ - Return pallet to A1 and remove from stock."""
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            qs = StorageSlot.objects.select_for_update()
            if data.get("source_location"):
                slot = qs.get(location=data["source_location"])
                if not slot.is_occupied:
                    return Response(
                        {"detail": f"Location {slot.location} is empty; nothing to unload."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
            else:
                pid = data["pallet_id"].strip().upper()
                slot = qs.filter(pallet_id=pid).first()
                if not slot:
                    return Response(
                        {"detail": f"Pallet '{pid}' not found in warehouse stock."},
                        status=status.HTTP_404_NOT_FOUND,
                    )

            source_loc = slot.location
            removed_pallet = slot.clear()

        return Response(
            {
                "operation": "UNLOAD",
                "route": f"{source_loc} -> A1 (exited stock)",
                "unloaded_pallet": removed_pallet,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"])
    def reset(self, request):
        """POST /api/warehouse/reset/ - Re-initialize 24 slots and synthetic stock."""
        seed_synthetic_data()
        return self.list(request)

