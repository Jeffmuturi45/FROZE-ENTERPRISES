from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import House, Booking, BookingStatus, TenantProfile
from .decorators import tenant_required, login_required_hh


@login_required_hh
def tenant_dashboard(request):
    # Ensure tenant profile exists
    profile, _ = TenantProfile.objects.get_or_create(user=request.user)

    bookings = Booking.objects.filter(
        tenant=profile
    ).select_related('house__location', 'house__house_type', 'status').prefetch_related(
        'house__images'
    ).order_by('-booking_date')

    pending_status = BookingStatus.objects.filter(name='pending').first()
    confirmed_status = BookingStatus.objects.filter(name='confirmed').first()

    context = {
        'bookings':           bookings,
        'recent_bookings':    bookings[:5],
        'total_bookings':     bookings.count(),
        'pending_bookings':   bookings.filter(status=pending_status).count() if pending_status else 0,
        'confirmed_bookings': bookings.filter(status=confirmed_status).count() if confirmed_status else 0,
        'available_houses':   House.objects.filter(status='available').select_related(
            'location', 'house_type'
        ).prefetch_related('images')[:12],
    }
    return render(request, 'core/tenant_dashboard.html', context)


@login_required_hh
def tenant_book(request):
    if request.method != 'POST':
        return redirect('house_list')

    house_id = request.POST.get('house_id')
    move_in_date = request.POST.get('move_in_date')
    notes = request.POST.get('notes', '').strip()

    house = get_object_or_404(House, pk=house_id, status='available')

    # Get or create tenant profile
    profile, _ = TenantProfile.objects.get_or_create(user=request.user)

    # Prevent duplicate active booking for same house
    pending_status, _ = BookingStatus.objects.get_or_create(name='pending')
    existing = Booking.objects.filter(
        house=house,
        status__name__in=['pending', 'confirmed']
    ).exists()

    if existing:
        messages.error(request, 'This house already has an active booking.')
        return redirect('house_detail', pk=house_id)

    Booking.objects.create(
        tenant=profile,
        house=house,
        status=pending_status,
        move_in_date=move_in_date,
        notes=notes,
    )

    messages.success(
        request, f'Booking request for "{house.title}" submitted! The landlord will confirm shortly.')
    return redirect('tenant_dashboard')


@login_required_hh
def tenant_cancel_booking(request, pk):
    profile = get_object_or_404(TenantProfile, user=request.user)
    booking = get_object_or_404(Booking, pk=pk, tenant=profile)

    if request.method == 'POST':
        if booking.status and booking.status.name == 'pending':
            cancelled, _ = BookingStatus.objects.get_or_create(
                name='cancelled')
            booking.status = cancelled
            booking.save()
            # Free up the house
            booking.house.status = 'available'
            booking.house.save()
            messages.success(
                request, f'Booking #{booking.id} has been cancelled.')
        else:
            messages.error(request, 'Only pending bookings can be cancelled.')

    return redirect('tenant_dashboard')


@login_required_hh
def tenant_profile_update(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        user.email = request.POST.get('email', '').strip()
        user.phone_number = request.POST.get('phone_number', '').strip()
        user.save()

        profile, _ = TenantProfile.objects.get_or_create(user=user)
        profile.preferred_location = request.POST.get(
            'preferred_location', '').strip()
        profile.save()

        messages.success(request, 'Profile updated successfully!')
    return redirect('tenant_dashboard')
