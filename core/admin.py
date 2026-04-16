# core/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (User, TenantProfile, LandlordProfile,
                     HouseType, Location, House, HouseImage,
                     BookingStatus, Booking)

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    model = User

    # Fields shown when editing a user
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone_number'),
        }),
    )

    # Fields shown when creating a user
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone_number'),
        }),
    )

    list_display = ('username', 'email', 'role', 'is_staff')


admin.site.register(TenantProfile)
admin.site.register(LandlordProfile)
admin.site.register(HouseType)
admin.site.register(Location)
admin.site.register(House)
admin.site.register(HouseImage)
admin.site.register(BookingStatus)
admin.site.register(Booking)

admin.site.site_header = "FROZE PROPERTIES ADMIN"
admin.site.site_title = "FROZE PROPERTIES"
admin.site.index_title = "Welcome to FROZE-PROPERTIES Dashboard"
