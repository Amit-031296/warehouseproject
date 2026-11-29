from django.contrib import admin
from .models import StorageSlot
# Register your models here.

class StorageSlotAdmin(admin.ModelAdmin):
    list_display = ("location", "col", "row", "pallet_id","sku", "description", "units")

admin.site.register(StorageSlot, StorageSlotAdmin)
