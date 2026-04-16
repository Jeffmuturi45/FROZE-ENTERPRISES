from django.shortcuts import render
from django.http import JsonResponse
from .models import House, HouseType, Location, LandlordProfile, Booking


def home(request):
    """Homepage with featured listings and stats"""
    featured_houses = House.objects.filter(
        status='available'
    ).select_related('house_type', 'location', 'landlord').prefetch_related('images')[:6]

    house_types = HouseType.objects.all()

    context = {
        'featured_houses': featured_houses,
        'house_types': house_types,
        'total_houses': House.objects.count(),
        'total_landlords': LandlordProfile.objects.count(),
        'total_bookings': Booking.objects.count(),
    }
    return render(request, 'core/home.html', context)


def house_list(request):
    """Browse / search all houses"""
    houses = House.objects.select_related(
        'house_type', 'location', 'landlord'
    ).prefetch_related('images')

    # --- Filters ---
    location_q = request.GET.get('location', '').strip()
    type_q = request.GET.get('type', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    status_q = request.GET.get('status', '').strip()

    if location_q:
        houses = houses.filter(
            location__town__icontains=location_q
        ) | houses.filter(
            location__area__icontains=location_q
        ) | houses.filter(
            location__county__icontains=location_q
        )
    if type_q:
        houses = houses.filter(house_type__id=type_q)
    if min_price:
        houses = houses.filter(rent_price__gte=min_price)
    if max_price:
        houses = houses.filter(rent_price__lte=max_price)
    if status_q:
        houses = houses.filter(status=status_q)
    else:
        houses = houses.filter(status='available')

    house_types = HouseType.objects.all()

    context = {
        'houses': houses,
        'house_types': house_types,
        'total_results': houses.count(),
        'filters': {
            'location': location_q,
            'type': type_q,
            'min_price': min_price,
            'max_price': max_price,
            'status': status_q,
        }
    }
    return render(request, 'core/house_list.html', context)


def house_detail(request, pk):
    """Single house detail — passes booking state for logged-in tenants."""
    from django.shortcuts import get_object_or_404
    from .models import Booking, TenantProfile

    house = get_object_or_404(
        House.objects.select_related(
            'house_type', 'location', 'landlord__user'
        ).prefetch_related('images'),
        pk=pk
    )

    similar = House.objects.filter(
        house_type=house.house_type,
        status='available'
    ).exclude(pk=pk).select_related('house_type', 'location').prefetch_related('images')[:3]

    # Check if logged-in tenant already has a booking for this house
    already_booked = False
    existing_booking = None
    if request.user.is_authenticated and request.user.role == 'tenant':
        try:
            profile = TenantProfile.objects.get(user=request.user)
            existing_booking = Booking.objects.filter(
                tenant=profile,
                house=house,
                status__name__in=['pending', 'confirmed']
            ).select_related('status').first()
            already_booked = existing_booking is not None
        except TenantProfile.DoesNotExist:
            pass

    return render(request, 'core/house_detail.html', {
        'house':            house,
        'similar':          similar,
        'already_booked':   already_booked,
        'existing_booking': existing_booking,
    })


def location_suggest(request):
    """AJAX endpoint for location autocomplete"""
    q = request.GET.get('q', '').strip()
    results = []
    if len(q) >= 2:
        locations = Location.objects.filter(
            town__icontains=q
        ) | Location.objects.filter(
            area__icontains=q
        ) | Location.objects.filter(
            county__icontains=q
        )
        for loc in locations[:8]:
            label = str(loc)
            results.append({'label': label, 'value': loc.town})
    return JsonResponse(results, safe=False)


# Placeholder views (will be built in later phases)
def tenant_dashboard(request):
    return render(request, 'core/tenant_dashboard.html')


def landlord_dashboard(request):
    return render(request, 'core/landlord_dashboard.html')


def register(request):
    return render(request, 'core/register.html')


def login_view(request):
    return render(request, 'core/login.html')


# def login_view(request):
#     from django.contrib.auth.views import LoginView
#     return LoginView.as_view()(request)
