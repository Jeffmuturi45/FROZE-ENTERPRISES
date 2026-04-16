from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import (House, HouseType, HouseImage, Location,
                     LandlordProfile, Booking, BookingStatus)
from .decorators import landlord_required


def get_landlord_or_404(user):
    return get_object_or_404(LandlordProfile, user=user)


@landlord_required
def landlord_dashboard(request):
    landlord = get_landlord_or_404(request.user)
    houses = House.objects.filter(
        landlord=landlord).prefetch_related('images', 'bookings')

    all_bookings = Booking.objects.filter(house__landlord=landlord).select_related(
        'tenant__user', 'house', 'status').order_by('-booking_date')
    recent_bookings = all_bookings[:5]

    pending_status = BookingStatus.objects.filter(name='pending').first()
    pending_count = all_bookings.filter(
        status=pending_status).count() if pending_status else 0
    available_count = houses.filter(status='available').count()
    booked_count = houses.filter(status='booked').count()

    from .forms import HouseForm
    add_form = HouseForm()
    house_types = HouseType.objects.all()

    context = {
        'houses':          houses,
        'all_bookings':    all_bookings,
        'recent_bookings': recent_bookings,
        'pending_count':   pending_count,
        'available_count': available_count,
        'booked_count':    booked_count,
        'add_form':        add_form,
        'house_types':     house_types,
        'active_section':  request.GET.get('section', 'overview'),
    }
    return render(request, 'core/landlord_dashboard.html', context)


@landlord_required
def house_add(request):
    landlord = get_landlord_or_404(request.user)
    if request.method == 'POST':
        county = request.POST.get('county', '').strip()
        town = request.POST.get('town', '').strip()
        area = request.POST.get('area', '').strip()
        location, _ = Location.objects.get_or_create(
            county=county, town=town, area=area)
        house_type = get_object_or_404(
            HouseType, pk=request.POST.get('house_type'))

        house = House.objects.create(
            landlord=landlord,
            house_type=house_type,
            location=location,
            title=request.POST.get('title', '').strip(),
            description=request.POST.get('description', '').strip(),
            rent_price=request.POST.get('rent_price', 0),
            bedrooms=request.POST.get('bedrooms', 1),
            bathrooms=request.POST.get('bathrooms', 1),
            is_furnished=request.POST.get('is_furnished') == 'True',
            status=request.POST.get('status', 'available'),
        )
        for i, img in enumerate(request.FILES.getlist('images')[:8]):
            HouseImage.objects.create(
                house=house, image=img, is_cover=(i == 0))

        messages.success(request, f'"{house.title}" has been published!')
        return redirect('landlord_dashboard')
    return redirect('landlord_dashboard')


@landlord_required
def house_edit(request, pk):
    landlord = get_landlord_or_404(request.user)
    house = get_object_or_404(House, pk=pk, landlord=landlord)

    if request.method == 'POST':
        county = request.POST.get('county', '').strip()
        town = request.POST.get('town', '').strip()
        area = request.POST.get('area', '').strip()
        location, _ = Location.objects.get_or_create(
            county=county, town=town, area=area)
        house_type = get_object_or_404(
            HouseType, pk=request.POST.get('house_type'))

        house.title = request.POST.get('title', '').strip()
        house.description = request.POST.get('description', '').strip()
        house.rent_price = request.POST.get('rent_price', house.rent_price)
        house.bedrooms = request.POST.get('bedrooms', house.bedrooms)
        house.bathrooms = request.POST.get('bathrooms', house.bathrooms)
        house.is_furnished = request.POST.get('is_furnished') == 'True'
        house.status = request.POST.get('status', house.status)
        house.house_type = house_type
        house.location = location
        house.save()

        existing = house.images.count()
        for i, img in enumerate(request.FILES.getlist('images')[: max(0, 8 - existing)]):
            HouseImage.objects.create(
                house=house, image=img, is_cover=(existing == 0 and i == 0))

        messages.success(request, f'"{house.title}" updated!')
        return redirect('landlord_dashboard')

    from .forms import HouseForm
    form = HouseForm(instance=house)
    house_types = HouseType.objects.all()
    return render(request, 'core/house_edit.html', {'form': form, 'house': house, 'house_types': house_types})


@landlord_required
def house_delete(request, pk):
    landlord = get_landlord_or_404(request.user)
    house = get_object_or_404(House, pk=pk, landlord=landlord)
    if request.method == 'POST':
        title = house.title
        house.delete()
        messages.success(request, f'"{title}" deleted.')
    return redirect('landlord_dashboard')


@landlord_required
def house_toggle_status(request, pk):
    landlord = get_landlord_or_404(request.user)
    house = get_object_or_404(House, pk=pk, landlord=landlord)
    if request.method == 'POST' and house.status != 'booked':
        house.status = 'unavailable' if house.status == 'available' else 'available'
        house.save()
        messages.success(
            request, f'"{house.title}" is now {house.get_status_display()}.')
    return redirect('landlord_dashboard')


@landlord_required
def image_delete(request, pk):
    image = get_object_or_404(
        HouseImage, pk=pk, house__landlord__user=request.user)
    if request.method == 'POST':
        image.delete()
        return JsonResponse({'ok': True})
    return JsonResponse({'ok': False}, status=405)


@landlord_required
def booking_action(request, pk, action):
    landlord = get_landlord_or_404(request.user)
    booking = get_object_or_404(Booking, pk=pk, house__landlord=landlord)
    if request.method == 'POST':
        status_name = 'confirmed' if action == 'confirm' else 'cancelled'
        status, _ = BookingStatus.objects.get_or_create(name=status_name)
        booking.status = status
        booking.save()
        if action == 'confirm':
            booking.house.status = 'booked'
            booking.house.save()
        elif action == 'cancel':
            booking.house.status = 'available'
            booking.house.save()
        messages.success(request, f'Booking #{booking.id} {status_name}.')
    return redirect('landlord_dashboard')


@landlord_required
def landlord_profile_update(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        user.email = request.POST.get('email', '').strip()
        user.phone_number = request.POST.get('phone_number', '').strip()
        user.save()
        profile = get_object_or_404(LandlordProfile, user=user)
        profile.business_name = request.POST.get('business_name', '').strip()
        profile.save()
        messages.success(request, 'Profile updated!')
    return redirect('landlord_dashboard')
