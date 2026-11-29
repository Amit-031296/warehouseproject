from django.db import models

class StorageSlot(models.Model):
    COLS = ("A", "B", "C", "D", "E")
    ROWS = (1, 2, 3, 4, 5)
    TRANSFER_POINT = "A1"

    location = models.CharField(max_length=2, unique=True)  # e.g., "A2", "E5"
    col = models.CharField(max_length=1)
    row = models.PositiveSmallIntegerField()

    # Nullable pallet fields (None = empty slot)
    pallet_id = models.CharField(max_length=32, unique=True, null=True, blank=True)
    sku = models.CharField(max_length=64, null=True, blank=True)
    description = models.CharField(max_length=255, null=True, blank=True)
    units = models.PositiveIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["row", "col"]

    @property
    def is_occupied(self) -> bool:
        return self.pallet_id is not None

    @property
    def distance_from_a1(self) -> int:
        return self.COLS.index(self.col) + (self.row - 1)

    def clear(self) -> dict:
        """Captures pallet data before returning it to A1 and clearing the slot."""
        pallet_data = {
            "pallet_id": self.pallet_id,
            "sku": self.sku,
            "description": self.description,
            "units": self.units,
        }
        self.pallet_id = None
        self.sku = None
        self.description = None
        self.units = None
        self.save()
        return pallet_data

