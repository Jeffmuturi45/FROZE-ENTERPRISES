from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, LandlordProfile, TenantProfile


@receiver(post_save, sender=User)
def create_profiles(sender, instance, created, **kwargs):
    # Create landlord profile if role is landlord
    if instance.role == 'landlord':
        LandlordProfile.objects.get_or_create(user=instance)

    # Create tenant profile if role is tenant
    if instance.role == 'tenant':
        TenantProfile.objects.get_or_create(user=instance)
