from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse
from .models import User, TenantProfile, LandlordProfile
from .auth_forms import RegisterForm, HavenHubLoginForm


# ── Register ──────────────────────────────────────────────────
def register(request):
    selected_role = request.GET.get('role', 'tenant')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        role = request.POST.get('role', 'tenant')

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.role = role
            user.phone_number = form.cleaned_data.get('phone_number', '')
            user.save()

            # Create role profile
            if role == 'landlord':
                LandlordProfile.objects.create(
                    user=user,
                    business_name=form.cleaned_data.get('business_name', '')
                )
            else:
                TenantProfile.objects.create(user=user)

            # Auto-login after register
            login(request, user)
            messages.success(
                request, f'Welcome to HavenHub, {user.first_name}! 🎉')

            if role == 'landlord':
                return redirect('landlord_dashboard')
            return redirect('home')

        selected_role = request.POST.get('role', 'tenant')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {
        'form': form,
        'selected_role': selected_role,
    })


# ── Login ─────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    if request.method == 'POST':
        form = HavenHubLoginForm(request, data=request.POST)

        # Allow login by email too
        username_input = request.POST.get('username', '').strip()
        if '@' in username_input:
            try:
                user_obj = User.objects.get(email=username_input)
                request.POST = request.POST.copy()
                request.POST['username'] = user_obj.username
                form = HavenHubLoginForm(request, data=request.POST)
            except User.DoesNotExist:
                pass

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(
                request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return _redirect_by_role(user)
    else:
        form = HavenHubLoginForm(request)

    return render(request, 'core/login.html', {'form': form, 'next': request.GET.get('next', '')})


def _redirect_by_role(user):
    if user.is_superuser or user.role == 'admin':
        return redirect('/admin/')
    if user.role == 'landlord':
        return redirect('landlord_dashboard')
    return redirect('home')


# ── Logout ────────────────────────────────────────────────────
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been signed out.')
    return redirect('home')


# ── Username check (AJAX) ─────────────────────────────────────
def check_username(request):
    username = request.GET.get('u', '').strip()
    taken = User.objects.filter(username=username).exists()
    return JsonResponse({'taken': taken})


# ── Password reset views (Django built-in) ────────────────────
# These just need URL wiring — templates provided below
