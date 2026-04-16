from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import User, TenantProfile, LandlordProfile, House, Booking, BookingStatus
from .decorators import admin_required


@admin_required
def admin_dashboard(request):
    tenants = TenantProfile.objects.select_related(
        'user').prefetch_related('bookings')
    landlords = LandlordProfile.objects.select_related(
        'user').prefetch_related('houses')
    all_houses = House.objects.select_related(
        'house_type', 'location', 'landlord__user').prefetch_related('images')
    all_bookings = Booking.objects.select_related(
        'tenant__user', 'house__landlord__user', 'status'
    ).order_by('-booking_date')

    pending_status = BookingStatus.objects.filter(name='pending').first()
    confirmed_status = BookingStatus.objects.filter(name='confirmed').first()

    context = {
        'total_users':       User.objects.count(),
        'total_tenants':     tenants.count(),
        'total_landlords':   landlords.count(),
        'total_houses':      all_houses.count(),
        'total_bookings':    all_bookings.count(),
        'available_houses':  all_houses.filter(status='available').count(),
        'pending_bookings':  all_bookings.filter(status=pending_status).count() if pending_status else 0,
        'confirmed_bookings': all_bookings.filter(status=confirmed_status).count() if confirmed_status else 0,
        'tenants':           tenants,
        'landlords':         landlords,
        'all_houses':        all_houses,
        'all_bookings':      all_bookings,
        'recent_users':      User.objects.order_by('-date_joined')[:6],
        'recent_bookings':   all_bookings[:6],
    }
    return render(request, 'core/admin_dashboard.html', context)


@admin_required
def admin_toggle_user(request, pk):
    if request.method == 'POST':
        user = get_object_or_404(User, pk=pk)
        user.is_active = not user.is_active
        user.save()
        state = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'User "{user.username}" has been {state}.')
    return redirect('admin_dashboard')


@admin_required
def admin_verify_landlord(request, pk):
    if request.method == 'POST':
        landlord = get_object_or_404(LandlordProfile, pk=pk)
        landlord.verified = True
        landlord.save()
        messages.success(
            request, f'"{landlord.user.get_full_name()}" is now a verified landlord.')
    return redirect('admin_dashboard')


@admin_required
def admin_delete_house(request, pk):
    if request.method == 'POST':
        house = get_object_or_404(House, pk=pk)
        title = house.title
        house.delete()
        messages.success(request, f'Listing "{title}" has been removed.')
    return redirect('admin_dashboard')
