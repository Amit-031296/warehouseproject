from rest_framework import serializers
from .models import StorageSlot


def validate_storage_location(value: str) -> str:
    loc = value.strip().upper()
    if loc == StorageSlot.TRANSFER_POINT:
        raise serializers.ValidationError("A1 is a transient transfer point and cannot hold stock.")
    if not StorageSlot.objects.filter(location=loc).exists():
        raise serializers.ValidationError(f"Invalid location '{value}'. Valid storage range: A1–E5 (excluding A1).")
    return loc


class StorageSlotSerializer(serializers.ModelSerializer):
    is_occupied = serializers.BooleanField(read_only=True)
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = StorageSlot
        fields = ["location", "is_occupied", "pallet", "updated_at"]

    def get_pallet(self, obj: StorageSlot):
        if not obj.is_occupied:
            return None
        return {
            "pallet_id": obj.pallet_id,
            "sku": obj.sku,
            "description": obj.description,
            "units": obj.units,
        }


class LoadPalletSerializer(serializers.Serializer):
    pallet_id = serializers.CharField(max_length=32)
    sku = serializers.CharField(max_length=64)
    description = serializers.CharField(max_length=255, required=False, default="")
    units = serializers.IntegerField(min_value=1)
    target_location = serializers.CharField(
        max_length=2, required=False, allow_null=True, validators=[validate_storage_location]
    )

    def validate_pallet_id(self, value: str) -> str:
        pid = value.strip().upper()
        if StorageSlot.objects.filter(pallet_id=pid).exists():
            raise serializers.ValidationError(f"Pallet '{pid}' is already in warehouse stock.")
        return pid


class UnloadPalletSerializer(serializers.Serializer):
    source_location = serializers.CharField(
        max_length=2, required=False, validators=[validate_storage_location]
    )
    pallet_id = serializers.CharField(max_length=32, required=False)

    def validate(self, attrs):
        if not attrs.get("source_location") and not attrs.get("pallet_id"):
            raise serializers.ValidationError("Provide either 'source_location' or 'pallet_id'.")
        return attrs
