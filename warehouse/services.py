# warehouse/services.py
from django.db import transaction
from .models import StorageSlot

SYNTHETIC_STOCK = [
    ("A2", "PLT01", "SKU-1001", "Industrial Fasteners", 120),
    ("B1", "PLT02", "SKU-1042", "Packaging Film Rolls", 45),
    ("B3", "PLT03", "SKU-2010", "Hydraulic Valves", 30),
    ("C2", "PLT04", "SKU-3055", "Servo Motors", 18),
    ("D4", "PLT05", "SKU-4100", "Aluminum Extrusions", 60),
    ("E5", "PLT06", "SKU-5008", "Control Panels", 12),
]

@transaction.atomic
def seed_synthetic_data():
    StorageSlot.objects.all().delete()
    slots = [
        StorageSlot(location=f"{col}{row}", col=col, row=row)
        for col in StorageSlot.COLS
        for row in StorageSlot.ROWS
        if f"{col}{row}" != StorageSlot.TRANSFER_POINT
    ]
    StorageSlot.objects.bulk_create(slots)

    for loc, pid, sku, desc, units in SYNTHETIC_STOCK:
        StorageSlot.objects.filter(location=loc).update(
            pallet_id=pid, sku=sku, description=desc, units=units
        )
