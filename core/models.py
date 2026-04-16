# core/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Extended user — role determined by profile existence"""
    ROLE_CHOICES = [
        ('tenant', 'Tenant'),
        ('landlord', 'Landlord'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default='tenant')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"

    @property
    def is_tenant(self):
        return self.role == 'tenant'

    @property
    def is_landlord(self):
        return self.role == 'landlord'


class TenantProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='tenant_profile')
    preferred_location = models.CharField(max_length=255, blank=True)
    national_id = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Tenant: {self.user.get_full_name()}"


class LandlordProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='landlord_profile')
    business_name = models.CharField(max_length=255, blank=True)
    national_id = models.CharField(max_length=20, blank=True)
    verified = models.BooleanField(default=False)

    def __str__(self):
        return f"Landlord: {self.user.get_full_name()}"


class HouseType(models.Model):
    name = models.CharField(max_length=100)  # e.g. Bedsitter, 1BR, 2BR, Studio

    def __str__(self):
        return self.name


class Location(models.Model):
    county = models.CharField(max_length=100)
    town = models.CharField(max_length=100)
    area = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = ('county', 'town', 'area')

    def __str__(self):
        return f"{self.area}, {self.town}, {self.county}" if self.area else f"{self.town}, {self.county}"


class House(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('booked', 'Booked'),
        ('unavailable', 'Unavailable'),
    ]
    landlord = models.ForeignKey(
        LandlordProfile, on_delete=models.CASCADE, related_name='houses')
    house_type = models.ForeignKey(
        HouseType, on_delete=models.SET_NULL, null=True)
    location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    rent_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='available')
    bedrooms = models.PositiveIntegerField(default=1)
    bathrooms = models.PositiveIntegerField(default=1)
    is_furnished = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} — {self.location}"

    @property
    def cover_image(self):
        return self.images.filter(is_cover=True).first() or self.images.first()


class HouseImage(models.Model):
    house = models.ForeignKey(
        House, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='houses/')
    is_cover = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.house.title}"


class BookingStatus(models.Model):
    # pending, confirmed, cancelled, completed
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Booking(models.Model):
    tenant = models.ForeignKey(
        TenantProfile, on_delete=models.CASCADE, related_name='bookings')
    house = models.ForeignKey(
        House, on_delete=models.CASCADE, related_name='bookings')
    status = models.ForeignKey(
        BookingStatus, on_delete=models.SET_NULL, null=True)
    booking_date = models.DateTimeField(auto_now_add=True)
    move_in_date = models.DateField()
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-booking_date']

    def __str__(self):
        return f"Booking #{self.id} — {self.tenant} → {self.house}"
